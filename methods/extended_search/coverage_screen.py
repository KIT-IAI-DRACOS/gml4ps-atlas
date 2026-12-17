#!/usr/bin/env python3
"""Screen papers that a wider Scopus search finds but the survey lacks, with the KIT local model, by title + abstract.
Background job: resumable (skips EIDs already in OUT), one request per paper, shared KIT counter (quota_used.json).
The model must QUOTE the abstract for both the graph-learning method and the electric-power task; without both
quotes the paper is excluded (this keeps the model from including everything with "graph" and "power").
Nothing is written to Zotero. The user reviews the includes one at a time (SKILL.md, "Keyword coverage").

Papers that are not in English are excluded by a rule before any model call (reason "not in English"), see not_english().

Input: a Scopus export as CSV, or JSON list of Scopus rows (fields Title, Abstract, Author Keywords, EID, DOI, Year,
Document Type, Cited by). Rows with insurvey=True, or whose DOI/title is in DRACOS.csv, are skipped.
Usage: coverage_screen.py IN.(csv|json) OUT.jsonl [--workers 3] [--budget 1800] [--model alias.complex-local] [--min-cited 0]
       coverage_screen.py --summary OUT.jsonl SUMMARY.csv
Start in background:  nohup python3 -I coverage_screen.py IN OUT.jsonl > OUT.log 2>&1 &   (KIT_API_KEY from ~/.zshrc)"""
import argparse, csv, json, os, re, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

URL = "https://ki-toolbox.scc.kit.edu/api/chat/completions"
# --provider blablador: Helmholtz Blablador (FZ Juelich), same GLM-5.3 as KIT complex-local, no daily quota,
# rate limit ~20 requests/min per model for external keys (429 -> wait and retry). Key: BLABLADOR_API_KEY in ~/.zshrc.
PROVIDERS = {"kit": ("https://ki-toolbox.scc.kit.edu/api/chat/completions", "KIT_API_KEY", "alias.complex-local"),
             "blablador": ("https://api.blablador.fz-juelich.de/v1/chat/completions", "BLABLADOR_API_KEY", "alias-glm-5.3-flash")}
QF = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-markdown/quota_used.json"
WEB_CSV = Path.home() / "git-github/graph-ml-power-sys/DRACOS.csv"
CATS = ("#forecasting #grid-analysis #optimization-control #faults-reliability #cybersecurity "
        "#data-management #emerging-apps #survey #methodology").split()

PROMPT = """You screen papers for a review of graph MACHINE LEARNING in electric power systems.
INCLUDE only if BOTH hold:
(a) a learning method on a graph is implemented or evaluated in the paper: GNN, graph convolution, graph attention,
    graph transformer, graph RL, spatiotemporal graph network, or non-neural graph ML (spectral clustering, graph signal
    processing, random walks). NOT enough: knowledge-graph construction without a trained graph model, graph mining
    without learning, "graph" only as a word, GNN only mentioned or only a baseline, LSTM/CNN/transformer without a graph.
(b) the task is about an ELECTRIC power system or grid: transmission, distribution, generation, load, wind/PV power,
    markets, protection, stability, power flow, state estimation, EV charging load, grid cybersecurity, power equipment
    in the grid. NOT: water, gas or heat networks alone, traffic, mechanical power transmission (gearboxes, trains),
    chip/circuit power, telecom/IoT without grid data, batteries alone.
Also exclude non-English papers, conference front matter, errata and retracted papers.
Quote the abstract exactly for (a) and (b). If you cannot quote a sentence for both, decide "exclude".
If included, propose ONE category from: {cats}, and say in one sentence what the graph model does.
Say how sure you are. Use "low" whenever the abstract leaves it open (e.g. unclear whether a graph model is trained,
whether the network is electric, or which category fits), and name what is unclear.
Answer only with JSON:
{{"decision": "include"|"exclude", "confidence": "high"|"low", "uncertain_about": "<what is unclear, or empty>",
 "quote_graph_ml": "<exact words or empty>", "quote_power": "<exact words or empty>",
 "category": "<tag or empty>", "gnn_task": "<one sentence or empty>", "reason": "<one short sentence>"}}

Title: {title}
Keywords: {kw}
Abstract: {abstract}"""

lock = threading.Lock()
day = lambda: time.strftime("%Y-%m-%d", time.gmtime())
def used():
    try: return json.loads(QF.read_text()).get(day(), 0)
    except Exception: return 0
def count():
    with lock:
        QF.parent.mkdir(parents=True, exist_ok=True); QF.write_text(json.dumps({day(): used() + 1}))
norm = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())

