"""Auto QC engine for Day 24 Cuboid Chain (8 rules: 3 starter + 5 LiDAR geometry rules).

Compatible drop-in replacement for scripts/checks_starter.py:
- Preserves FIELDS, SIZES, Context, load_snapshot, load_points, compare_flags, write_flags, main.
- Compatible with scripts/script_eval.py and scripts/bev_viz.py.

Rules:
  1. R_DAY         (E2) - Ground clearance / penetration > 0.30 m vs local ground plane.
  2. R_SIZE        (E3) - Box dimensions outside Table 4.3 +/- 15% bounds.
  3. R_PTS         (E6) - Fewer than 5 LiDAR points inside the cuboid.
  4. R_DUP         (E6) - Duplicate/overlapping cuboids with exact rotated BEV-IoU > 0.30.
  5. R_GROUND_ONLY (E6) - Ghost box containing mostly ground/curb points (>=85% within 0.25 m of ground).
  6. R_YAW_PCA     (E1) - Principal-axis orientation mismatch > 30 deg on elongated point clusters.
  7. R_CENTER      (E7) - Significant lateral/core center offset (> 0.35 m) vs interior non-ground points.
  8. R_COVERAGE    (E3) - Severe over-sized/under-filled cuboid (empty roof > 0.55 m or span < 20%).
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}


def _box_corners_2d(box):
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    hl, hw = box["l"] / 2.0, box["w"] / 2.0
    return [
        (box["x"] + c * u - s * v, box["y"] + s * u + c * v)
        for u, v in ((hl, hw), (-hl, hw), (-hl, -hw), (hl, -hw))
    ]


def _poly_area(poly):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))) / 2.0


def _cross_2d(p, q, a, b):
    dx, dy = q[0] - p[0], q[1] - p[1]
    ex, ey = b[0] - a[0], b[1] - a[1]
    denom = dx * ey - dy * ex
    if abs(denom) < 1e-12:
        return p
    t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / denom
    return p[0] + t * dx, p[1] + t * dy


def _clip_poly(subject, clipper):
    out = subject
    for (ax, ay), (bx, by) in zip(clipper, clipper[1:] + clipper[:1]):
        src, out = out, []
        for p, q in zip(src, src[1:] + src[:1]):
            q_in = (bx - ax) * (q[1] - ay) - (by - ay) * (q[0] - ax) >= 0.0
            p_in = (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) >= 0.0
            if q_in:
                if not p_in:
                    out.append(_cross_2d(p, q, (ax, ay), (bx, by)))
                out.append(q)
            elif p_in:
                out.append(_cross_2d(p, q, (ax, ay), (bx, by)))
        if not out:
            return []
    return out


def bev_iou(a, b):
    """Exact rotated 2D Bird's-Eye-View IoU between two cuboids."""
    if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) > (a["l"] + b["l"]) / 2.0 + (a["w"] + b["w"]) / 2.0:
        return 0.0
    inter_poly = _clip_poly(_box_corners_2d(a), _box_corners_2d(b))
    inter = _poly_area(inter_poly) if len(inter_poly) >= 3 else 0.0
    union = a["l"] * a["w"] + b["l"] * b["w"] - inter
    return inter / union if union > 1e-12 else 0.0


