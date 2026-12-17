#!/usr/bin/env python3
"""Let the local KIT model write the protocol (q1..q29) for papers, from the full-text Markdown.
Runs are saved as JSON in OUT/protocol_runs/<KEY>.json; they go to Zotero only with --append (or later via protocol.py append).
The model also gets the paper's CURRENT Zotero data (category tag, subcategory, title, year, item type) and must flag
inconsistencies in q29 (wrong category/subcategory, metadata that does not match the paper, duplicate, not about GNNs ...).
One request per paper (retry once with the validator's error list). Shared KIT counter OUT/quota_used.json (--budget).
Usage: run_protocol.py [--sample N | --keys K ...] [--workers 3] [--model alias.complex-local] [--budget 1800] [--append]"""
import argparse, csv, json, os, random, re, subprocess, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import protocol as P

OUT = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-markdown"
RUNS = Path(os.environ.get("PROTOCOL_RUNS_DIR") or OUT / "protocol_runs"); RUNS.mkdir(parents=True, exist_ok=True)  # env override for test runs
WEB_CSV = Path.home() / "git-github/graph-ml-power-sys/DRACOS.csv"
ap = argparse.ArgumentParser(); ap.add_argument("--sample", type=int, default=0); ap.add_argument("--keys", nargs="*", default=[])
ap.add_argument("--workers", type=int, default=3); ap.add_argument("--model", default="alias.complex-local"); ap.add_argument("--budget", type=int, default=1800)
ap.add_argument("--provider", choices=["kit", "blablador"], default="kit"); ap.add_argument("--append", action="store_true"); ap.add_argument("--seed", type=int, default=11); ap.add_argument("--group", default="5580131")
a = ap.parse_args()
PROV = {"kit": ("https://ki-toolbox.scc.kit.edu/api/chat/completions", "KIT_API_KEY", "KIT KI-Toolbox"),
        "blablador": ("https://api.blablador.fz-juelich.de/v1/chat/completions", "BLABLADOR_API_KEY", "Blablador")}[a.provider]
if a.provider != "kit": a.budget = 10**9  # the KIT daily counter does not apply

QF = OUT / "quota_used.json"; lock = threading.Lock(); day = lambda: time.strftime("%Y-%m-%d", time.gmtime())
def used():
    try: return json.loads(QF.read_text()).get(day(), 0)
    except Exception: return 0
def count():
    with lock: QF.write_text(json.dumps({day(): used() + 1}))

SUBS = """Forecasting: Load; Wind; Solar/PV; Others
Grid Analysis: Power flow; State estimation & monitoring; Topology & parameter identification; Other
Optimization & Control: Energy management & scheduling; OPF; Unit commitment; Other
Stability & Reliability: Cascading failures & resilience; Fault detection & localization; Security & contingency assessment; Stability assessment; Other
Cybersecurity: False data injection; Intrusion detection; Other
Data Management: Digital twins; Generation; Knowledge graphs; Missing data & imputation; Other
Foundational & Surveys: Datasets & benchmarks; Methodology; Surveys
Emerging Apps: Communication networks; Other
Markets & Emissions: Prices; Market operation; Emissions"""
TAG2NAME = {"#forecasting": "Forecasting", "#grid-analysis": "Grid Analysis", "#optimization-control": "Optimization & Control", "#faults-reliability": "Stability & Reliability",
            "#cybersecurity": "Cybersecurity", "#data-management": "Data Management", "#survey": "Foundational & Surveys", "#methodology": "Foundational & Surveys",
            "#datasets": "Foundational & Surveys", "#emerging-apps": "Emerging Apps", "#markets-emissions": "Markets & Emissions"}

