#!/usr/bin/env python3
"""Export the DRACOS Zotero group (local API) to
  1. a private full CSV (Zotero's own columns)                  -> PRIVATE_DIR/DRACOS_full.csv
  2. the public CSV for the webpage (minimal columns, category tags only) -> WEB/DRACOS.csv
  3. the data-driven TikZ figures of the review (numbers rewritten) -> TIKZ/*.tex
Scope: all papers that carry a category tag. Nothing is committed or pushed; the wrapper shows the git diff.
Usage: [MAX_YEAR=2026] export_dracos.py [--write] [--tikz-only] [--last-year 2026]
MAX_YEAR (paper only, Martin 2026-12-16): papers dated after it are left out of every TikZ figure of the paper, also the all-years
applications overview. The webpage export (CSV, index.html) always keeps every paper.   (without --write: dry run, prints the counts only)"""
import argparse, csv, html, json, math, os, re, sys, time, urllib.parse, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

GROUP = "5580131"
WEB = Path.home() / "git-github/graph-ml-power-sys"
TIKZ = Path.home() / "git-overleaf/graph-ml-power-systems/revision/tikz"
PRIVATE_DIR = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-export"
# category tag -> figure category (same grouping as the webpage's TAG_MAP)
CATS = {"#forecasting": "Forecasting", "#grid-analysis": "Grid", "#optimization-control": "Optimization",
        "#faults-reliability": "Faults", "#cybersecurity": "Cyber", "#data-management": "Data",
        "#survey": "Foundational", "#datasets": "Foundational", "#methodology": "Foundational", "#emerging-apps": "Emerging",
        "#markets-emissions": "Markets"}
HDR = {"Zotero-API-Version": "3"}
ap = argparse.ArgumentParser(); ap.add_argument("--write", action="store_true"); ap.add_argument("--last-year", type=int, default=2026)
ap.add_argument("--tikz-only", action="store_true")
a = ap.parse_args()


def get(path, raw=False):
    r = urllib.request.urlopen(urllib.request.Request(f"http://localhost:23119/api/groups/{GROUP}/{path}", headers=HDR), timeout=120)
    return r.read().decode("utf-8") if raw else json.load(r)


def paged(path, raw=False):
    start = 0
    while True:
        b = get(f"{path}{'&' if '?' in path else '?'}limit=100&start={start}", raw)
        if not b or (raw and len(b.strip().split('\n')) < 2): return
        yield b
        start += 100


def norm_doi(doi, url):
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", (doi or "").strip().lower())
    if doi: return doi
    m = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", (url or "").lower())
    return f"10.48550/arxiv.{m.group(1)}" if m else ""


TOP2CAT = {"Forecasting": "Forecasting", "Grid Analysis": "Grid", "Optimization & Control": "Optimization", "Stability & Reliability": "Faults",
           "Cybersecurity": "Cyber", "Data Management": "Data", "Foundational & Surveys": "Foundational", "Emerging Apps": "Emerging", "Markets & Emissions": "Markets"}
colls = {}
for page in paged("collections"):
    for c in page: colls[c["key"]] = c["data"]
top_cat = {k: TOP2CAT.get(d["name"]) for k, d in colls.items() if not d.get("parentCollection")}


# --- fetch papers (top-level, not notes/attachments) -----------------------------------------
papers = []
for page in paged("items/top"):
    for x in page:
        d = x["data"]
        if d["itemType"] in ("note", "attachment"): continue
        tags = [t["tag"] for t in d.get("tags", [])]
        cat_tags = [t for t in tags if t in CATS]
        if not cat_tags: continue
        if "#extra-coverage" in tags and not os.environ.get("INCLUDE_EXTRA_COVERAGE"): continue  # Martin 2026-12-10: keyword-extension papers stay outside the survey
        m = re.search(r"(19|20)\d{2}", d.get("date", "") or "")
        authors = "; ".join(f"{c.get('lastName', '')}, {c.get('firstName', '')}".strip(", ") if "lastName" in c else c.get("name", "")
                            for c in d.get("creators", []) if c.get("creatorType") == "author")
        venue = d.get("publicationTitle") or d.get("proceedingsTitle") or d.get("bookTitle") or d.get("repository") or d.get("publisher") or ""
        papers.append({"Key": x["key"], "Item Type": d["itemType"], "Publication Year": m.group(0) if m else "", "Author": authors,
                       "Title": d.get("title", ""), "Publication Title": venue, "DOI": d.get("DOI", ""), "Url": d.get("url", ""),
                       "Date": d.get("date", ""), "_doi": norm_doi(d.get("DOI", ""), d.get("url", "")), "Manual Tags": "; ".join(cat_tags), "Subcategory Tags": "; ".join(sorted(t for t in tags if re.match(r"#(cy|dm|ea|fc|ga|me|oc|sr)-", t))), "Subcategory": "; ".join(sorted(colls[c]["name"] for c in d.get("collections", []) if colls.get(c, {}).get("parentCollection") and top_cat.get(colls[c]["parentCollection"]) == CATS[cat_tags[0]])), "_cat": CATS[cat_tags[0]], "_year": int(m.group(0)) if m else None})
