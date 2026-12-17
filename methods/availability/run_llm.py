#!/usr/bin/env python3
"""Availability check with the local KIT model, one request per paper (replaces the opencode agent).

For each key in the queue file that has no r_<KEY>.json yet, send the fixed instructions (identical every
time, so the gateway serves them from the prompt cache) plus the paper's full text, and write the returned
JSON to incoming/<KEY>.json (temp file + rename). watch.sh then checks the quotes and rebuilds the page.
When the hourly token quota is exceeded, wait until the reset time the gateway reports.

Usage: run_llm.py [queue_file] [--model alias.complex-local] [--limit N] [--out incoming]
Needs KIT_API_KEY in the environment.
"""
import json, os, re, sys, time, urllib.request, urllib.error, argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
MD = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-markdown"
API = "https://ki-toolbox.scc.kit.edu/api/chat/completions"
CHUNK = 120_000  # characters per request; longer full texts are split and the results merged

INSTRUCTIONS = """You check one scientific paper (full text in Markdown, OCR of the PDF) for the public availability of code, data and trained model weights.

1. Quote VERBATIM (exact characters from the text, no paraphrase, no fixing of OCR errors) every sentence that says whether, where or how code, data or trained weights/checkpoints/models used or produced in this paper can be obtained. Include statements about third-party data and tools the paper uses (e.g. "we use the publicly available X dataset"), "available on request", "cannot be shared", "will be released", data availability sections, supplementary material, and every link (URL) to code, data or models. Search the whole text, including references and appendices.
2. Do not include sentences that only mention data in general ("more data is available at the node", "data are collected from sensors") without saying where it can be obtained.
3. For each quote give: about = code | data | weights | supplement; status = public link | on request | restricted | will be released | included in article/supplement | none stated; url (OCR spaces removed, or empty); in_references = true if the quote is a reference-list entry.
4. List every resource the paper uses or releases in "resources" with name (short name, e.g. "EIA Electric Power Monthly"), type and link ("" if the paper gives none). Types:
   - code = the paper's own code release (its repository or archive) only.
   - data = any power-system dataset the paper trains or evaluates on that can be downloaded, own or third-party (load, generation, prices, solar irradiance, wind power/speed, EV charging, PMU, OPF samples, simulated scenarios on a grid).
   - weights = trained models or checkpoints.
   - tool = software the paper uses: ML frameworks, solvers, simulators, power-system software, libraries, third-party code bases the model is built on.
   - context = data that is not power-system data: weather/meteorological, traffic, maps/road networks, satellite imagery, IT/network-security datasets, general ML benchmarks (PROTEINS, Cora, QM9 etc.).
   - testgrid = a standard test network that only gives topology/parameters (IEEE 14/30/118-bus, PEGASE, RTS, New England 39-bus, MATPOWER/pglib cases, IEEE test feeders). Only if the paper points to actual data generated on such a grid is it "data".
   A link to the article itself (its DOI or publisher page) is never a resource. A supplement is a resource only if it holds actual code or data files.
5. public_code = the paper's own code is publicly downloadable. public_data = at least one dataset the paper trains or evaluates on is publicly downloadable (third-party counts; a test grid alone does not). public_weights = trained weights are publicly downloadable. Public means anyone can download it (a login is fine, a request form or fee is not).

Output ONLY this JSON object, nothing else:
{"key":"<KEY>","quotes":[{"text":"","about":"","status":"","url":"","in_references":false}],"public_code":false,"public_data":false,"public_weights":false,"public_links":{"code":[],"data":[],"weights":[]},"resources":[{"name":"","type":"","link":""}]}
If there is no such sentence, return "quotes":[] , "resources":[] and all three public_* false."""


