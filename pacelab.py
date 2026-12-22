#!/usr/bin/env python3
"""NewPaceLab — dashboard marathon Taofik & Reza.

  python pacelab.py              sync semua atlet lalu buat dashboard
  python pacelab.py sync         hanya tarik data Garmin
  python pacelab.py build        hanya buat dist/dashboard.html dari data yang ada
  python pacelab.py check        laporkan field Garmin yang terbaca (tanpa nilai pribadi)
  python pacelab.py demo         dashboard dari data rekaan (tanpa key, tanpa internet)
  python pacelab.py inspect      struktur respons Garmin (nama field saja, tanpa nilai)
  python pacelab.py ekspor 2026-10-27   simpan lari satu hari untuk Claude chat (ekspor/*.zip; --tanpa-fit)
  python pacelab.py uji          uji data asli RENCANA 23 (kecepatan jam, strides, decoupling, lari bareng, gerbang)

Opsi: --who TAOFIK|REZA|ALL   --since YYYY-MM-DD   --config config.json
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from pacelab.garmin import BASE, ApiError, AuthError, Client, load_key  # noqa: E402
from pacelab.sync import Syncer  # noqa: E402


def load_config(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    for k in ("data_dir", "keys_dir", "output"):
        cfg[k] = str((Path(path).parent / cfg[k]).resolve())
    for a in cfg["athletes"]:
        a["program"] = str((Path(path).parent / a["program"]).resolve())
    return cfg


def pick_athletes(cfg, who):
    if who.upper() == "ALL":
        return cfg["athletes"]
    sel = [a for a in cfg["athletes"] if a["id"] == who.upper()]
    if not sel:
        sys.exit("Atlet '%s' tidak ada di config. Pilihan: %s" % (who, ", ".join(a["id"] for a in cfg["athletes"])))
    return sel


def cmd_sync(cfg, athletes, since, base=BASE, keys=None, delay=0.4):
    until = dt.date.today()
    ok = True
    for a in athletes:
        key = (keys or {}).get(a["id"]) or load_key(a["id"], cfg["keys_dir"])
        if not key:
            print("[x] %s: key tidak ada. Simpan di keys/%s.key atau env GARMIN_KEY_%s" % (a["name"], a["id"], a["id"]))
            ok = False
            continue
        print("[%s] sync %s .. %s" % (a["name"], since, until))
        client = Client(a["id"], key, base=base, cache_dir=str(Path(cfg["data_dir"]).parent / ".token_cache"), delay=delay)
        try:
            res = Syncer(client, Path(cfg["data_dir"]) / a["id"]).run(since, until)
        except AuthError as e:
            print("[x] %s" % e)
            ok = False
            continue
        except ApiError as e:
            print("[x] %s: %s" % (a["name"], e))
            ok = False
            continue
        print("    %d lari baru (total %d), %d hari wellness, %d request%s" % (
            res["new_runs"], res["runs"], res["wellness_days"], res["requests"],
            ("; tidak tersedia: " + ", ".join(sorted(set(res["unavailable"])))) if res["unavailable"] else ""))
    return ok


def cmd_check(cfg, athletes):
    from pacelab.check import report
    for a in athletes:
        print(report(Path(cfg["data_dir"]) / a["id"], a["name"]))


def cmd_inspect(cfg, athletes, base=BASE, today=None):
    from pacelab import sync as S
    end = today or dt.date.today()
    a, b = (end - dt.timedelta(days=2)).isoformat(), end.isoformat()
    calls = [("sleep", S.SLEEP, {"startDate": a, "endDate": b}), ("hrv", S.HRV % (a, b), None),
             ("bodybattery", S.BB, {"startDate": a, "endDate": b}), ("daily", S.DAILY, {"startDate": a, "endDate": b}),
             ("weight", S.WEIGHT % (a, b), {"includeAll": "true"}),
             # docs §7b: Garmin "Strained" (training status) is used only if a personal key may read it; these two
             # paths are Garmin Connect's, not confirmed for the Personal API: inspect just reports what answers
             ("coba: training status (Strained?)", "/metrics-service/metrics/trainingstatus/aggregated/%s" % b, None),
             ("coba: training readiness", "/metrics-service/metrics/trainingreadiness/%s" % b, None)]
    for at in athletes:
        key = load_key(at["id"], cfg["keys_dir"])
        if not key:
            print("[x] %s: key tidak ada" % at["name"])
            continue
        c = Client(at["id"], key, base=base, cache_dir=str(Path(cfg["data_dir"]).parent / ".token_cache"))
        print("== %s (%s .. %s)" % (at["name"], a, b))
        # the latest run: is lap data open to personal keys? (field names only)
        # same query as the sync (the list may answer nothing without a date range); always say what happened
        try:
            last = c.get(S.ACT_LIST, {"start": 0, "limit": 1, "startDate": (end - dt.timedelta(days=30)).isoformat(),
                                      "endDate": b, "activityType": "running"})
        except (ApiError, AuthError) as e:
            last = []
            print("  lari: daftar aktivitas gagal (%s)" % e)
        if last is None:
            print("  lari: daftar aktivitas 404")
        elif not last:
            print("  lari: tidak ada lari dalam 30 hari terakhir")
        # RENCANA 26: may a personal key list activities other than runs? (type names and counts only)
        try:
            alls = c.get(S.ACT_LIST, {"start": 0, "limit": 100, "startDate": (end - dt.timedelta(days=60)).isoformat(), "endDate": b})
        except (ApiError, AuthError) as e:
            alls = None
            print("  aktivitas lain: daftar gagal (%s)" % e)
        if alls is None:
            print("  aktivitas lain: 404 (hanya lari yang bisa diunduh)")
        else:
            kinds = {}
            for x in alls:
                k = S.pick(x, "activityType.typeKey") or "?"
                kinds[k] = kinds.get(k, 0) + 1
            print("  aktivitas lain (60 hari): %s" % (", ".join("%s %d" % kv for kv in sorted(kinds.items())) or "tidak ada"))
        run_calls = []
        if last and last[0].get("activityId"):
            rid = last[0]["activityId"]
            print("  lari: daftar aktivitas (field lari terakhir):")
            for p_, t in S.key_tree(last[0]):
                print("    %s  (%s)" % (p_, t))
            inspect_run(c, rid)
            run_calls = [("lari: ringkasan", S.ACT_SUMMARY % rid, None)] + [("lari: " + n, p % rid, None) for n, p in S.LAP_PATHS]
        for name, path, params in calls + run_calls:
            try:
                resp = c.get(path, params)
            except (ApiError, AuthError) as e:
                print("  %s: %s" % (name, e))
                continue
            if resp is None:
                print("  %s: 404" % name)
                continue
            print("  %s:" % name)
            for p, t in S.key_tree(resp):
                print("    %s  (%s)" % (p, t))


def inspect_run(c, rid):
    """Counts and status only: how dense the per-second data is, and whether the original FIT may be downloaded."""
    from pacelab import fit, sync as S
    try:
        det = c.get(S.ACT_DETAILS % rid, {"maxChartSize": 100000, "maxPolylineSize": 0})
    except (ApiError, AuthError) as e:
        det = None
        print("  lari: details gagal (%s)" % e)
    if isinstance(det, dict):
        rows = len(det.get("activityDetailMetrics") or [])
        print("  lari: data per detik: %d baris diterima dari %s baris (metricsCount), %d jenis metrik"
              % (rows, det.get("metricsCount"), len(det.get("metricDescriptors") or [])))
    try:
        blob = c.get(S.FIT_DOWNLOAD % rid, raw=True)
    except (ApiError, AuthError) as e:
        print("  lari: file FIT gagal (%s)" % e)
        return
    if blob is None:
        print("  lari: file FIT: 404 (tidak dibuka untuk key pribadi)")
        return
    kind = "zip" if blob[:2] == b"PK" else "FIT" if blob[8:12] == b".FIT" else "lain (%r)" % blob[:12]
    try:
        r = fit.read(blob)
        print("  lari: file FIT: BOLEH, %d byte (%s), %d lap, %d record per detik" % (len(blob), kind, len(r["laps"]), r["records"]))
    except (ValueError, KeyError, IndexError) as e:
        print("  lari: file FIT: dijawab %d byte (%s) tapi tidak terbaca: %s" % (len(blob), kind, e))


def cmd_build(cfg, athletes, today=None, out=None):
    from pacelab.build import build
    missing = [a["program"] for a in athletes if isinstance(a["program"], str) and not Path(a["program"]).is_file()]
    if missing:
        print("[x] File program Excel tidak ditemukan:")
        for f in missing:
            print("      %s" % f)
        print("    Copy file Excel ke folder programs\\ dengan nama persis seperti di atas.")
        return None
    path = build(cfg, athletes, today or dt.date.today(), out or cfg["output"])
    print("[i] Dashboard: %s" % path)
    return path


def cmd_ekspor(cfg, athletes, day, with_fit=True, base=BASE, data_dir=None):
    """One day's runs for Claude chat: ekspor/NewPaceLab_<day>.zip (summary, per-second CSV, laps, original FIT)."""
    from pacelab.export import export_day
    from pacelab.program import ProgramError, load_program
    cfg = dict(cfg, data_dir=data_dir or cfg["data_dir"])
    prog = None
    src = athletes[0]["program"] if athletes else None
    if isinstance(src, dict):
        prog = src
    elif src and Path(src).is_file():
        try:
            prog = load_program(src)
        except ProgramError as e:
            print("[!] %s" % e)

    def client_for(a):
        key = load_key(a["id"], cfg["keys_dir"])
        if not key:
            print("[!] %s: key tidak ada, file FIT asli dilewati" % a["name"])
            return None
        return Client(a["id"], key, base=base, cache_dir=str(Path(cfg["data_dir"]).parent / ".token_cache"))

    out = export_day(cfg, athletes, day, prog, client_for if with_fit else None, with_fit)
    print("[i] Ekspor: %s" % out)
    print("    Unggah file zip ini (atau ringkasan.md di dalamnya) ke Claude chat.")
    return out


