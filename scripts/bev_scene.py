"""Render a whole-scene BEV (<=50 m) for one frame: LiDAR points, snapshot boxes (red) and
unlabeled-cluster candidates (blue, numbered like geometry_assistant). Helps manual E5 review.

    python scripts/bev_scene.py --snapshot S.csv --frame s03f30 --data-vf data/Data-VF --out bev.png [--xlim -50 50 --ylim -50 50]
"""

import argparse
import importlib.util
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot", type=Path, required=True)
    p.add_argument("--frame", required=True)
    p.add_argument("--data-vf", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--xlim", type=float, nargs=2, default=(-50, 50))
    p.add_argument("--ylim", type=float, nargs=2, default=(-50, 50))
    a = p.parse_args()
    checks = load(ROOT / "ket-qua" / "checks.py", "checks")
    geo = load(ROOT / "local" / "geometry_assistant.py", "geo")
    boxes = checks.load_snapshot(a.snapshot).get(a.frame, [])
    pts = checks.load_points(a.data_vf, a.frame)
    cands = geo.scan_unlabeled_clusters(pts, boxes)
    fig, ax = plt.subplots(figsize=(11, 11))
    m = (abs(pts[:, 0]) < 55) & (abs(pts[:, 1]) < 55)
    ax.scatter(pts[m, 0], pts[m, 1], s=0.4, c=pts[m, 2], cmap="viridis", vmin=-2, vmax=3)
    for b in boxes:
        xs, ys = zip(*checks._box_corners_2d(b), checks._box_corners_2d(b)[0])
        ax.plot(xs, ys, "r-", lw=1.2)
        ax.arrow(b["x"], b["y"], math.cos(b["yaw"]) * b["l"] / 2, math.sin(b["yaw"]) * b["l"] / 2, color="r", width=0.1)
        ax.text(b["x"], b["y"], b["id"][-3:] + b["cls"][:2], color="r", fontsize=7)
    for i, c in enumerate(cands, 1):
        ax.plot(c["x"], c["y"], "b+", ms=8)
        ax.text(c["x"] + 0.5, c["y"], str(i), color="cyan", fontsize=9)
    ax.set_xlim(*a.xlim)
    ax.set_ylim(*a.ylim)
    ax.set_aspect("equal")
    ax.set_title(f"{a.frame}: {len(boxes)} boxes (red), {len(cands)} candidates (cyan #)")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=90)
    print("saved", a.out, "| candidates:", len(cands))


if __name__ == "__main__":
    sys.exit(main())