def call(model, text, key, part=None):
    user = f"KEY: {key}" + (f" (part {part[0]} of {part[1]} of the full text)" if part else "") + "\n\nFULL TEXT:\n" + text
    body = json.dumps({"model": model, "temperature": 0, "messages": [
        {"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": user}]}).encode()
    while True:
        req = urllib.request.Request(API, data=body, headers={"Authorization": "Bearer " + os.environ["KIT_API_KEY"],
                                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=240) as r:  # stuck KIT requests hang; good ones answer well below this
                d = json.load(r)
            return d["choices"][0]["message"]["content"], d.get("usage", {})
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")
            m = re.search(r"in (\d+)s", msg)
            if "quota" in msg.lower() and m:
                wait = int(m.group(1)) + 30
                print(f"  quota exceeded, waiting {wait}s until reset", flush=True); time.sleep(wait); continue
            if e.code in (429, 500, 502, 503, 504):
                print(f"  HTTP {e.code}, retry in 60s", flush=True); time.sleep(60); continue
            raise RuntimeError(f"HTTP {e.code}: {msg[:300]}")
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"  network error {e}, retry in 15s", flush=True); time.sleep(15)


def parse(raw):
    raw = re.sub(r"(?s)<think>.*?</think>", "", raw).strip()
    m = re.search(r"\{.*\}", raw, re.S)
    return json.loads(m.group(0))


def merge(parts, key):
    out = {"key": key, "quotes": [], "public_code": False, "public_data": False, "public_weights": False,
           "public_links": {"code": [], "data": [], "weights": []}, "resources": []}
    seenq, seenr = set(), set()
    for p in parts:
        for q in p.get("quotes", []):
            if q.get("text") and q["text"] not in seenq: seenq.add(q["text"]); out["quotes"].append(q)
        for x in p.get("resources", []):
            k = (x.get("name", "").lower(), x.get("link", ""))
            if k not in seenr: seenr.add(k); out["resources"].append(x)
        for f in ("public_code", "public_data", "public_weights"): out[f] |= bool(p.get(f))
        for a, v in (p.get("public_links") or {}).items():
            out["public_links"].setdefault(a, [])
            out["public_links"][a] += [u for u in v if u not in out["public_links"][a]]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("queue", nargs="?", default=str(HERE / "queue_rest.txt"))
    ap.add_argument("--model", default="alias.complex-local")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=str(HERE / "incoming"))
    ap.add_argument("--reverse", action="store_true", help="work from the end of the queue (for a second parallel run)")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(exist_ok=True)
    keys = [k.strip() for k in open(a.queue) if k.strip()]
    force = bool(os.environ.get("AVAIL_TEST"))   # test runs redo papers that already have a result (output goes to --out only)
    todo = [k for k in keys if (force or not (HERE / f"r_{k}.json").exists()) and not (out / f"{k}.json").exists()]
    if a.reverse: todo = todo[::-1]
    if a.limit: todo = todo[:a.limit]
    print(f"{len(todo)} papers to do", flush=True)
    tot = 0
    for i, k in enumerate(todo, 1):
        if (not force and (HERE / f"r_{k}.json").exists()) or (out / f"{k}.json").exists():
            continue   # finished elsewhere (other run, Claude or ekid results): skip, keep going
        if (out / f".{k}.json.tmp").exists():
            print(f"[{i}/{len(todo)}] {k} claimed by the other run, stopping here", flush=True); break
        (out / f".{k}.json.tmp").touch()
        t = (MD / f"{k}.md").read_text(errors="ignore")
        chunks = [t[j:j + CHUNK] for j in range(0, len(t), CHUNK - 2000)] or [""]
        parts = []
        try:
            for c, ch in enumerate(chunks, 1):
                raw, usage = call(a.model, ch, k, (c, len(chunks)) if len(chunks) > 1 else None)
                tot += usage.get("total_tokens", 0)
                parts.append(parse(raw))
        except Exception as e:
            print(f"[{i}/{len(todo)}] {k} FAILED: {e}", flush=True); continue
        res = merge(parts, k); res["model"] = a.model; res["method"] = "run_llm.py, one request per paper"
        tmp = out / f".{k}.json.tmp"
        tmp.write_text(json.dumps(res, ensure_ascii=False)); tmp.rename(out / f"{k}.json")
        print(f"[{i}/{len(todo)}] {k} quotes={len(res['quotes'])} resources={len(res['resources'])} tokens so far={tot}", flush=True)


if __name__ == "__main__":
    main()