print(f"{len(papers)} papers with a category tag; {sum(1 for p in papers if p['_year'] is None)} without a year")
if not a.write: sys.exit(0)

if not a.tikz_only:  # --tikz-only: skip citations, CSVs and index.html, rewrite only the TikZ figures of the paper
    # --- citation counts (OpenAlex, cached in PRIVATE_DIR/citations.json, refreshed when older than 30 days) --------------------------
    CACHE = PRIVATE_DIR / "citations.json"; TODAY = time.strftime("%Y-%m-%d"); MAX_AGE = 30 * 86400
    PRIVATE_DIR.mkdir(parents=True, exist_ok=True)
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    fresh = lambda e: e and e.get("doi") and "refs" in e and time.time() - time.mktime(time.strptime(e["date"], "%Y-%m-%d")) < MAX_AGE
    todo = [p for p in papers if p["_doi"] and not ("," in p["_doi"] or "|" in p["_doi"]) and not (fresh(cache.get(p["Key"])) and cache[p["Key"]]["doi"] == p["_doi"])]
    by_doi = defaultdict(list)
    for p in todo: by_doi[p["_doi"]].append(p["Key"])
    dois, failed = list(by_doi), 0
    for i in range(0, len(dois), 50):
        chunk = dois[i:i + 50]
        q = {"filter": "doi:" + "|".join(chunk), "per-page": "50", "select": "id,doi,cited_by_count,referenced_works"}
        if os.environ.get("OPENALEX_API_KEY"): q["api_key"] = os.environ["OPENALEX_API_KEY"]
        try:
            res = json.load(urllib.request.urlopen("https://api.openalex.org/works?" + urllib.parse.urlencode(q, safe=":|/"), timeout=60))["results"]
        except Exception as e:
            failed += len(chunk); print("OpenAlex request failed:", str(e)[:100]); continue
        short = lambda u: (u or "").replace("https://openalex.org/", "")
        got = {re.sub(r"^https?://doi\.org/", "", (r.get("doi") or "")).lower(): r for r in res}
        for d in chunk:
            r = got.get(d) or {}
            for k in by_doi[d]: cache[k] = {"doi": d, "count": r.get("cited_by_count"), "oa": short(r.get("id")), "refs": [short(x) for x in r.get("referenced_works", [])], "date": TODAY, "source": "openalex"}
        time.sleep(0.2)
    CACHE.write_text(json.dumps(cache, indent=0))
    for p in papers:
        e = cache.get(p["Key"]) or {}
        p["Citations"] = e["count"] if e.get("doi") == p["_doi"] and e.get("count") is not None else ""
    # citation edges between library papers: [citing key, cited key]
    oa2key = {(cache.get(p["Key"]) or {}).get("oa"): p["Key"] for p in papers if (cache.get(p["Key"]) or {}).get("oa") and cache[p["Key"]].get("doi") == p["_doi"]}
    edges = sorted({(p["Key"], oa2key[r]) for p in papers for r in (cache.get(p["Key"]) or {}).get("refs", []) if r in oa2key and oa2key[r] != p["Key"]})
    print(f"citations: {sum(1 for p in papers if p['Citations'] != '')} of {len(papers)} papers have a count ({len(dois)} DOIs queried, {failed} failed requests)")

    # --- 1. private full CSV ----------------------------------------------------------------------
    PRIVATE_DIR.mkdir(parents=True, exist_ok=True)
    with open(PRIVATE_DIR / "DRACOS_full.csv", "w", encoding="utf-8-sig") as f:
        first = True
        for chunk in paged("items/top?format=csv", raw=True):
            lines = chunk.split("\n", 1)
            f.write(chunk if first else lines[1] if len(lines) > 1 else "")
            first = False

    # --- 2. public CSV ----------------------------------------------------------------------------
    COLS = ["Key", "Item Type", "Publication Year", "Author", "Title", "Publication Title", "DOI", "Url", "Date", "Manual Tags", "Subcategory", "Citations", "Subcategory Tags"]
    with open(WEB / "DRACOS.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore", quoting=csv.QUOTE_MINIMAL); w.writeheader()
        for p in sorted(papers, key=lambda p: (p["_year"] or 0, p["Title"])): w.writerow(p)


    # --- plain HTML table for readers without JavaScript (and search engines): filled between markers in index.html -------------------
    def esc(x): return html.escape(str(x), quote=True)
    rows = []
    for p in sorted(papers, key=lambda p: (p["Manual Tags"], -(p["_year"] or 0), p["Title"])):
        url = p["Url"] or (f"https://doi.org/{p['DOI']}" if p["DOI"] else "")
        title = f'<a href="{esc(url)}">{esc(p["Title"])}</a>' if url else esc(p["Title"])
        rows.append(f"<tr><td>{p['Publication Year']}</td><td>{title}</td><td>{esc(p['Author'])}</td><td>{esc(p['Publication Title'])}</td><td>{esc(p['Subcategory'])}</td><td>{p['Citations']}</td></tr>")
    table = "<table><thead><tr><th>Year</th><th>Title</th><th>Authors</th><th>Venue</th><th>Subcategory</th><th>Citations</th></tr></thead><tbody>\n" + "\n".join(rows) + "\n</tbody></table>"
    page = (WEB / "index.html").read_text()
    page = re.sub(r"(<!-- NOSCRIPT-TABLE:START -->).*?(<!-- NOSCRIPT-TABLE:END -->)", lambda m: m.group(1) + "\n" + table + "\n" + m.group(2), page, flags=re.S)
    (WEB / "index.html").write_text(page)
    (WEB / "meta.json").write_text(json.dumps({"updated": TODAY, "papers": len(papers)}))
    (WEB / "edges.json").write_text(json.dumps(edges, separators=(",", ":")))
    print(len(edges), "citation edges between library papers (edges.json)")

