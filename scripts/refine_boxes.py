"""Propose fixes for checks.py flags (E7 centre, E3 size/coverage, E1 yaw, E2 ground) by simulating them
on a snapshot until stable. Writes a fixes JSON ("set" list) for cvat_apply_fixes.py. Heading sign is
never flipped (PCA axis nearest to current yaw), E6 ghosts are only listed (verify on camera first).

    python scripts/refine_boxes.py SNAPSHOT.csv --data-vf data/Data-VF --out fixes.json [--max-shift 1.2]
"""
import argparse, importlib.util, json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("checks", ROOT / "ket-qua" / "checks.py")
ck = importlib.util.module_from_spec(spec); spec.loader.exec_module(ck)
RULES = [ck.rule_day, ck.rule_size, ck.rule_pts, ck.rule_dup, ck.rule_ground_only, ck.rule_yaw_pca, ck.rule_center, ck.rule_coverage]


def inside(ctx, b):
    u, v, z = ctx.points_in_box_local(b)
    above = z > b["z"] - b["h"] / 2 + 0.25
    return u[above], v[above], z[above]


def refine(b, ctx, shift_cap):
    """Return True when the box was modified."""
    changed = False
    c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
    # E1: align yaw with PCA axis (nearest to current heading)
    if False and ck.rule_yaw_pca(b, ctx):  # disabled: PCA on wall/partial points rotates boxes wrongly; E1 needs camera
        u, v, _ = inside(ctx, b)
        xy = np.column_stack((u, v)); xy = xy - xy.mean(0)
        w_, V = np.linalg.eigh(np.cov(xy, rowvar=False))
        ang = math.atan2(V[1, 1], V[0, 1])  # axis angle in box frame
        cand = [ang, ang + math.pi]
        ang = min(cand, key=lambda t: abs((t + math.pi) % math.tau - math.pi))
        b["yaw"] = (b["yaw"] + ang) % math.tau; changed = True
        c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
    # E3 size clamp
    if ck.rule_size(b, ctx):
        for ax, (lo, hi) in zip(("l", "w", "h"), ctx.size_range(b["cls"])):
            b[ax] = min(max(b[ax], lo + 0.02), hi - 0.02)
        changed = True
    # E3 coverage: shrink over-tall box to the points
    if ck.rule_coverage(b, ctx):
        u, v, z = inside(ctx, b)
        lo_h = ctx.size_range(b["cls"])[2][0] + 0.02
        bottom = b["z"] - b["h"] / 2
        nh = max(float(np.percentile(z, 95)) + 0.15 - bottom, lo_h)
        if nh < b["h"] - 0.05:
            b["h"] = nh; b["z"] = bottom + nh / 2; changed = True
    # E7 centre
    if ck.rule_center(b, ctx):
        u, v, _ = inside(ctx, b)
        if b["cls"] in ("Pedestrian", "Cyclist"):
            du, dv = float(np.median(u)), float(np.median(v))
        else:
            # vehicles: only trust an axis when the visible points cover >= 80% of it (end-on/side views
            # show one face only, so their mid-span is biased toward the LiDAR and must not be centred on)
            du = dv = 0.0
            if np.percentile(u, 95) - np.percentile(u, 5) >= 0.8 * b["l"]:
                du = (np.percentile(u, 5) + np.percentile(u, 95)) / 2
            if np.percentile(v, 95) - np.percentile(v, 5) >= 0.8 * b["w"]:
                dv = (np.percentile(v, 5) + np.percentile(v, 95)) / 2
        n = math.hypot(du, dv)
        if n > shift_cap: du, dv = du * shift_cap / n, dv * shift_cap / n
        b["x"] += c * du - s * dv; b["y"] += s * du + c * dv; changed = True
    # E2 ground
    g = ctx.ground_z(b)
    if g is not None and abs(b["z"] - b["h"] / 2 - g) > 0.15:
        b["z"] = g + b["h"] / 2; changed = True
    return changed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot", type=Path); p.add_argument("--data-vf", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True); p.add_argument("--max-shift", type=float, default=1.2)
    a = p.parse_args()
    boxes = ck.load_snapshot(a.snapshot)
    orig = {(f, b["id"]): dict(b) for f, bs in boxes.items() for b in bs}
    sets, left = [], []
    for f, bs in sorted(boxes.items()):
        pts = ck.load_points(a.data_vf, f)
        for _ in range(6):
            ctx = ck.Context(pts, bs); moved = False
            for b in bs:
                if any(r(b, ctx) for r in RULES[:2] + RULES[6:]) or (ctx.ground_z(b) is not None and abs(b["z"] - b["h"] / 2 - ctx.ground_z(b)) > 0.15):
                    moved |= refine(b, ctx, a.max_shift)
            if not moved: break
        ctx = ck.Context(pts, bs)
        for b in bs:
            o = orig[(f, b["id"])]
            if any(abs(b[k] - o[k]) > 1e-3 for k in ("x", "y", "z", "l", "w", "h", "yaw")):
                sets.append({"frame": f, "id": int(b["id"]), **{k: round(float(b[k]), 4) for k in ("x", "y", "z", "l", "w", "h", "yaw")},
                             "d_xy": round(float(math.hypot(b["x"] - o["x"], b["y"] - o["y"])), 2)})
            codes = [c for r in RULES for c in r(b, ctx)]
            if codes: left.append((f, b["id"], b["cls"], codes))
    a.out.write_text(json.dumps({"set": sets, "left": [list(map(str, l[:3])) + [",".join(l[3])] for l in left]}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(sets)} hộp đề xuất sửa; còn cờ sau mô phỏng: {len(left)}")
    for l in left: print("  còn", l)


if __name__ == "__main__":
    main()
