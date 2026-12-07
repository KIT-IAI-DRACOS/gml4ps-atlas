#!/usr/bin/env python3
"""Step 1 of the availability protocol (docs/AVAILABILITY_PROTOCOL.md): rule-based extraction of code and data links and
availability statements from the full texts. No judgment here. Usage: extract.py OUT.json [--md DIR]"""
import csv, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
MD = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-markdown"
HOSTS = r"github\.com|gitlab\.[a-z.]+|bitbucket\.org|zenodo\.org|figshare\.com|huggingface\.co|kaggle\.com|osf\.io|dataverse\.[a-z.]+|ieee-dataport\.org|data\.mendeley\.com|codeocean\.com|sourceforge\.net|drive\.google\.com|dropbox\.com|github\.io|gitee\.com|doi\.org/10\.5281|doi\.org/10\.6084|doi\.org/10\.17632|doi\.org/10\.21227|data\.mendeley|datadryad\.org|dx\.doi\.org/10\.5281|nrel\.gov|nlr\.gov|ercot\.com|pjm\.com|entsoe\.eu|matpower\.org|pandapower|pypsa|zenodo"
URL = re.compile(r"https?://[^\s)\]>}\"'<]+|(?:www\.)?(?:github|gitlab)\.com/[^\s)\]>}\"'<]+", re.I)
STMT = re.compile(r"data availability|code availability|availability of (?:data|code)|available (?:up)?on (?:reasonable )?request|upon (?:reasonable )?request|publicly available|openly available|open[- ]source|will be (?:made )?(?:publicly )?(?:available|released)|code (?:is|are) available|data (?:is|are) available|source code|our code|code and data|data and code|data sharing|not publicly|proprietary|confidential|non-disclosure", re.I)
DATAKW = re.compile(r"\b(?:data ?sets?|benchmark|test (?:system|case)s?|IEEE[- ]?\d+|[Mm]atpower|MATPOWER|pandapower|ERCOT|NREL|PecanStreet|Pecan Street|simulated|synthetic data|real[- ]world data|collected from|obtained from|provided by|publicly|proprietary)\b")
def clean(u): return u.rstrip(".,;:)\"'")
out = {}
keys = [r["Key"] for r in csv.DictReader(open(ROOT / "DRACOS.csv", encoding="utf-8-sig"))]
for k in keys:
    f = MD / f"{k}.md"
    if not f.exists(): out[k] = {"md": False}; continue
    t = f.read_text(errors="ignore")
    m = None
    for m in re.finditer(r"^#{1,4}\s*(?:\d+\.?\s*)?(?:references|bibliography|literature cited)\s*$", t, re.I | re.M): pass
    body = t[:m.start()] if m and m.start() > len(t) * 0.35 else t
    urls, seen = [], set()
    for u in URL.finditer(body):
        url = clean(u.group(0))
        if url.lower() in seen: continue
        if not re.search(HOSTS, url, re.I) and not re.search(r"\.(csv|zip|tar|gz|h5|hdf5|mat|pt|pth|ckpt|npz|json|xlsx)$", url, re.I): continue
        seen.add(url.lower()); urls.append({"url": url, "ctx": body[max(0, u.start() - 220):u.end() + 160].replace("\n", " ")})
    stm, seen_s = [], set()
    for par in re.split(r"\n\s*\n", body):
        if STMT.search(par) and len(par) < 2500:
            p = re.sub(r"\s+", " ", par).strip()[:700]
            if p[:80] not in seen_s: seen_s.add(p[:80]); stm.append(p)
    ds = []
    for sent in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", body)):
        if DATAKW.search(sent) and 40 < len(sent) < 400:
            ds.append(sent)
            if len(ds) >= 8: break
    out[k] = {"md": True, "data_sentences": ds, "urls": urls, "statements": stm[:6], "refcut": bool(m and m.start() > len(t) * 0.35), "chars": len(t)}
Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False))
n = len(out); has = sum(1 for v in out.values() if v.get("urls")); st = sum(1 for v in out.values() if v.get("statements")); nomd = sum(1 for v in out.values() if not v["md"])
print(f"{n} papers, no markdown {nomd}, with code/data links {has}, with availability statements {st}")
