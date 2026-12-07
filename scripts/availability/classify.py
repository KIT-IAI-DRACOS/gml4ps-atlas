#!/usr/bin/env python3
"""Step 2 of the availability protocol: the local model (KIT alias.medium-local) reads the extracted evidence of one paper
and returns the levels. Resumes from OUT. Usage: classify.py EXTRACT.json OUT.jsonl [--model M] [--workers 4] [--limit N]"""
import argparse, csv, json, os, re, sys, threading, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("extract"); ap.add_argument("out"); ap.add_argument("--model", default="alias.medium-local")
ap.add_argument("--workers", type=int, default=4); ap.add_argument("--limit", type=int, default=0); a = ap.parse_args()
ROOT = Path(__file__).resolve().parents[2]
titles = {r["Key"]: (r["Title"], r["Publication Year"]) for r in csv.DictReader(open(ROOT / "DRACOS.csv", encoding="utf-8-sig"))}
E = json.load(open(a.extract)); out = Path(a.out); done = set()
if out.exists():
    for l in out.read_text().splitlines():
        try: done.add(json.loads(l)["Key"])
        except Exception: pass
todo = [k for k in E if E[k].get("md") and k not in done]
if a.limit: todo = todo[:a.limit]
lock = threading.Lock()
PROMPT = """You check whether a research paper makes its own CODE, DATA and TRAINED MODEL WEIGHTS available. Use only the evidence below. Do not guess.

Rules
- Code: C3 = the authors give a link to their own code repository or archive (GitHub, GitLab, Zenodo, Hugging Face, Code Ocean, supplement archive). Links to other people's tools, libraries or the test systems do not count. C1 = code only on request, in a supplement, or "will be released". C0 = nothing stated.
- Data: D4 = the authors release their own dataset (link given). D3 = the paper uses only public third-party data and names the source (for example IEEE test cases, MATPOWER, ERCOT, NREL, PecanStreet, a named benchmark, a public repository). D1 = data on request, restricted, proprietary or from a utility. D0 = no statement about the data.
- Data details (read carefully):
  * D4 also when the paper says its dataset, benchmark or code and data are released or available at a repository (even if the repository is the same as the code link), and the link is given. Future tense ("will be released") is D1, not D4.
  * D3 needs a NAMED public source. Simulations on named IEEE or MATPOWER test cases count as D3. An unnamed "public dataset", "real-world dataset" or "synthetic data" without a source is D0.
  * D1 when the paper says the data is on request, restricted, proprietary, confidential, from a utility or plant, or that sharing is not allowed. A general "on request" sentence about the data wins over a named public source only if the main data is not public.
  * D0 when the paper says nothing about where the data comes from.
- Code: a link that says "[Under review]" or "to be released" is C1, not C0.
- Weights: W1 = trained weights or checkpoints are linked. Otherwise W0.
- formats: file or object formats that are named or visible in the evidence (csv, hdf5, mat, npz, pickle, json, matpower, pandapower, pytorch, pyg, notebook, docker, ...). Empty if none is named.
- data_sources: names of the datasets or test systems used (at most 6).
- quote: the sentence that supports your decision, at most 25 words, copied from the evidence. Empty if you decided only from the absence of evidence.

Answer with JSON only: {"code":"C3|C1|C0","code_url":"","data":"D4|D3|D1|D0","data_url":"","data_sources":[],"weights":"W1|W0","weights_url":"","formats":[],"quote":""}

Title: %s (%s)
Links in the text (with context):
%s
Availability statements:
%s
Sentences about the data:
%s
"""
def prompt(k):
    e = E[k]; t, y = titles.get(k, ("", ""))
    links = "\n".join(f"- {u['url']}\n  context: {u['ctx'][:380]}" for u in e["urls"][:8]) or "(none)"
    st = "\n".join(f"- {s[:600]}" for s in e["statements"][:4]) or "(none)"
    ds = "\n".join(f"- {s[:300]}" for s in e.get("data_sentences", [])[:6]) or "(none)"
    return PROMPT % (t, y, links, st, ds)
def call(p):
    body = {"model": a.model, "temperature": 0, "messages": [{"role": "user", "content": p}]}; tries = 0
    while True:
        r = urllib.request.Request("https://ki-toolbox.scc.kit.edu/api/chat/completions", json.dumps(body).encode(), {"Authorization": "Bearer " + os.environ["KIT_API_KEY"], "Content-Type": "application/json"})
        try: return json.load(urllib.request.urlopen(r, timeout=600))["choices"][0]["message"]["content"] or ""
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf-8", "ignore")
            if e.code == 429 and "Daily request quota" in txt: raise SystemExit("KIT daily quota used up")
            if e.code == 429:
                time.sleep(int(e.headers.get("retry-after", "120")) + 5); continue
            tries += 1
            if tries > 5: raise
            time.sleep(10 * 2 ** tries)
        except Exception:
            tries += 1
            if tries > 5: raise
            time.sleep(10 * 2 ** tries)
def parse(txt):
    txt = re.sub(r"^```(?:json)?|```$", "", txt.strip(), flags=re.M).strip(); i, j = txt.find("{"), txt.rfind("}"); return json.loads(txt[i:j + 1])
def work(k):
    try:
        res = parse(call(prompt(k))); res["Key"] = k
    except SystemExit: raise
    except Exception as ex: res = {"Key": k, "error": str(ex)[:200]}
    with lock:
        with out.open("a") as f: f.write(json.dumps(res, ensure_ascii=False) + "\n")
print(len(todo), "to do", flush=True)
with ThreadPoolExecutor(a.workers) as ex: list(ex.map(work, todo))
print("done", flush=True)
