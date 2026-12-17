"""Wellington Camera Traps: 答え合わせ用の写真リストを作る（Colabのノートブックと同じコード）"""
import json, zipfile, io, collections, hashlib, sys
from datetime import datetime
import numpy as np
src = sys.argv[1] if len(sys.argv) > 1 else "wct.json.zip"
d = json.load(zipfile.ZipFile(src).open("wellington_camera_traps.json"))
cats = {c["id"]: c["name"] for c in d["categories"]}
ann = collections.defaultdict(list)
for a in d["annotations"]: ann[a["image_id"]].append(cats[a["category_id"]])
MERGE = {"ship rat": "rat", "norway rat": "rat"}       # ネズミの細かい種類はまとめる
SKIP = {"empty", "unclassifiable"}
first = {}
for im in d["images"]:
    labs = set(MERGE.get(x, x) for x in ann.get(im["id"], []))
    if len(labs) != 1: continue
    lab = labs.pop()
    if lab in SKIP: continue
    dt = datetime.strptime(im["file_name"][:12], "%d%m%y%H%M%S")  # ファイル名の日時（metadataの日時は日/月が混在するため）
    k = (im["location"], im["seq_id"])
    if k not in first or im["frame_num"] < first[k][0]["frame_num"]: first[k] = (im, lab, dt)
by = collections.defaultdict(list)
for (loc, _), (im, lab, dt) in first.items(): by[loc].append((dt.isoformat(), im["file_name"], lab))
N = 150
CAMS = sorted(c for c, v in by.items() if len(v) >= N)
sel = []
for c in CAMS:
    v = sorted(by[c]); idx = np.linspace(0, len(v) - 1, N).round().astype(int)
    for i in idx: sel.append(dict(cam=c, dt=v[i][0], file=v[i][1], label=v[i][2]))
h = hashlib.sha256("\n".join(r["cam"] + "," + r["file"] + "," + r["label"] for r in sel).encode()).hexdigest()
if __name__ == "__main__":
    print(len(CAMS), "cameras", len(sel), "images  list sha256", h)
    print(collections.Counter(r["label"] for r in sel).most_common())
    json.dump(dict(cameras=CAMS, sha256=h), open("wct_cameras.json", "w"))
