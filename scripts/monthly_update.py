#!/usr/bin/env python3
"""Monthly update of the GML4PS Atlas. Prepares one release, does not publish anything.
Steps: (1) export the library (needs the local Zotero API, skip with --no-export), (2) copy the export to data/,
(3) write data/VERSION.json, (4) add a CHANGELOG.md entry with the added, removed and moved papers,
(5) regenerate the figures, (6) set version and date in CITATION.cff.
Version scheme: vYYYY.MM (CalVer), the title of the release is "GML4PS Atlas, <Month YYYY>".
Usage: python3 scripts/monthly_update.py [--no-export] [--version v2026.12] [--cutoff 2026-12-31]"""
import argparse, csv, datetime as dt, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
today = dt.date.today()
ap = argparse.ArgumentParser(); ap.add_argument("--no-export", action="store_true"); ap.add_argument("--version", default=f"v{today.year}.{today.month:02d}")
ap.add_argument("--cutoff", default=today.isoformat(), help="data cutoff, default today"); ap.add_argument("--date", default=None, help="release date; written to CITATION.cff only when given, the maintainer sets it at the release"); a = ap.parse_args()
DATA = ROOT / "data" / "gml4ps_atlas_papers.csv"

def rows(text): return list(csv.DictReader(text.splitlines()))
old_text = subprocess.run(["git", "show", "HEAD:data/gml4ps_atlas_papers.csv"], cwd=ROOT, capture_output=True, text=True).stdout.lstrip("﻿")
old = {r["Key"]: r for r in rows(old_text)} if old_text else {}

if not a.no_export:
    print("1. export from Zotero"); subprocess.run([sys.executable, str(ROOT / "scripts/provenance/export_dracos.py")], check=True)
print("2. copy the export to data/")
shutil.copyfile(ROOT / "DRACOS.csv", DATA)
new = {r["Key"]: r for r in csv.DictReader(open(DATA, encoding="utf-8-sig"))}
j = [{k: v for k, v in r.items()} for r in new.values()]; (ROOT / "data/gml4ps_atlas_papers.json").write_text(json.dumps(j, ensure_ascii=False, indent=1))

print("3. VERSION.json")
sha = hashlib.sha256(DATA.read_bytes()).hexdigest()
(ROOT / "data/VERSION.json").write_text(json.dumps({"version": a.version, "release_date": a.date or "", "data_cutoff": a.cutoff, "papers": len(new), "csv_sha256": sha, "doi": ""}, indent=2) + "\n")

print("4. CHANGELOG.md")
added = [new[k] for k in new if k not in old]; removed = [old[k] for k in old if k not in new]
moved = [(old[k], new[k]) for k in new if k in old and (old[k]["Manual Tags"], old[k]["Subcategory Tags"]) != (new[k]["Manual Tags"], new[k]["Subcategory Tags"])]
short = lambda r: f"- {r['Title'][:90]} ({r['Publication Year']}, {r['Manual Tags'].split(';')[0].strip()})"
entry = [f"## {a.version} ({a.date or "unreleased"}, data cutoff {a.cutoff})", "", f"{len(new)} papers: {len(added)} added, {len(removed)} removed, {len(moved)} re-sorted.", ""]
if added: entry += ["Added:"] + [short(r) for r in added[:40]] + ([f"- and {len(added) - 40} more"] if len(added) > 40 else []) + [""]
if removed: entry += ["Removed:"] + [short(r) for r in removed[:40]] + [""]
if moved: entry += ["Re-sorted:"] + [f"- {n['Title'][:70]}: {o['Manual Tags'].split(';')[0].strip()} {o['Subcategory Tags']} -> {n['Manual Tags'].split(';')[0].strip()} {n['Subcategory Tags']}" for o, n in moved[:40]] + [""]
cl = ROOT / "CHANGELOG.md"; prev = cl.read_text() if cl.exists() else "# Changelog\n\n"
head, _, rest = prev.partition("\n\n"); cl.write_text(head + "\n\n" + "\n".join(entry) + "\n" + rest)
print(f"   {len(added)} added, {len(removed)} removed, {len(moved)} re-sorted")

print("5. figures")
subprocess.run([sys.executable, str(ROOT / "scripts/make_figures.py")], cwd=ROOT, check=False)

print("6. CITATION.cff")
cff = ROOT / "CITATION.cff"; t = cff.read_text()
t = re.sub(r'^version: .*$', f'version: "{a.version}"', t, flags=re.M)
if a.date: t = re.sub(r'^#? ?date-released: .*$', f'date-released: {a.date}', t, flags=re.M)
cff.write_text(t)
print(f"\nPrepared {a.version}. Review `git diff`, commit and push. Release, tag and the DOI step stay with the maintainer.")