# --- 3. TikZ figures --------------------------------------------------------------------------
MAXY = int(os.environ.get("MAX_YEAR") or 0)
if MAXY: papers = [p for p in papers if not (p["_year"] and p["_year"] > MAXY)]; print(f"MAX_YEAR={MAXY}: {len(papers)} papers in the paper figures")
Y0, Y1 = 2018, a.last_year
years = list(range(Y0, Y1 + 1))
inyr = [p for p in papers if p["_year"] and Y0 <= p["_year"] <= Y1]
total = Counter(p["_year"] for p in inyr)


# publications per year (stacked by type)
tp = {"journalArticle": 0, "conferencePaper": 1, "preprint": 2}
by = [Counter() for _ in range(4)]
for p in inyr: by[tp.get(p["Item Type"], 3)][p["_year"]] += 1
f = TIKZ / "publications_per_year_tikz.tex"; t = f.read_text()
out, pos, k = [], 0, 0
for m in re.finditer(r"(\\addplot\[fill=\w+\]\s*)coordinates \{[^}]*\};", t):
    out.append(t[pos:m.start()]); out.append(m.group(1) + "coordinates {" + " ".join(f"({y},{by[k][y]})" for y in years) + "};"); pos = m.end(); k += 1
out.append(t[pos:]); t = "".join(out)
t = re.sub(r"(% totals\n).*?(\\end\{axis\})", lambda m: m.group(1) + "".join(f"\\node[anchor=south,font=\\small] at (axis cs:{y},{total[y]}) {{{total[y]}}};\n" for y in years) + m.group(2), t, flags=re.S)
ymax = int(math.ceil(max(total.values()) * 1.15 / 10) * 10)
t = re.sub(r"ymin=0, ymax=\d+, ytick=\{0,50,\.\.\.,\d+\}", f"ymin=0, ymax={ymax}, ytick={{0,50,...,{ymax // 50 * 50}}}", t)
t = re.sub(r"xtick=\{\d+,\.\.\.,\d+\}, xmin=[\d.]+, xmax=[\d.]+", f"xtick={{{Y0},...,{Y1}}}, xmin={Y0 - 0.6}, xmax={Y1 + 0.6}", t)
t = t.replace("% Values read off the existing figure (stacked segments per publication type)", "% Generated by export_dracos.py from the Zotero library (stacked segments per publication type)")
f.write_text(t)