INSTR = f"""You are a careful research assistant reading ONE scientific paper (full text below, converted from the PDF) for a literature review on GRAPH MACHINE LEARNING in power systems. Graph ML includes GNNs but also graph-based methods without a neural network (spectral clustering, graph signal processing, random-walk or simplicial methods, graph-based classical ML); all of these are in scope when a learning method on a graph is actually implemented or evaluated. NOT graph ML: building or querying a knowledge graph, graph mining without a trained model (association rules, path analysis, plain community detection), or a paper that only describes or mentions GNNs without a model, experiment or data. Such papers get the flag not_graph_ml.
Answer the questions from the paper text. One short sentence per text answer; write "not stated" when the paper does not say. Do not invent facts.
Return ONLY one JSON object (no prose, no code fence) with exactly these keys:

"q1": research question the paper states (string)
"q2": main contribution (string)
"q3": what the paper claims as first/new (string)
"q4": limitations and future work named by the authors (string)
"q5": one of {sorted(P.ENUM['q5'])}
"q6": list of CATEGORY tags for the application field(s), only from {sorted(P.CATS)}
"q7": {{"tag": the subcategory name (see list below, or "Other"), "reason": one sentence}}
"q8": "no" or the component (converter, transformer, circuit, other) if the paper is component-level
"q9": one of {sorted(P.ENUM['q9'])}   (forecasting = future load/wind/PV/price; prediction = state/quantity; not_applicable if not forecasting-related)
"q10": tasks and targets (string)
"q11": list from {sorted(P.LIST_ENUM['q11'])}   (prediction level)
"q12": one of {sorted(P.ENUM['q12'])}
"q13": data information: size, test systems, availability (string)
"q14": what nodes and edges are (string)
"q15": {{"level": one of {sorted(P.LIST_ENUM['q15.level'])}, "nodes": graph size as string}}
"q16": one of {sorted(P.ENUM['q16'])}
"q17": one of {sorted(P.ENUM['q17'])}   (generalizes across topologies/systems, and tested?)
"q18": {{"types": list from {sorted(P.LIST_ENUM['q18.types'])} (use "other" for non-neural graph methods and say which in detail), "detail": string}}
"q19": one of {sorted(P.ENUM['q19'])}   (role of the graph-ML component: the main method, one module of a larger system, only a baseline, or only mentioned)
"q19_detail": if several parts, which part the graph ML serves (string, may be empty)
"q28": task of the graph model in the method, one sentence, REQUIRED (e.g. "encodes grid topology and features as the state for the RL agent")
"q20": list of buzzwords/paradigms combined (RL, physics-informed, federated, foundation models, ...), may be empty
"q21": {{"explainability": string or null, "interpretability": string or null, "trustworthiness": string or null}}
"q26": why the authors say GNNs are good for this task, or "not stated"
"q27": disadvantages of GNNs named by the authors, or "not stated"
"q22": {{"data": [urls], "models": [urls], "code": [urls]}}
"q23": your own opinion, 2-3 sentences (strengths, weaknesses, what is interesting)
"q24": {{"review": grade, "field": grade, "reason": string}}   grades from {sorted(P.GRADES)}: relevance for a review on GNNs in power systems, and for the field
"q25": {{"primary": category tag where the GNN is actually employed, "secondary": [category tags, may be empty], "reason": string}}
"q29": list (may be empty) of problems you notice: {{"type": one of {sorted(P.FLAG_TYPES - {'not_gnn'})}, "detail": string}} Whenever you are UNSURE about an answer (category, subcategory, graph role, data, anything), add {{"type": "other", "detail": "uncertain: q<number>, <what is unclear>"}} instead of guessing silently.

Rules:
- Category tags are ONLY these: {", ".join(sorted(P.CATS))}. Explainability, RL, PINN etc. are NOT categories (describe them in q20/q21).
- q6 and q25 use the category where the GNN is actually employed (e.g. a paper that forecasts although "optimization" is in the title is #forecasting).
- Subcategories per category (use the name for q7.tag):
{SUBS}
- q29 is important: you also get the paper's CURRENT classification and metadata in Zotero. Compare it with the paper and flag every inconsistency: category or subcategory that does not fit
  (wrong_category / wrong_subcategory), title/year/item type that does not match the paper (metadata_mismatch / wrong_item_type), the text is a different paper or a duplicate (duplicate),
  Zotero has no 'primary' category: a paper filed in several categories is fine when the right ones are among them. Flag wrong_category only when a fitting category is missing or a listed one does not fit.
  Forecasting means predicting INPUTS only (load, wind, PV, price, carbon intensity, EV charging demand). Predicting grid states (voltage, flows) is #grid-analysis; outage/fault/stability prediction is #faults-reliability.
  Category = what the GNN predicts or decides; downstream solvers or modules without a graph (OPF, MILP, MPC, DRL scheduling, risk scoring) do not make their field a second category.
  the paper has no graph-based machine learning (not_graph_ml: a learning method on a graph such as spectral clustering DOES count; knowledge-graph construction, graph mining without a trained model, or merely mentioning GNNs does NOT) or is not about power systems (not_power_systems). Give a concrete detail for each flag. Use [] if everything is consistent.
- Output valid JSON only."""

def meta_from_md(path):
    t = path.read_text(errors="ignore"); h = re.match(r"---\n(.*?)\n---\n", t, re.S); m = {}
    if h:
        for line in h.group(1).split("\n"):
            if ":" in line: k, v = line.split(":", 1); m[k.strip()] = v.strip()
    return m, t[h.end():] if h else t

def zotero_item(key):
    r = urllib.request.Request(f"http://localhost:23119/api/groups/{a.group}/items/{key}", headers={"Zotero-API-Version": "3"})
    return json.load(urllib.request.urlopen(r, timeout=30))["data"]
def collections():
    r = urllib.request.Request(f"http://localhost:23119/api/groups/{a.group}/collections?limit=100", headers={"Zotero-API-Version": "3"})
    return {c["key"]: c["data"] for c in json.load(urllib.request.urlopen(r, timeout=30))}
COL = collections()

