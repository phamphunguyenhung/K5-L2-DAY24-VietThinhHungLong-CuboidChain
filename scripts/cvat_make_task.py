"""Create an empty Day 24 3D cuboid task on local CVAT from Data-VF frames (pcd + 7 camera images),
so a reviewer (K1/K2) can load the author's snapshot with `prelabel.py push` and edit it.

    CVAT_PASSWORD=... python scripts/cvat_make_task.py --host http://localhost:8080 --user U \
        --data-vf data/Data-VF --frames local/parts/frames_L2.txt --name "D24-L2-K1-Hung"
"""
import argparse, io, math, os, re, struct, tempfile, zipfile
from pathlib import Path
import numpy as np
from cvat_sdk import make_client
from cvat_sdk.core.proxies.tasks import ResourceType

COLORS = {"Car": "#ff1744", "Truck": "#ff9100", "Bus": "#ffea00", "Cyclist": "#00e676", "Pedestrian": "#2979ff"}
CAMS = ("cam01", "cam03", "cam05", "cam06", "cam07", "cam08", "cam09")


def to_pcd(bin_path):
    v = np.fromfile(bin_path, dtype="<f4").reshape(-1, 4)
    inten = v[:, 3]
    g = np.where(inten <= 0, 40, 40 + 215 * np.minimum(1.0, np.log1p(np.maximum(inten, 0)) / math.log1p(50.0))).astype(np.uint32)
    rec = np.zeros(len(v), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("rgb", "<u4")])
    rec["x"], rec["y"], rec["z"], rec["rgb"] = v[:, 0], v[:, 1], v[:, 2], (g << 16) | (g << 8) | g
    head = ("# .PCD v0.7 - Point Cloud Data file format\nVERSION 0.7\nFIELDS x y z rgb\nSIZE 4 4 4 4\nTYPE F F F U\n"
            f"COUNT 1 1 1 1\nWIDTH {len(v)}\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\nPOINTS {len(v)}\nDATA binary\n").encode()
    return head + rec.tobytes()


p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--host", required=True); p.add_argument("--user", required=True)
p.add_argument("--data-vf", type=Path, required=True); p.add_argument("--frames", type=Path, required=True)
p.add_argument("--name", required=True)
a = p.parse_args()
frames = a.frames.read_text(encoding="utf-8").split()
tmp = Path(tempfile.mkdtemp()) / "bundle.zip"
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as z:
    for f in frames:
        seq, idx = re.fullmatch(r"s(\d{2})f(\d{2})", f).groups()
        root = a.data_vf / f"sequence_{seq}"
        binf = sorted((root / "lidar").glob("*.bin"))[int(idx)]
        z.writestr(f"pointcloud/{f}.pcd", to_pcd(binf))
        for cam in CAMS:
            img = root / "cameras" / cam / f"{binf.stem}.jpg"
            if img.exists():
                z.write(img, f"related_images/{f}_pcd/{cam}.jpg")
spec = {"name": a.name, "labels": [{"name": n, "type": "cuboid", "color": c} for n, c in COLORS.items()],
        "segment_size": len(frames)}
with make_client(a.host, credentials=(a.user, os.environ["CVAT_PASSWORD"])) as client:
    t = client.tasks.create_from_data(spec=spec, resource_type=ResourceType.LOCAL, resources=[str(tmp)],
                                      data_params={"image_quality": 70, "sorting_method": "lexicographical"})
    print("task id", t.id, "frames", t.size, [f.name for f in t.get_meta().frames])