class Context:
    def __init__(self, points, boxes):
        self.points = points
        self.boxes = boxes
        self._ground_cache = {}
        self._pts_cache = {}

    def local_coords(self, box):
        dx = self.points[:, 0] - box["x"]
        dy = self.points[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return c * dx + s * dy, -s * dx + c * dy

    def footprint(self, box):
        u, v = self.local_coords(box)
        return np.abs(u), np.abs(v)

    def points_in_box(self, box):
        key = box["id"]
        if key not in self._pts_cache:
            u, v = self.footprint(box)
            z = self.points[:, 2]
            mask = (u <= box["l"] / 2) & (v <= box["w"] / 2) & (np.abs(z - box["z"]) <= box["h"] / 2)
            self._pts_cache[key] = self.points[mask]
        return self._pts_cache[key]

    def points_in_box_local(self, box):
        u_signed, v_signed = self.local_coords(box)
        z = self.points[:, 2]
        mask = (
            (np.abs(u_signed) <= box["l"] / 2)
            & (np.abs(v_signed) <= box["w"] / 2)
            & (np.abs(z - box["z"]) <= box["h"] / 2)
        )
        return u_signed[mask], v_signed[mask], z[mask]

    def ground_z(self, box):
        key = box["id"]
        if key not in self._ground_cache:
            u, v = self.footprint(box)
            l, w = box["l"] / 2, box["w"] / 2
            z = self.points[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
            if len(z) < 12:
                self._ground_cache[key] = None
            else:
                ground = float(np.percentile(z, 5))
                if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
                    self._ground_cache[key] = None
                else:
                    self._ground_cache[key] = ground
        return self._ground_cache[key]

    def size_range(self, cls):
        return tuple((low * 0.85, high * 1.15) for low, high in SIZES[cls])

    def neighbors(self, box, radius):
        return [other for other in self.boxes if other["id"] != box["id"]
                and math.hypot(other["x"] - box["x"], other["y"] - box["y"]) <= radius]


# ---------------------------------------------------------------------------
# Starter Rules (1-3)
# ---------------------------------------------------------------------------

def rule_day(box, ctx):
    """R_DAY (E2): Bottom z deviates > 0.30 m from local ground plane."""
    ground = ctx.ground_z(box)
    bottom = box["z"] - box["h"] / 2
    return ["E2"] if ground is not None and abs(bottom - ground) > 0.3 else []


def rule_size(box, ctx):
    """R_SIZE (E3): Any dimension outside Table 4.3 +/- 15% bounds."""
    bounds = ctx.size_range(box["cls"])
    return ["E3"] if any(not low <= box[axis] <= high
                          for axis, (low, high) in zip(("l", "w", "h"), bounds)) else []


def rule_pts(box, ctx):
    """R_PTS (E6): Fewer than 5 LiDAR points inside the cuboid."""
    return ["E6"] if len(ctx.points_in_box(box)) < 5 else []


# ---------------------------------------------------------------------------
# Group Auto-QC Rules (4-8)
# ---------------------------------------------------------------------------

def rule_dup(box, ctx):
    """R_DUP (E6): Duplicate / overlapping cuboid with rotated BEV-IoU > 0.30."""
    radius = box["l"] + box["w"] + 2.0
    for other in ctx.neighbors(box, radius):
        if bev_iou(box, other) > 0.30:
            return ["E6"]
    return []


def rule_ground_only(box, ctx):
    """R_GROUND_ONLY (E6): Ghost cuboid containing only flat ground/curb points."""
    pts = ctx.points_in_box(box)
    if len(pts) < 5 or box["h"] < 0.8:
        return []
    ground = ctx.ground_z(box)
    z = pts[:, 2]
    z_span = float(np.percentile(z, 95) - np.percentile(z, 5))
    if ground is not None:
        near_ground_ratio = float(np.mean(z <= ground + 0.25))
        if near_ground_ratio >= 0.85 and z_span < 0.35:
            return ["E6"]
    return []


def rule_yaw_pca(box, ctx):
    """R_YAW_PCA (E1): Elongated point-cluster principal axis disagrees > 30 deg with box yaw.

    Note: PCA is 180-deg symmetric and catches 30-90 deg yaw misalignment (E1 chinh);
    pure 180-deg heading flips (E1 nang) must be verified against camera images.
    """
    if box["cls"] == "Pedestrian" or box["l"] < 1.5 * box["w"]:
        return []
    u, v, z = ctx.points_in_box_local(box)
    bottom = box["z"] - box["h"] / 2.0
    above = z > bottom + 0.25
    if int(np.count_nonzero(above)) < 15:
        return []
    xy = np.column_stack((u[above], v[above]))
    centered = xy - np.mean(xy, axis=0)
    cov = np.cov(centered, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(cov)
    lam_min, lam_max = float(eigvals[0]), float(eigvals[1])
    if lam_max <= 1e-6 or lam_min < 0 or (lam_max / max(lam_min, 1e-6)) < 3.0:
        return []
    # Principal eigenvector in box-local frame: aligned box has principal axis near (1, 0)
    vx, vy = float(eigvecs[0, 1]), float(eigvecs[1, 1])
    angle = abs(math.atan2(vy, vx))
    axial_diff = min(angle, abs(math.pi - angle))
    return ["E1"] if axial_diff > math.radians(30.0) else []


def rule_heading(box, ctx):
    """R_HEADING (E1): Same-lane vehicle heading conflict (> 135 deg) suggesting 180-deg flip."""
    if box["cls"] not in {"Car", "Truck", "Bus"} or box["l"] < 1.5 * box["w"]:
        return []
    cos_y, sin_y = math.cos(box["yaw"]), math.sin(box["yaw"])
    for other in ctx.boxes:
        if other["id"] == box["id"] or other["cls"] not in {"Car", "Truck", "Bus"}:
            continue
        dx, dy = other["x"] - box["x"], other["y"] - box["y"]
        du = dx * cos_y + dy * sin_y
        dv = -dx * sin_y + dy * cos_y
        if abs(dv) <= 2.2 and 1.5 <= abs(du) <= 25.0:
            dyaw = abs((other["yaw"] - box["yaw"] + math.pi) % (2.0 * math.pi) - math.pi)
            if dyaw > math.radians(135.0):
                return ["E1"]
    return []


def rule_center(box, ctx):
    """R_CENTER (E7): Cuboid center severely offset from interior non-ground point cloud.

    Accounts for single-sided LiDAR visibility on large vehicles (CR-03 / edgecases.md):
    - Small objects (Pedestrian/Cyclist): median offset > 0.35 m with >= 8 points.
    - Vehicles: >= 15 non-ground points AND >= 75% span coverage on that axis
      with lateral mid-span offset > 0.38 m or longitudinal mid-span offset > 0.55 m.
    """
    u, v, z = ctx.points_in_box_local(box)
    bottom = box["z"] - box["h"] / 2.0
    above = z > bottom + 0.25
    n_above = int(np.count_nonzero(above))
    if n_above < 8:
        return []
    ua, va = u[above], v[above]
    if box["cls"] in {"Pedestrian", "Cyclist"}:
        if math.hypot(float(np.median(ua)), float(np.median(va))) > 0.35:
            return ["E7"]
        return []
    if n_above < 15:
        return []
    u_lo, u_hi = float(np.percentile(ua, 5)), float(np.percentile(ua, 95))
    v_lo, v_hi = float(np.percentile(va, 5)), float(np.percentile(va, 95))
    u_span, v_span = u_hi - u_lo, v_hi - v_lo
    u_mid, v_mid = (u_lo + u_hi) / 2.0, (v_lo + v_hi) / 2.0
    if v_span >= 0.75 * box["w"] and abs(v_mid) > 0.38:
        return ["E7"]
    if u_span >= 0.75 * box["l"] and abs(u_mid) > 0.55:
        return ["E7"]
    return []


def rule_coverage(box, ctx):
    """R_COVERAGE (E3): Severely over-sized / under-filled cuboid on well-observed non-occluded object."""
    if box["occluded"] or math.hypot(box["x"], box["y"]) > 35.0:
        return []
    u, v, z = ctx.points_in_box_local(box)
    bottom = box["z"] - box["h"] / 2.0
    top = box["z"] + box["h"] / 2.0
    above = z > bottom + 0.20
    if int(np.count_nonzero(above)) < 15:
        return []
    ua, va, za = u[above], v[above], z[above]
    top_gap = top - float(np.percentile(za, 95))
    l_ratio = float(np.percentile(ua, 95) - np.percentile(ua, 5)) / box["l"]
    w_ratio = float(np.percentile(va, 95) - np.percentile(va, 5)) / box["w"]
    if top_gap > 0.60 or (l_ratio < 0.20 and w_ratio < 0.20):
        return ["E3"]
    return []


# ---------------------------------------------------------------------------
# Standard Starter I/O & CLI (unchanged interface)
# ---------------------------------------------------------------------------

def load_snapshot(path):
    boxes = {}
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột snapshot")
        for row in reader:
            f, ident = row["frame"], row["id"]
            key = f, ident
            box = {k: float(row[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            if (key in seen or not ident or row["class"] not in SIZES
                    or not all(map(math.isfinite, box.values()))
                    or min(box["l"], box["w"], box["h"]) <= 0
                    or row["occluded"] not in {"0", "1"}):
                raise ValueError(f"{path}:{reader.line_num}: hộp không hợp lệ hoặc trùng ID")
            seen.add(key)
            if math.hypot(box["x"], box["y"]) <= 50:
                boxes.setdefault(f, []).append(dict(box, frame=f, id=ident, cls=row["class"],
                                                    occluded=row["occluded"] == "1"))
    return boxes


def load_points(data_dir, frame):
    match = re.fullmatch(r"s(\d{2})f(\d{2})", frame)
    if match is None:
        raise ValueError(f"Frame không hợp lệ: {frame}")
    seq, idx = match.groups()
    files = sorted((data_dir / f"sequence_{seq}" / "lidar").glob("*.bin"))
    if int(idx) >= len(files):
        raise ValueError(f"Không tìm thấy BIN VF cho {frame}")
    path = files[int(idx)]
    if not path.stat().st_size or path.stat().st_size % 16:
        raise ValueError(f"{path}: kích thước BIN không hợp lệ")
    return np.fromfile(path, dtype="<f4").reshape(-1, 4)


def compare_flags(flags, boxes, audit):
    """Quick check on one snapshot. Only meaningful when the audit errors still exist in it;
    on a K2 snapshot they were already fixed, so recall would be near zero by construction."""
    comparable = {(box["frame"], box["id"]) for frame in boxes.values() for box in frame}
    with audit.open(newline="", encoding="utf-8-sig") as handle:
        rows = csv.DictReader(handle)
        if not {"frame", "box_id", "ma_loi"} <= set(rows.fieldnames or ()):
            raise ValueError("Nhật ký thiếu frame, box_id hoặc ma_loi")
        keys = {(r["frame"], r["box_id"], r["ma_loi"]) for r in rows if r["ma_loi"]}
    observed = {key for key in keys if key[:2] in comparable}
    raised = {(f, ident, code) for f, ident, code, _ in flags}
    hits = len(observed & raised)
    return {"khop": hits, "audit_so_duoc": len(observed), "audit_ngoai_mau": len(keys - observed),
            "co_duy_nhat": len(raised), "recall": hits / len(observed) if observed else None,
            "precision": hits / len(raised) if raised else None}


def write_flags(handle, flags):
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(("frame", "box_id", "ma_loi", "luat"))
    writer.writerows(flags)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--data-vf", type=Path, required=True)
    parser.add_argument("--audit", type=Path,
                        help="Chỉ để thử nhanh trên MỘT snapshot chưa sửa. Recall/precision cho báo cáo: "
                             "dùng scripts/script_eval.py (chạy trên snapshot T và K1, không phải K2)")
    parser.add_argument("--out", type=Path, help="Ghi cờ CSV UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    rules = [(f"R_{name[5:].upper()}", rule) for name, rule in globals().items()
             if name.startswith("rule_") and callable(rule)]
    try:
        boxes = load_snapshot(args.snapshot)
        flags = []
        for frame, rows in boxes.items():
            ctx = Context(load_points(args.data_vf, frame), rows)
            for box in rows:
                for label, rule in rules:
                    flags.extend((frame, box["id"], code, label) for code in rule(box, ctx))
        summary = {"cuboid": sum(map(len, boxes.values())), "co": len(flags)}
        if args.audit:
            summary.update(compare_flags(flags, boxes, args.audit))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    if args.out:
        with args.out.open("w", encoding="utf-8", newline="") as handle:
            write_flags(handle, flags)
    else:
        write_flags(sys.stdout, flags)
    print(json.dumps(summary, ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    main()