# Language rule (Martin, 2026-12-11): the review covers English papers only, so papers in any other language are excluded
# without a model call. Scopus gives an English title and abstract for them, which is why the model includes them.
# Order: (1) English journals of Chinese publishers stay in, even if they print a Chinese title too;
# (2) another script in the title (Chinese, Korean, Japanese, Cyrillic, Arabic, ...); (3) Chinese-language journal name;
# (4) DOI pattern of such a journal; (5) Scopus title form "English title; [original title]";
# (6) title or abstract itself in another language (share of English function words).
EN_JOURNAL = re.compile(r"CSEE Journal of Power|Modern Power Systems and Clean Energy|Protection and Control of Modern Power"
    r"|Global Energy Interconnection$|Frontiers of Information Technology|Shanghai Jiaotong University \(Science\)|^Informatica \(Slovenia\)", re.I)
EN_DOI = re.compile(r"^10\.(17775|35833|23919/PCMP|1186/s41601|14171|1631/FITEE|1007)/?", re.I)
CJK = re.compile(r"[\u4e00-\u9fff]")
# one stray letter (OCR, typo) does not count, so a run of three is needed
OTHER_SCRIPT = re.compile(r"[\u0400-\u04ff]{3}|[\u0590-\u06ff]{3}|[\u0900-\u0dff]{3}|[\u0e00-\u0e7f]{3}|[\u3040-\u30ff]{2}|[\uac00-\ud7af]{2}")
EN_WORDS = set("the of and to in is for with that this are on by as from we it be using which an based has can".split())
ZH_JOURNAL = re.compile(r"^(Dianwang|Dianli|Zhongguo|Gaodianya|Gaoya|Diangong|Dianji|Taiyangneng|Dongli|Reneng|Zhendong|Kongzhi"
    r"|Jixie|Jisuanji|Meitan|Shanghai Jiaotong Daxue|Zhejiang Daxue|Hunan Daxue|Harbin Gongye)\b|^Electric Power Engineering Technology$"
    r"|^Southern Power System Technology$|^Modern Electric Power$|^Journal of Electric Power Science and Technology$"
    r"|^Journal of Electrical Engineering \(China\)$|^Computer Science \(China\)$|^Electrical Measurement and Instrumentation$", re.I)
ZH_DOI = re.compile(r"^10\.(7500/AEPS|13335/j\.1000-3673|13334/j\.0258-8013|13336/j\.1003-6520|19595/j\.cnki|19783/j\.cnki\.pspc"
    r"|16081/j\.epae|12204/j\.issn\.1000-7229|12158/j\.2096-3203|11930/j\.issn|19705/j\.cnki|19585/j\.zjdl|19753/j\.issn"
    r"|19781/j\.issn|19912/j\.0254-0096|13648/j\.cnki|11887/j\.issn)", re.I)
def not_english(title, doi="", journal="", abstract=""):
    title, doi, journal = title or "", doi or "", (journal or "").strip()
    if EN_JOURNAL.search(journal) or EN_DOI.match(doi): return ""
    if CJK.search(title): return "Chinese title"
    if OTHER_SCRIPT.search(title): return "title in another script"
    if ZH_JOURNAL.search(journal): return "Chinese-language journal"
    if ZH_DOI.match(doi): return "DOI of a Chinese-language journal"
    if re.search(r";\s*\[.{10,}\]\s*$", title): return "original title in another language"
    w = re.findall(r"[a-zA-Z\u00c0-\u024f]+", (abstract or "").lower())
    if len(w) > 60 and sum(x in EN_WORDS for x in w) / len(w) < 0.05: return "abstract not in English"
    return ""

def load(path):
    if path.endswith(".json"): return json.load(open(path, encoding="utf-8"))
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))

def survey_index():
    dois, titles = set(), set()
    if WEB_CSV.exists():
        for r in csv.DictReader(open(WEB_CSV, encoding="utf-8")):
            if r.get("DOI"): dois.add(r["DOI"].lower())
            titles.add(norm(r.get("Title")))
    return dois, titles

