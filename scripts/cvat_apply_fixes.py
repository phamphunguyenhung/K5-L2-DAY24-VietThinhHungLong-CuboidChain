"""Apply manual cuboid fixes (add / delete) to a Day 24 CVAT 3D task via SDK.

    CVAT_PASSWORD=... python scripts/cvat_apply_fixes.py --host http://localhost:8080 --user U --task 81 \
        --data-vf data/Data-VF --fixes fixes.json [--dry-run]
fixes.json: {"add":[{"frame":"s03f30","cls":"Bus","x":..,"y":..,"l":..,"w":..,"h":..,"yaw":..,"occluded":0}],
             "delete":[{"frame":"s03f30","id":72225}]}
z is derived from local ground (5th percentile z of points around the box) + h/2.
"""
import argparse, importlib.util, json, os, re
from pathlib import Path
import numpy as np
from cvat_sdk import make_client, models
from cvat_sdk.core.proxies.annotations import AnnotationUpdateAction as PatchAction

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("checks", ROOT / "ket-qua" / "checks.py")
checks = importlib.util.module_from_spec(spec); spec.loader.exec_module(checks)

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--host", required=True); p.add_argument("--user", required=True)
p.add_argument("--task", type=int, required=True); p.add_argument("--data-vf", type=Path, required=True)
p.add_argument("--fixes", type=Path, required=True); p.add_argument("--dry-run", action="store_true")
a = p.parse_args()
fixes = json.loads(a.fixes.read_text(encoding="utf-8"))
with make_client(a.host, credentials=(a.user, os.environ["CVAT_PASSWORD"])) as client:
    task = client.tasks.retrieve(a.task)
    names = [Path(f.name).stem.removesuffix("_pcd") for f in task.get_meta().frames]
    labels = {l.name: l.id for l in task.get_labels()}
    ann = task.get_annotations()
    new = []
    for f in fixes.get("add", []):
        pts = checks.load_points(a.data_vf, f["frame"])
        m = (abs(pts[:, 0] - f["x"]) < f["w"] + 2) & (abs(pts[:, 1] - f["y"]) < f["l"] / 2 + 1)
        ground = float(np.percentile(pts[m, 2], 5)) if m.sum() > 20 else -1.75
        z = ground + f["h"] / 2
        print("add", f["frame"], f["cls"], "ground=%.2f z=%.2f" % (ground, z))
        new.append(models.LabeledShapeRequest(
            type="cuboid", frame=names.index(f["frame"]), label_id=labels[f["cls"]],
            points=[f["x"], f["y"], z, 0, 0, f["yaw"], f["l"], f["w"], f["h"]] + [0] * 7,
            occluded=bool(f.get("occluded", 0)), outside=False, z_order=0, rotation=0, group=0,
            source="manual", attributes=[]))
    upd = []
    for g in fixes.get("ground", []):  # lower/raise box so its bottom touches the local road surface (E2)
        s = next(s for s in ann.shapes if s.id == g["id"] and names[s.frame] == g["frame"])
        pts = checks.load_points(a.data_vf, g["frame"])
        x, y, z, rx, ry, yaw, l, w, h = s.points[:9]
        box = {"x": x, "y": y, "z": z, "l": l, "w": w, "h": h, "yaw": yaw, "id": str(s.id)}
        gz = checks.Context(pts, [box]).ground_z(box)
        if gz is None:
            print("skip ground (no data)", g); continue
        nz = gz + h / 2
        print("ground", g["frame"], s.id, "z %.2f -> %.2f" % (z, nz))
        pp = list(s.points); pp[2] = nz
        upd.append(models.LabeledShapeRequest(id=s.id, type="cuboid", frame=s.frame, label_id=s.label_id, points=pp,
            occluded=s.occluded, outside=False, z_order=0, rotation=0, group=0, source="manual", attributes=[]))
    for g in fixes.get("set", []):  # absolute geometry from refine_boxes.py (x,y,z,l,w,h,yaw)
        sh = next(sh for sh in ann.shapes if sh.id == g["id"] and names[sh.frame] == g["frame"])
        pp = list(sh.points); pp[0], pp[1], pp[2], pp[5], pp[6], pp[7], pp[8] = g["x"], g["y"], g["z"], g["yaw"], g["l"], g["w"], g["h"]
        upd.append(models.LabeledShapeRequest(id=sh.id, type="cuboid", frame=sh.frame, label_id=sh.label_id, points=pp,
            occluded=sh.occluded, outside=False, z_order=0, rotation=0, group=0, source="manual", attributes=[]))
    dele = []
    for d in fixes.get("delete", []):
        s = next(s for s in ann.shapes if s.id == d["id"] and names[s.frame] == d["frame"])
        print("delete", d); dele.append(models.LabeledShapeRequest(
            id=s.id, type="cuboid", frame=s.frame, label_id=s.label_id, points=s.points,
            occluded=s.occluded, outside=False, z_order=0, rotation=0, group=0, source=s.source, attributes=[]))
    if a.dry_run:
        print("dry-run, nothing sent"); raise SystemExit
    if upd:
        task.update_annotations(models.PatchedLabeledDataRequest(shapes=upd), action=PatchAction.UPDATE)
    if new:
        task.update_annotations(models.PatchedLabeledDataRequest(shapes=new), action=PatchAction.CREATE)
    if dele:
        task.update_annotations(models.PatchedLabeledDataRequest(shapes=dele), action=PatchAction.DELETE)
    print("shapes now:", len(task.get_annotations().shapes))