# category trends (6 plotted categories, same order as the plot lines)
order = ["Forecasting", "Grid", "Optimization", "Faults", "Cyber", "Data"]
ty = list(range(max(Y0, Y1 - 4), Y1 + 1))
cum = {c: [sum(1 for p in inyr if p["_cat"] == c and p["_year"] <= y) for y in ty] for c in order}
shr = {c: [round(100 * sum(1 for p in inyr if p["_cat"] == c and p["_year"] == y) / total[y], 1) if total[y] else 0 for y in ty] for c in order}
f = TIKZ / "topic_trend_category_trends_tikz.tex"; t = f.read_text()
plots = list(re.finditer(r"(\\addplot\[color=\w+,mark=\*,line width=1\.2pt,mark size=2pt\]) coordinates \{[^}]*\};", t)); assert len(plots) == 12
out, pos = [], 0
for n, m in enumerate(plots):
    c = order[n % 6]; vals = cum[c] if n < 6 else shr[c]
    out.append(t[pos:m.start()]); out.append(m.group(1) + " coordinates {" + " ".join(f"({y},{v})" for y, v in zip(ty, vals)) + "};"); pos = m.end()
out.append(t[pos:]); t = "".join(out)
t = re.sub(r"xtick=\{\d+,\.\.\.,\d+\},xmin=[\d.]+,xmax=[\d.]+", f"xtick={{{ty[0]},...,{ty[-1]}}},xmin={ty[0] - 0.2},xmax={ty[-1] + 0.2}", t)
f.write_text(t)

# applications overview (donut by category, all years)
names = {"Faults": ("catFaults", "Fault Diagnosis, Stability, and Reliability"), "Forecasting": ("catForecasting", "Forecasting"),
         "Optimization": ("catOptimization", "Optimization and Control"), "Grid": ("catGrid", "Grid Analysis"),
         "Cyber": ("catCyber", "Cybersecurity"), "Data": ("catData", "Data Management"),
         "Foundational": ("catFoundational", "Foundational \\& Surveys"), "Emerging": ("catEmerging", "Emerging Apps"),
         "Markets": ("catMarkets", "Markets and Emissions")}
WHITE_TEXT = {"Forecasting", "Data", "Emerging", "Markets"}          # percent labels: white on dark Tol-muted fills, dark grey on light ones
cnt = Counter(p["_cat"] for p in papers); N = len(papers)
rank = sorted(names, key=lambda c: -cnt[c])
f = TIKZ / "applications_overview_tikz.tex"; t = f.read_text()
head = t[:t.index("\\path[fill=")]; tail_start = t.index("\\end{tikzpicture}")
body, ang, legend = [], 139.0, []
for c in rank:
    if not cnt[c]: continue
    col, label = names[c]; span = 360.0 * cnt[c] / N; a1 = ang + span
    body.append(f"\\path[fill={col},draw=white,line width=0.4pt] ({ang:.6f}:2.700000) -- ({ang:.6f}:5.000000) arc ({ang:.6f}:{a1:.6f}:5.000000) -- ({a1:.6f}:2.700000) arc ({a1:.6f}:{ang:.6f}:2.700000) -- cycle;")
    pct = 100 * cnt[c] / N
    if pct >= 7: body.append(f"\\node[text={'white' if c in WHITE_TEXT else 'black!80'}] at ({(ang + a1) / 2:.6f}:3.850000) {{{pct:.1f}\\%}};")
    ang = a1
body.append(f"\\node[text=black!75,align=center] at (0,0) {{{N}\\\\papers}};")
for n, c in enumerate([c for c in rank if cnt[c]]):
    col, label = names[c]; y = 4.11 - 1.15 * n
    body.append(f"\\fill[{col}] (6.3,{y:.6f}) rectangle +(0.18,0.18); \\node[anchor=west] at (6.55,{y + 0.09:.6f}) {{{label} \\hspace{{2mm}} {cnt[c]}}};")
f.write_text(head + "\n".join(body) + "\n" + t[tail_start:])
print("wrote:", WEB / "DRACOS.csv", "| tikz: publications_per_year, topic_trend_category_trends, applications_overview | private:", PRIVATE_DIR / "DRACOS_full.csv")
print("papers per year:", dict(sorted(total.items())), "| categories:", dict(cnt))
