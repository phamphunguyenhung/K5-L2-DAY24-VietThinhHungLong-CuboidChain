"""Quick consistency check of Day 24 round-1 files: snapshots (columns, duplicate IDs, finite values,
class names, r1_T == r0?) and audit_log_r1.csv (columns, luot, box_id exists in the matching snapshot).

    python scripts/check_repo.py [--root ket-qua]
"""
import argparse, collections, csv, math
from pathlib import Path

COLS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
CLASSES = {"Car", "Truck", "Bus", "Cyclist", "Pedestrian"}
AUDIT = "round,lat,frame,box_id,class,tac_gia,nguoi_kiem,luot,ma_loi,muc,da_sua,nguon_loi,ghi_chu".split(",")


def rows(p):
    with open(p, encoding="utf-8-sig", newline="") as h:
        r = csv.DictReader(h)
        return r.fieldnames, list(r)


def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("--root", type=Path, default=Path("ket-qua"))
    root = ap.parse_args().root; snaps = root / "snapshots"; bad = 0
    ids = {}
    for p in sorted(snaps.glob("r*_L*.csv")):
        cols, rs = rows(p); errs = []
        if cols != COLS: errs.append(f"cột {cols}")
        c = collections.Counter((r["frame"], r["id"]) for r in rs)
        dup = [k for k, v in c.items() if v > 1]
        if dup: errs.append(f"ID trùng {dup[:3]}")
        for r in rs:
            try:
                v = [float(r[k]) for k in "x y z l w h yaw".split()]
                if not all(map(math.isfinite, v)) or min(v[3:6]) <= 0: errs.append(f"giá trị xấu {r['id']}"); break
            except ValueError: errs.append(f"không phải số {r['id']}"); break
            if r["class"] not in CLASSES: errs.append(f"lớp lạ {r['class']}"); break
        fr = collections.Counter(r["frame"] for r in rs)
        ids[p.stem] = {(r["frame"], r["id"]) for r in rs}
        print(("✗" if errs else "✓"), p.name, len(rs), "hộp", dict(sorted(fr.items())), "; ".join(errs))
        bad += bool(errs)
    for p in sorted(snaps.glob("r1_L*_T.csv")):
        lat = p.stem.split("_")[1]; r0 = snaps / f"r0_{lat}.csv"
        if not r0.exists(): print("✗", p.name, "thiếu", r0.name); bad += 1
        elif r0.read_bytes() == p.read_bytes(): print("✗", p.name, "trùng byte với", r0.name); bad += 1
    a = root / "audit_log_r1.csv"
    cols, rs = rows(a)
    if cols != AUDIT: print("✗ audit: cột", cols); bad += 1
    nbad = collections.Counter()
    for r in rs:
        if r["luot"] not in {"2", "3"}: nbad["luot không phải 2/3"] += 1
        if r["nguon_loi"] not in {"T", "K1", "PL"}: nbad["nguon_loi lạ"] += 1
        if r["muc"] not in {"nang", "chinh", "nhe"}: nbad["muc lạ"] += 1
        if r["da_sua"] not in {"co", "khong"}: nbad["da_sua lạ"] += 1
        if r["box_id"]:
            snap = f"r1_{r['lat']}_" + ("T" if r["luot"] == "2" else "K1")
            if snap in ids and (r["frame"], r["box_id"]) not in ids[snap]: nbad["box_id không có trong " + snap] += 1
        elif r["ma_loi"] != "E5": nbad["thiếu box_id (không phải E5)"] += 1
    print("audit:", len(rs), "dòng;", dict(collections.Counter((r["lat"], r["nguoi_kiem"], r["luot"]) for r in rs)))
    print("audit lỗi:", dict(nbad) or "không")
    return 1 if bad or nbad else 0


if __name__ == "__main__":
    raise SystemExit(main())