def ask(row, model, key):
    p = PROMPT.format(cats=", ".join(CATS), title=row.get("Title", ""), kw=row.get("Author Keywords", ""),
                      abstract=row.get("Abstract", ""))
    body = json.dumps({"model": model, "temperature": 0, "messages": [{"role": "user", "content": p}]}).encode()
    err = ""
    for i in range(5):
        try:
            req = urllib.request.Request(URL, data=body, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=240) as r:
                txt = json.load(r)["choices"][0]["message"]["content"]
            count()
            d = json.loads(txt[txt.find("{"): txt.rfind("}") + 1], strict=False)
            ab = norm(row.get("Abstract", "")) + norm(row.get("Title", ""))
            # enforce the quote rule ourselves: both quotes must really occur in title/abstract
            ok = all(norm(d.get(q)) and norm(d.get(q))[:60] in ab for q in ("quote_graph_ml", "quote_power"))
            if d.get("decision") == "include" and not ok:
                d["decision"], d["reason"] = "exclude", "quote check failed: " + str(d.get("reason", ""))
            return d
        except Exception as e:  # noqa: BLE001
            err = str(e); time.sleep(65 if "429" in err else 10)
    return {"decision": "error", "reason": err}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out", nargs="?")
    ap.add_argument("--workers", type=int, default=3); ap.add_argument("--budget", type=int, default=1800)
    ap.add_argument("--model", default=None); ap.add_argument("--min-cited", type=int, default=0)
    ap.add_argument("--provider", choices=list(PROVIDERS), default="kit")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    if a.summary:  # inp = OUT.jsonl, out = SUMMARY.csv, includes first, sorted by citations
        latest = {}
        for l in open(a.inp, encoding="utf-8"):
            if l.strip(): r = json.loads(l); latest[r["eid"]] = r
        rows = list(latest.values())
        for r in rows:  # language rule also for records screened before it existed; the jsonl itself stays unchanged
            if r["decision"] != "exclude" and not_english(r.get("title"), r.get("doi"), r.get("journal")):
                r.update(decision="exclude", confidence="high", uncertain_about="", reason="not in English")
        rows.sort(key=lambda r: (r["decision"] != "include", -int(r.get("cited_by") or 0)))
        cols = ["decision", "confidence", "uncertain_about", "cited_by", "year", "type", "category", "title", "gnn_task", "reason", "doi", "eid", "lines"]
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
        from collections import Counter
        print(Counter(r["decision"] for r in rows), Counter(r.get("category") for r in rows if r["decision"] == "include"))
        low = [r for r in rows if r.get("confidence") == "low" or str(r.get("reason", "")).startswith("quote check failed")]
        if low:
            print(f"model is uncertain ({len(low)}), Martin decides:")
            for r in low: print(f"  [{r['decision']}] {r['title'][:70]}  -> {r.get('uncertain_about') or r.get('reason')}")
        man = [r for r in rows if r["decision"] in ("no_abstract", "error")]
        if man:
            print(f"please open manually in Chrome ({len(man)}):")
            for r in man: print(" ", r.get("url") or ("https://doi.org/" + r["doi"] if r.get("doi") else ""), r["title"][:80], f"[{r['decision']}]")
        return
    global URL
    URL, keyvar, defmodel = PROVIDERS[a.provider]
    a.model = a.model or defmodel
    key = os.environ[keyvar]
    if a.provider != "kit": a.budget = 10**9  # the KIT daily counter does not apply
    dois, titles = survey_index()
    done = set()
    if os.path.exists(a.out):
        # records from an older prompt version (no "confidence") are screened again; --summary keeps the newest per paper
        done = {r["eid"] for r in (json.loads(l) for l in open(a.out, encoding="utf-8") if l.strip())
                if "confidence" in r or r.get("decision") == "no_abstract"}
    todo = []
    for r in load(a.inp):
        eid = r.get("EID") or r.get("DOI") or r.get("Title")
        if eid in done or str(r.get("insurvey")) == "True": continue
        if (r.get("DOI") or "").lower() in dois or norm(r.get("Title")) in titles: continue
        if int(r.get("Cited by") or 0) < a.min_cited: continue
        todo.append(r)
    print(f"{len(todo)} to screen, {len(done)} done, KIT used today {used()}/{a.budget}", flush=True)
    f = open(a.out, "a", encoding="utf-8")
    def work(r):
        zh = not_english(r.get("Title"), r.get("DOI"), r.get("Source title"), r.get("Abstract"))
        if not zh and used() >= a.budget: return
        if zh:  # no model call
            d = {"decision": "exclude", "confidence": "high", "uncertain_about": "", "reason": "not in English", "language_rule": zh,
                 "journal": r.get("Source title", "")}
        elif len((r.get("Abstract") or "").strip()) < 80 or "[No abstract available]" in (r.get("Abstract") or ""):
            d = {"decision": "no_abstract", "reason": "no abstract in the export: open manually in Chrome",
                 "url": ("https://doi.org/" + r["DOI"]) if r.get("DOI") else r.get("Link", "")}
        else:
            d = ask(r, a.model, key)
        rec = {"eid": r.get("EID") or r.get("DOI") or r.get("Title"), "doi": r.get("DOI", ""), "title": r.get("Title", ""),
               "year": r.get("Year", ""), "type": r.get("Document Type", ""), "cited_by": r.get("Cited by", ""),
               "lines": r.get("lines", ""), "model": a.model, "provider": a.provider, "date": day(), **d}
        with lock:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
            print(rec["decision"], rec.get("category", ""), rec["title"][:80], flush=True)
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(work, todo))

if __name__ == "__main__":
    main()