def current(key):
    d = zotero_item(key); tags = [t["tag"] for t in d.get("tags", [])]
    cat = next((TAG2NAME[t] for t in tags if t in TAG2NAME), "none")
    subs = [COL[c]["name"] for c in d.get("collections", []) if COL.get(c, {}).get("parentCollection")]
    venue = d.get("publicationTitle") or d.get("proceedingsTitle") or d.get("repository") or ""
    return d, cat, subs, venue

def call(prompt):
    body = {"model": a.model, "temperature": 0, "messages": [{"role": "user", "content": prompt}]}
    tries = 0
    while True:
        with lock:
            if used() >= a.budget: raise SystemExit("own budget reached")
        if a.provider == "kit": count()
        r = urllib.request.Request(PROV[0], json.dumps(body).encode(), {"Authorization": "Bearer " + os.environ[PROV[1]], "Content-Type": "application/json"})
        try: return json.load(urllib.request.urlopen(r, timeout=900))["choices"][0]["message"]["content"] or ""
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf-8", "ignore")
            if e.code == 429 and "Daily request quota" in txt: raise SystemExit("KIT daily quota used up")
            if e.code == 429 and "token quota" in txt:                       # hourly token quota (6M free tokens/h): wait for the reset the gateway names, then go on
                wait = int(e.headers.get("retry-after", "600")) + 10
                print(f"hourly token quota used up, waiting {wait}s", flush=True); end = time.time() + wait
                while time.time() < end: time.sleep(5)               # wall-clock wait in short steps
                continue
            tries += 1
            if tries > 6: raise
            time.sleep(10 * 3 ** min(tries, 4))
        except Exception:
            tries += 1
            if tries > 6: raise
            time.sleep(10 * 3 ** min(tries, 4))

def parse(txt):
    txt = re.sub(r"^```(?:json)?|```$", "", txt.strip(), flags=re.M).strip()
    i, j = txt.find("{"), txt.rfind("}")
    return json.loads(txt[i:j + 1])

def one(key):
    out = RUNS / f"{key}.json"
    if out.exists(): return key, "exists"
    m, body = meta_from_md(OUT / f"{key}.md")
    d, cat, subs, venue = current(key)
    authors = m.get("authors", ""); title = d.get("title", m.get("title", ""))
    paper = f"{title} · {authors} · {m.get('year', '')} · {venue} · DOI {d.get('DOI', '')} · Zotero DRACOS {key}"
    ctx = (f"CURRENT ZOTERO DATA for this paper: title: {title}; year: {m.get('year','')}; item type: {d.get('itemType','')}; venue: {venue};\n"
           f"category: {cat}; subcategory(ies): {', '.join(subs) or 'none'}.\n\nPAPER FULL TEXT:\n")
    prompt = INSTR + "\n\n" + ctx + body[:420000]
    errs = []
    for attempt in (1, 2):
        txt = call(prompt if attempt == 1 else prompt + "\n\nYour previous answer was invalid: " + "; ".join(errs) + "\nReturn the corrected full JSON object only.")
        try:
            run = parse(txt)
        except Exception as e:
            errs = [f"not valid JSON ({e})"]; continue
        run = {"paper": paper, "q0": {"model": f"{a.model} ({PROV[2]})", "date": time.strftime("%Y-%m-%d")}, **run}
        errs = P.validate(run)
        if not errs:
            out.write_text(json.dumps(run, indent=1, ensure_ascii=False))
            if a.append:
                subprocess.run([sys.executable, "-I", str(Path(__file__).parent / "protocol.py"), "append", key, str(out), "--group", a.group], check=False)
            return key, "ok" + (f", {len(run.get('q29', []))} flags" if run.get("q29") else "")
    (RUNS / f"{key}.failed.txt").write_text(txt + "\n\nERRORS: " + "; ".join(errs))
    return key, "FAILED: " + "; ".join(errs)[:150]

# ---- choose papers
keys = list(a.keys)
if a.sample:
    rows = [r for r in csv.DictReader(open(WEB_CSV, encoding="utf-8-sig")) if (OUT / f"{r['Key']}.md").exists() and not (RUNS / f"{r['Key']}.json").exists()]
    byc = {}
    for r in rows: byc.setdefault(r["Manual Tags"].split(";")[0].strip(), []).append(r["Key"])
    rnd = random.Random(a.seed); picked = []
    while len(picked) < a.sample and any(byc.values()):                      # round-robin over categories so every category is tested
        for c in sorted(byc):
            if byc[c] and len(picked) < a.sample: picked.append(byc[c].pop(rnd.randrange(len(byc[c]))))
    keys += [k for k in picked if k not in keys]
print(f"{len(keys)} papers, {a.workers} workers, model {a.model}, requests today {used()}", flush=True)
with ThreadPoolExecutor(a.workers) as ex:
    for i, (k, st) in enumerate(ex.map(one, keys), 1): print(f"[{i}/{len(keys)}] {k} {st}  (requests today {used()})", flush=True)
print("done", flush=True)
