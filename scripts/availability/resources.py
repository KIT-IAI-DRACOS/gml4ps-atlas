#!/usr/bin/env python3
"""Fills the Resources tab: appends one row per paper that releases code, its own dataset or weights (from data/availability.csv and the
link checks) to data/datasets_benchmarks.csv, and writes data/named_data_sources.csv (families of public data sources the papers name).
Curated rows (origin empty) stay as they are. Usage: resources.py LINKS.jsonl"""
import csv, json, re, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
L = {json.loads(l)["url"]: json.loads(l) for l in open(sys.argv[1]) if l.strip()}
norm = lambda u: (u or "").replace("\\_", "_").replace("\xad", "").replace(" ", "").rstrip(".,;:)")
A = list(csv.DictReader(open(ROOT / "data/availability.csv", encoding="utf-8-sig")))
f = ROOT / "data/datasets_benchmarks.csv"; cur = list(csv.DictReader(open(f, encoding="utf-8-sig")))
cols = list(cur[0].keys())
for c in ("formats", "platform", "last_update", "link_status", "source_key", "origin"):
    if c not in cols: cols.append(c)
keep = [r for r in cur if r.get("origin") != "survey"]
for r in keep: r.setdefault("origin", "curated")
rows = []
for a in A:
    kinds = [n for n, ok in (("code", a["code_level"] == "C3"), ("dataset", a["data_level"] == "D4"), ("weights", a["weights_level"] == "W1")) if ok]
    if not kinds: continue
    info = [L.get(norm(a[k])) or {} for k in ("code_url", "data_url", "weights_url") if a[k]]
    lic = next((i.get("license") for i in info if i.get("license")), ""); push = max((i.get("pushed", "") for i in info), default="")
    fm = set(x.strip() for x in (a["formats"] or "").split(";") if x.strip())
    for i in info: fm |= set((i.get("formats") or {}).keys())
    st = {a["code_link_status"], a["data_link_status"], a["weights_link_status"]} - {""}
    rows.append({"name": a["Title"][:120], "type": " + ".join(kinds), "tasks": a["Category"], "year": a["Year"], "license_data": lic or "unchecked", "link": a["data_url"], "code_link": a["code_url"], "weights_link": a["weights_url"],
                 "formats": "; ".join(sorted(fm)), "platform": a["platforms"], "last_update": push, "link_status": "/".join(sorted(st)), "source_key": a["Key"], "origin": "survey"})
rows.sort(key=lambda r: (-int(r["year"] or 0), r["name"]))
with open(f, "w", newline="", encoding="utf-8-sig") as o:
    w = csv.DictWriter(o, fieldnames=cols, extrasaction="ignore", restval=""); w.writeheader(); w.writerows(keep + rows)
print(len(keep), "curated +", len(rows), "survey rows")
FAM = [("IEEE 118-bus", r"ieee[- ]?118|(?<!\d)118[- ]bus"), ("IEEE 39-bus (New England)", r"ieee[- ]?39|(?<!\d)39[- ]bus|new england"), ("IEEE 14-bus", r"ieee[- ]?14(?!\d)|(?<!\d)14[- ]bus"), ("IEEE 30-bus", r"ieee[- ]?30(?!\d)|(?<!\d)30[- ]bus"), ("IEEE 33-bus", r"ieee[- ]?33|(?<!\d)33[- ]bus"),
       ("IEEE 57-bus", r"ieee[- ]?57|(?<!\d)57[- ]bus"), ("IEEE 300-bus", r"ieee[- ]?300|(?<!\d)300[- ]bus"), ("IEEE 24-bus (RTS)", r"ieee[- ]?24|(?<!\d)24[- ]bus|rts[- ]?(?:79|96|gmlc)"), ("IEEE 123-bus", r"ieee[- ]?123|(?<!\d)123[- ]bus"), ("IEEE 69-bus", r"ieee[- ]?69|(?<!\d)69[- ]bus"),
       ("IEEE 9-bus", r"ieee[- ]?9(?!\d)|(?<!\d)9[- ]bus"), ("IEEE 13-bus", r"ieee[- ]?13(?!\d)|(?<!\d)13[- ]bus"), ("MATPOWER cases", r"matpower"), ("PGLib-OPF", r"pglib|power grid lib"), ("SimBench", r"simbench"), ("Grid2Op / L2RPN", r"grid2op|l2rpn"),
       ("PowerGraph", r"powergraph"), ("ERCOT", r"ercot"), ("NREL", r"nrel|nlr\b"), ("PJM", r"\bpjm\b"), ("NYISO", r"nyiso"), ("ISO-NE", r"iso[- ]?ne|new england iso"), ("SDWPF (wind power, Baidu)", r"sdwpf|baidu kdd"), ("Pecan Street", r"pecan"), ("UCI household power", r"uci|household electric"), ("ENTSO-E", r"entso"), ("GEFCom", r"gefcom|global energy forecasting"),
       ("Kaggle datasets", r"kaggle"), ("Texas 2000-bus (ACTIVSg)", r"activsg|texas.*2000|(?<!\d)2000[- ]bus")]
cnt = collections.Counter()
for a in A:
    s = (a["data_sources"] or "").lower()
    if not s: continue
    for name, rx in FAM:
        if re.search(rx, s): cnt[name] += 1
with open(ROOT / "data/named_data_sources.csv", "w", newline="", encoding="utf-8-sig") as o:
    w = csv.writer(o); w.writerow(["source", "papers"]); [w.writerow(x) for x in cnt.most_common()]
print(cnt.most_common(8))
