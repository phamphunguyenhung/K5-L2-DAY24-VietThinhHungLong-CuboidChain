"""Project world (LiDAR) points (x,y,z) onto the Data-VF cameras of a frame and save crops.

    python scripts/cam_project.py --frame s03f30 --data-vf data/Data-VF --pt -12.5 1.4 -0.5 --out out_dir
Saves one crop per camera in which the point is visible (centered, 500 px window, marker drawn).
"""
import argparse, json, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--frame", required=True)
p.add_argument("--data-vf", type=Path, required=True)
p.add_argument("--pt", type=float, nargs=3, action="append", required=True)
p.add_argument("--out", type=Path, required=True)
p.add_argument("--win", type=int, default=500)
a = p.parse_args()
seq, idx = re.fullmatch(r"s(\d{2})f(\d{2})", a.frame).groups()
root = a.data_vf / f"sequence_{seq}"
stem = sorted((root / "lidar").glob("*.bin"))[int(idx)].stem
calib = json.load(open(root / "calib.json"))["calib"]
a.out.mkdir(parents=True, exist_ok=True)
for cam, c in calib.items():
    img_p = root / "cameras" / cam / f"{stem}.jpg"
    if not img_p.exists():
        continue
    T = np.array(c["cam_to_velo"]); K = np.array(c["cam_intrinsic"])
    Tinv = np.linalg.inv(T)
    img = Image.open(img_p).convert("RGB"); d = ImageDraw.Draw(img)
    hits = []
    for n, pt in enumerate(a.pt):
        pc = Tinv @ np.array([*pt, 1.0])
        if pc[2] <= 0.5:
            continue
        u = K @ pc[:3]; u = u[:2] / u[2]
        if 0 <= u[0] < img.width and 0 <= u[1] < img.height:
            d.ellipse([u[0]-8, u[1]-8, u[0]+8, u[1]+8], outline="red", width=3)
            d.text((u[0]+10, u[1]-10), str(n), fill="red")
            hits.append(u)
    if hits:
        cx, cy = hits[0]; w = a.win
        box = (int(max(0, cx-w)), int(max(0, cy-w*0.7)), int(min(img.width, cx+w)), int(min(img.height, cy+w*0.7)))
        img.crop(box).save(a.out / f"{a.frame}_{cam}.jpg", quality=85)
        print(cam, "ok", [tuple(map(int, h)) for h in hits])