def cmd_demo(cfg, athletes):
    sys.path.insert(0, str(ROOT / "tools"))
    from mock_garmin import make_server
    srv = make_server()
    demo = dict(cfg, data_dir=str(Path(cfg["data_dir"]).parent / "data-demo"))
    keys = {"TAOFIK": "demo-taofik", "REZA": "demo-reza"}
    cmd_sync(demo, athletes, dt.date.fromisoformat(cfg["since"]), base="http://127.0.0.1:%d" % srv.server_port,
             keys=keys, delay=0)
    srv.shutdown()
    srv.server_close()
    # the demo must work before the real Excel files are in place
    from mock_garmin import demo_program
    athletes = [dict(a, program=a["program"] if Path(a["program"]).is_file() else demo_program()) for a in athletes]
    return cmd_build(demo, athletes, out=str(Path(cfg["output"]).with_name("dashboard-demo.html")))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="all", choices=["all", "sync", "build", "check", "demo", "inspect", "ekspor", "uji"])
    ap.add_argument("tanggal", nargs="?", help="untuk ekspor: YYYY-MM-DD (default hari ini)")
    ap.add_argument("--tanpa-fit", action="store_true", help="ekspor tanpa file FIT asli (FIT memuat GPS)")
    ap.add_argument("--who", default="ALL")
    ap.add_argument("--since", help="tanggal awal (default dari config)")
    ap.add_argument("--config", default=str(ROOT / "config.json"))
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    athletes = pick_athletes(cfg, args.who)
    since = dt.date.fromisoformat(args.since or cfg["since"])
    ok = True
    if args.command in ("all", "sync"):
        ok = cmd_sync(cfg, athletes, since)
    if args.command == "check":
        cmd_check(cfg, athletes)
    if args.command in ("all", "build"):
        ok = bool(cmd_build(cfg, cfg["athletes"])) and ok
    if args.command == "inspect":
        cmd_inspect(cfg, athletes)
    if args.command == "demo":
        cmd_demo(cfg, cfg["athletes"])
    if args.command == "uji":
        from pacelab.uji import run as run_uji

        def client_for(a):
            key = load_key(a["id"], cfg["keys_dir"])
            return Client(a["id"], key, cache_dir=str(Path(cfg["data_dir"]).parent / ".token_cache")) if key else None
        ok = run_uji(dict(cfg, export_dir=str(ROOT / "ekspor")), client_for)
    if args.command == "ekspor":
        try:
            day = dt.date.fromisoformat(args.tanggal) if args.tanggal else dt.date.today()
        except ValueError:
            print("[x] Tanggal harus YYYY-MM-DD, contoh 2026-10-27")
            return 1
        cmd_ekspor(cfg, athletes, day, with_fit=not args.tanpa_fit)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
