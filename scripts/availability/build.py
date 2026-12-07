#!/usr/bin/env python3
"""Step 4 of the availability protocol: merge extraction, model verdicts and link checks into data/availability.csv.
Usage: build.py EXTRACT.json CLASSIFIED.jsonl LINKS.jsonl OUT.csv [--manual MANUAL.json]"""
import csv, json, re, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
E = json.load(open(sys.argv[1])); C = {j["Key"]: j for j in (json.loads(l) for l in open(sys.argv[2]) if l.strip())}
L = {}
for l in open(sys.argv[3]):
    if l.strip(): r = json.loads(l); L[r["url"]] = r
M = json.load(open(sys.argv[sys.argv.index("--manual") + 1])) if "--manual" in sys.argv else {}   # manual decisions: {key: {code_url:..., code_status:..., note:...}}
norm = lambda u: (u or "").replace("\\_", "_").replace("\xad", "").replace(" ", "").rstrip(".,;:)")
TESTS = re.compile(r"ieee|matpower|pglib|power grid lib|\\bbus\\b|bus system|case\\d|pandapower|simbench|texas|activsg|cigre|nordic|new england|\\brts\\b|kundur|wecc|polish|pegase|synthetic|simulat|opendss|test (?:system|feeder|case)|feeder|grid2op|l2rpn", re.I)
papers = list(csv.DictReader(open(ROOT / "DRACOS.csv", encoding="utf-8-sig")))
CATS = {'#forecasting': 'Forecasting', '#grid-analysis': 'Grid Topology & State', '#optimization-control': 'Optimization & Control', '#faults-reliability': 'Stability & Reliability', '#cybersecurity': 'Cybersecurity', '#data-management': 'Data Management', '#survey': 'Foundational & Surveys', '#datasets': 'Foundational & Surveys', '#methodology': 'Foundational & Surveys', '#emerging-apps': 'Emerging Apps'}
def status(u):
    r = L.get(norm(u))
    if not r: return "unchecked", {}
    s = r["status"]; ok = s in ("200", "202", "empty")
    return ("empty" if s == "empty" else "live" if ok else "blocked" if s in ("403", "401", "moved-domain") else "dead"), r
rows = []
for p in papers:
    k = p["Key"]; c = C.get(k, {}); m = M.get(k, {})
    cat = next((CATS[t.strip()] for t in p["Manual Tags"].split(";") if t.strip() in CATS), "")
    out = {"Key": k, "Title": p["Title"], "Year": p["Publication Year"], "Category": cat}
    if k not in E or not E[k].get("md"): out.update({"code_level": "unchecked", "data_level": "unchecked", "weights_level": "unchecked", "checked_by": "no full text"}); rows.append(out); continue
    for kind, lvl_key, url_key, pre in (("code", "code", "code_url", "C"), ("data", "data", "data_url", "D"), ("weights", "weights", "weights_url", "W")):
        lvl = m.get(f"{kind}_level") or c.get(lvl_key) or ("W0" if kind == "weights" else pre + "0"); url = norm(m.get(url_key) or c.get(url_key)); st, r = status(url) if url else ("", {})
        if kind == "data" and lvl == "D3":   # standard test grids give topology and parameters only, the data is simulated by the authors: not a public dataset
            srcs = [x.strip() for x in (c.get("data_sources") or []) if x.strip()]
            lvl = "D0" if not srcs else ("D5" if all(TESTS.search(x) for x in srcs) else "D3")
        if lvl in ("C3", "D4", "W1") and not re.match(r"https?://|(?:www\\.)?(?:github|gitlab)\\.com", url or "", re.I):
            lvl = {"C": "C1", "D": "D0", "W": "W0"}[pre]; url = ""; out["evidence"] = (out.get("evidence") or "") + f" [{kind}: no usable URL]"
        if url and lvl in ("C3", "D4", "W1"):
            if st in ("dead", "empty"): lvl = {"C": "C2", "D": "D2", "W": "W0"}[pre]
        out.update({f"{kind}_level": lvl, f"{kind}_url": url, f"{kind}_link_status": st})
        if kind == "code" and r: out["license"] = r.get("license", ""); out["last_push"] = r.get("pushed", ""); out["repo_files"] = r.get("files", "")
        if r.get("formats"): out.setdefault("formats", {}).update(r["formats"]) if isinstance(out.get("formats"), dict) else out.update({"formats": dict(r["formats"])})
        out.setdefault("platforms", set()).add(r.get("platform", "")) if r else None
    fm = set(c.get("formats") or []); 
    if isinstance(out.get("formats"), dict): fm |= set(out["formats"])
    out["formats"] = "; ".join(sorted(x for x in fm if x)); out["platforms"] = "; ".join(sorted(x for x in out.get("platforms", set()) if x))
    out["data_sources"] = "; ".join(c.get("data_sources") or []); out["evidence"] = (m.get("note") or c.get("quote") or "")[:300]; out["checked_by"] = "manual" if m else "local model + link check"
    rows.append(out)
cols = ["Key", "Title", "Year", "Category", "code_level", "code_url", "code_link_status", "data_level", "data_url", "data_link_status", "data_sources", "weights_level", "weights_url", "weights_link_status", "formats", "platforms", "license", "last_push", "repo_files", "evidence", "checked_by"]
with open(sys.argv[4], "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
for lv in ("code_level", "data_level", "weights_level"): print(lv, sorted(collections.Counter(r.get(lv) for r in rows).items()))
