"""data_angka.py FRAMES_L FRAMES_P awan-angka.json OUTDIR DASHBOARD.html [YYYY-MM-DD]  -> OUTDIR/data.js (places of the numbers per frame) and OUTDIR/film.json (what the film was made for)

FRAMES_* come from polos.sh, DASHBOARD.html is the build the film was made from (date = its "Hari ini" when that is another day).
film.json is read by film_info() in pacelab/build.py: the film only fits between two gates of the same program.
Per orientation: k = kinds of numbers [type, name, direction, align]; f[frame] = [y0, 12 numbers of the camera, dusk, places, shapes of the runners].
Types: n plasma digits, t text, r light ring, s cloud digits, p pill "Hari ini". See pacelab/web/film/film.js for the other side.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

import numpy as np
from skimage.measure import approximate_polygon, find_contours

ML, MP, AWAN, OUT, DASH = sys.argv[1:6]
M_ = (0, 1, 3, 4, 5, 7, 8, 9, 11, 12, 13, 15)


def num(v, d):
    v = round(float(v), d)
    return int(v) if v == int(v) else v


def sig(v, n=6):
    return float("%.*g" % (n, float(v)))


def shapes(fn):
    raw = open(fn, "rb").read()
    head = re.match(rb"P4\n(\d+) (\d+)\n", raw)
    w, h = int(head.group(1)), int(head.group(2))
    a = np.unpackbits(np.frombuffer(raw[head.end():], np.uint8)).reshape(h, (w + 7) // 8 * 8)[:, :w]
    out = []
    for c in find_contours(np.pad(a, 1).astype(float), .5):
        if len(c) < 24:
            continue
        p = approximate_polygon(c, .7) - 1
        out.append([int(round(v * 2)) for y, x in p[:-1] for v in (x, y)])      # half pixels
    return out


def pack(d):
    keys, frames = [], {}
    for fn in sorted(glob.glob(d + "/[0-9]*.json")):
        q, places = json.load(open(fn)), []
        y0 = round(q["r"][0][2][1])
        m = list(q["vp"])
        for a in range(4):
            m[12 + a] += m[4 + a] * y0
        for r in q["r"]:
            t, k, p, rt = r[:4]
            rest = r[4:]
            if t == "n":
                h, al, pr, w = rest
                v = [num(h, 3), num(pr, 3), num(w, 3)]
            elif t == "t":
                h, al, a = rest
                v = [num(h, 3), num(a, 3)]
            else:
                al, v = 0, [num(x, 4) for x in rest]
            key = [t, k, rt, al]
            if key not in keys:
                keys.append(key)
            places.append([keys.index(key), num(p[0], 3), num(p[1] - y0, 3), num(p[2], 3)] + v)
        f = [y0, [sig(m[i]) for i in M_], num(q["d"], 3), places]
        if os.path.exists(fn[:-4] + "pbm"):
            f.append(shapes(fn[:-4] + "pbm"))
        frames[int(os.path.basename(fn)[:5])] = f
    return {"k": keys, "f": frames}


data = {"l": pack(ML), "p": pack(MP), "awan": json.load(open(AWAN))}
os.makedirs(OUT, exist_ok=True)
js = "// made by tools/film/gaya/data_angka.py, do not edit\nwindow.PACEFILM_DATA=" + json.dumps(data, separators=(",", ":")) + ";\n"
open(OUT + "/data.js", "w", encoding="utf-8", newline="\n").write(js)
d, _ = json.JSONDecoder().raw_decode(open(DASH, encoding="utf-8").read().split("const DATA = ", 1)[1])
day = sys.argv[6] if len(sys.argv) > 6 else d["today"]
gates = sorted({e["date"] for e in d["all_events"] if "keringat" not in e["event"].lower() and d["ms1"] <= e["date"] <= d["race_date"]} | {d["race_date"]})
past = [g for g in gates if g < day]
info = {"dibuat": day, "dari": str(dt.date.fromisoformat(past[-1]) + dt.timedelta(1)) if past else d["ms1"], "sampai": next(g for g in gates if g >= day),
        "ms1": d["ms1"], "lomba": d["race_date"], "minggu": d["total_weeks"], "gerbang": gates, "fase": [[p["name"], p["a"], p["b"]] for p in d["phases"]]}
open(OUT + "/film.json", "w", encoding="utf-8", newline="\n").write(json.dumps(info, indent=1) + "\n")
print(info)
print({k: (len(v["k"]), len(v["f"])) for k, v in data.items() if k != "awan"}, "%.0f KB" % (len(js) / 1024))
