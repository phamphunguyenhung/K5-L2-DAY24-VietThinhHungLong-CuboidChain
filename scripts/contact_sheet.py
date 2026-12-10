"""Contact sheet: one image with a camera crop around each chosen box, so a reviewer can judge many
boxes at a glance (is it a car, a person, or a hedge?) instead of opening them one by one in CVAT.

    python scripts/contact_sheet.py --snapshot ket-qua/snapshots/r1_L3_K1.csv --data-vf data/Data-VF \
        --out sheet.png --ids 6104 6105 6106          # chosen boxes
    python scripts/contact_sheet.py ... --flagged      # boxes flagged by checks.py except noisy E7
    python scripts/contact_sheet.py ... --new-vs ket-qua/snapshots/r1_L3_T.csv   # boxes absent from another snapshot

The red circle is the box centre projected on the camera that sees it nearest to the image centre.
Output is split into several PNGs (8 boxes each) when there are more boxes.
"""
import argparse, csv, importlib.util, json, math, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
TILE_W, TILE_H, COLS, PER = 330, 250, 4, 8


def load_checks():
    spec = importlib.util.spec_from_file_location("checks", ROOT / "ket-qua" / "checks.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def tile(row, data):
    frame = row["frame"]
    seq, idx = re.fullmatch(r"s(\d{2})f(\d{2})", frame).groups()
    root = data / f"sequence_{seq}"
    stem = sorted((root / "lidar").glob("*.bin"))[int(idx)].stem
    calib = json.load(open(root / "calib.json"))["calib"]
    x, y, z = float(row["x"]), float(row["y"]), float(row["z"])
    best = None
    for cam, c in calib.items():
        ip = root / "cameras" / cam / f"{stem}.jpg"
        if not ip.exists():
            continue
        pc = np.linalg.inv(np.array(c["cam_to_velo"])) @ np.array([x, y, z, 1.0])
        if pc[2] <= 0.5:
            continue
        u = np.array(c["cam_intrinsic"]) @ pc[:3]; u = u[:2] / u[2]
        if 150 < u[0] < 1770 and 100 < u[1] < 950:
            d = abs(u[0] - 960)
            if best is None or d < best[0]:
                best = (d, ip, u)
    if best is None:
        im = Image.new("RGB", (TILE_W, TILE_H), "gray")
    else:
        im = Image.open(best[1]).convert("RGB"); u = best[2]
        ImageDraw.Draw(im).ellipse([u[0] - 14, u[1] - 14, u[0] + 14, u[1] + 14], outline="red", width=4)
        w = 260
        box = (int(max(0, u[0] - w)), int(max(0, u[1] - w * .75)), int(min(im.width, u[0] + w)), int(min(im.height, u[1] + w * .75)))
        im = im.crop(box).resize((TILE_W, TILE_H))
    ImageDraw.Draw(im).text((4, 4), f"{row['id']} {row['class']} {frame} ({x:.0f},{y:.0f})", fill="yellow")
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snapshot", type=Path, required=True); ap.add_argument("--data-vf", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--ids", nargs="*", default=[]); ap.add_argument("--flagged", action="store_true")
    ap.add_argument("--new-vs", type=Path)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.snapshot, encoding="utf-8-sig")))
    pick = set(a.ids)
    if a.flagged:
        ck = load_checks(); boxes = ck.load_snapshot(a.snapshot); cache = {}
        rules = [ck.rule_day, ck.rule_size, ck.rule_pts, ck.rule_dup, ck.rule_ground_only, ck.rule_yaw_pca, ck.rule_coverage]
        for f, bs in boxes.items():
            ctx = ck.Context(ck.load_points(a.data_vf, f), bs)
            for b in bs:
                if any(r(b, ctx) for r in rules):
                    pick.add(b["id"])
    if a.new_vs:
        old = {r["id"] for r in csv.DictReader(open(a.new_vs, encoding="utf-8-sig"))}
        pick |= {r["id"] for r in rows if r["id"] not in old}
    sel = [r for r in rows if r["id"] in pick]
    if not sel:
        raise SystemExit("Không có hộp nào được chọn")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    for part, i in enumerate(range(0, len(sel), PER), 1):
        chunk = sel[i:i + PER]
        sheet = Image.new("RGB", (TILE_W * COLS, TILE_H * math.ceil(len(chunk) / COLS)))
        for n, r in enumerate(chunk):
            sheet.paste(tile(r, a.data_vf), ((n % COLS) * TILE_W, (n // COLS) * TILE_H))
        out = a.out if len(sel) <= PER else a.out.with_name(f"{a.out.stem}_{part}{a.out.suffix}")
        sheet.save(out); print("saved", out, len(chunk), "hộp")


if __name__ == "__main__":
    main()
