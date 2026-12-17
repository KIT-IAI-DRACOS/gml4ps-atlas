#!/usr/bin/env python3
"""Validate a protocol JSON and render it as the Zotero note text.
Usage:
  protocol.py validate RUN.json            check one run (a single JSON object)
  protocol.py render RUN.json              print readable text of one run
  protocol.py append PAPERKEY RUN.json [--group ID]
        validate RUN.json and add it to the paper's protocol note as a new entry in {"runs": [...]}.
        Creates the note if none exists. Old runs are never modified or removed.
Needs Zotero running (local API) and zotero-cli.
"""
import json, os, re, subprocess, sys, html, time, urllib.request

ENUM = {
 "q5": {"journal", "conference", "preprint", "unreviewed"},
 "q9": {"forecasting", "prediction", "not_applicable"},
 "q12": {"real", "synthetic", "both", "not_stated"},
 "q16": {"static", "dynamic", "not_stated"},
 "q17": {"tested", "claimed_untested", "not_addressed", "no"},
 "q19": {"main", "module", "baseline", "mentioned"},
}
LIST_ENUM = {"q11": {"node", "edge", "graph"},
             "q15.level": {"transmission", "subtransmission", "distribution", "mixed", "not_stated"},
             "q18.types": {"graph_convolution", "message_passing", "attention", "transformer", "other"}}
CATS = {"#forecasting","#optimization-control","#faults-reliability","#grid-analysis","#cybersecurity","#data-management","#emerging-apps","#markets-emissions","#survey","#methodology"}
FLAG_TYPES = {"wrong_category", "wrong_subcategory", "metadata_mismatch", "duplicate", "not_graph_ml", "not_gnn", "not_power_systems", "wrong_item_type", "other"}   # not_gnn = legacy name of not_graph_ml (runs of 2026-11-28)
GRADES = {"marginal", "low", "medium", "high", "essential"}
STR = ["q1","q2","q3","q4","q10","q13","q14"]
LABELS = [("Record",[("q0","0. Which model wrote this note, and on which date?")]),
 ("A. The paper",[("q1","1. Which research question does the paper state?"),("q2","2. What is the main contribution?"),("q3","3. What does the paper claim as first/new?"),("q4","4. Limitations and future work named by the authors?"),("q5","5. Peer reviewed (journal/conference), preprint, or unreviewed?")]),
 ("B. Classification",[("q6","6. Application field(s) (tags)?"),("q7","7. Subfield (subcategory tag) and why it belongs there (one sentence)?"),("q8","8. Component-level paper? Which component (converter, transformer, circuit, other)?"),("q9","9. If forecasting: actual forecasting or prediction of a state/quantity?"),("q25","25. If two or more categories apply: which one is where the GNN is actually employed (primary), which are secondary, and why?")]),
 ("C. Task and data",[("q10","10. Which task(s) and target(s)?"),("q11","11. Prediction node-, edge- or graph-level (or mix)?"),("q12","12. Real-world data or only synthetic/simulated?"),("q13","13. Data information (size, test systems, availability)?")]),
 ("D. Graph",[("q14","14. What are nodes and edges?"),("q15","15. System level and graph size (number of nodes)?"),("q16","16. Static or dynamic (topology change)?"),("q17","17. Generalizes across topologies/systems, and tested?")]),
 ("E. Method",[("q18","18. Graph-ML type (GNN type, or other graph method)?"),("q19","19. Role of the graph-ML component (main / module / baseline / mentioned); if several parts, which part does graph ML serve?"),("q28","28. Task of the GNN in the method (one sentence)"),("q20","20. Buzzwords/learning paradigms combined?"),("q21","21. Explainability, interpretability, trustworthiness (separately)?"),("q26","26. Why do the authors say GNNs are good for this task/subtask (if stated)?"),("q27","27. Disadvantages or weaknesses of GNNs named by the authors (if stated)?")]),
 ("F. Open science",[("q22","22. Links to data, models, code?")]),
 ("G. Model opinion",[("q23","23. Opinion of the model (subjective, 2-3 sentences: strengths, weaknesses, what is interesting)"),("q24","24. Relevance grade for our review and for the field, with reason")]),
 ("H. Flags",[("q29","29. Inconsistencies or problems the model noticed (wrong category or subcategory, metadata not matching the paper, duplicate, has no graph-based ML, ...); none if nothing")])]

def validate(d):
    e = []
    for k in ["paper"] + [f"q{i}" for i in range(29)]:
        if k not in d: e.append(f"missing {k}")
    if e: return e
    for k in STR:
        if not isinstance(d[k], str) or not d[k].strip(): e.append(f"{k}: non-empty string")
    for k, v in ENUM.items():
        if d[k] not in v: e.append(f"{k}: {d[k]!r} not in {sorted(v)}")
    for k, v in [("q11", d["q11"]), ("q15.level", [d["q15"].get("level")] if isinstance(d["q15"], dict) else None), ("q18.types", d["q18"].get("types") if isinstance(d["q18"], dict) else None)]:
        none_ok = k in ("q11", "q18.types") and d.get("q19") == "mentioned" and v == []   # no graph model at all
        if not none_ok and (not isinstance(v, list) or not v or any(x not in LIST_ENUM[k] for x in v)): e.append(f"{k}: list from {sorted(LIST_ENUM[k])}")
    if not (isinstance(d["q0"], dict) and d["q0"].get("model") and d["q0"].get("date")): e.append("q0: {model, date}")
    if not (isinstance(d["q6"], list) and d["q6"] and all(x in CATS for x in d["q6"])): e.append(f"q6: non-empty list of category tags from {sorted(CATS)} (not #explainability etc.)")
    if not (isinstance(d["q7"], dict) and d["q7"].get("tag") and d["q7"].get("reason")): e.append("q7: {tag, reason}")
    if not (isinstance(d["q15"], dict) and "nodes" in d["q15"]): e.append("q15: {level, nodes}")
    if not isinstance(d["q20"], list): e.append("q20: list (may be empty)")
    if not (isinstance(d["q21"], dict) and set(d["q21"]) == {"explainability","interpretability","trustworthiness"}): e.append("q21: keys explainability/interpretability/trustworthiness (value string or null)")
    if not (isinstance(d["q22"], dict) and set(d["q22"]) == {"data","models","code"}): e.append("q22: keys data/models/code (lists)")
    if not (isinstance(d["q23"], str) and d["q23"].strip()): e.append("q23: non-empty string (opinion)")
    q25 = d["q25"]
    if not (isinstance(q25, dict) and q25.get("primary") and isinstance(q25.get("secondary"), list) and q25.get("reason")):
        e.append("q25: {primary: tag, secondary: [tags] (may be empty), reason: string}")
    if isinstance(q25, dict) and not all(x in CATS for x in [q25.get("primary")] + list(q25.get("secondary") or [])): e.append("q25: primary/secondary must be category tags")
    for k in ("q26", "q27", "q28"):
        if not (isinstance(d[k], str) and d[k].strip()): e.append(f"{k}: non-empty string ('not stated' if absent)")
    q24 = d["q24"]
    if not (isinstance(q24, dict) and q24.get("review") in GRADES and q24.get("field") in GRADES and q24.get("reason")):
        e.append(f"q24: {{review, field: one of {sorted(GRADES)}, reason: string}}")
    if "q29" in d:
        q29 = d["q29"]
        if not (isinstance(q29, list) and all(isinstance(x, dict) and x.get("type") in FLAG_TYPES and isinstance(x.get("detail"), str) and x["detail"].strip() for x in q29)):
            e.append(f"q29: list (may be empty) of {{type: one of {sorted(FLAG_TYPES)}, detail: string}}")
    return e

def s(v): return "; ".join(map(str, v)) if isinstance(v, list) else str(v)
def ans(d, k):
    v = d[k]
    if k == "q0": return f"{v['model']}, {v['date']}"
    if k == "q6": return s(v)
    if k == "q7": return f"{v['tag']}: {v['reason']}"
    if k == "q8": return "No." if v in (None, False, "no", "") else str(v)
    if k == "q11": return s(v)
    if k == "q15": return f"{v['level']}; {v['nodes']}"
    if k == "q18": return f"{s(v['types'])}; {v.get('detail','')}".rstrip("; ")
    if k == "q19": return d["q19"] + (f"; {d['q19_detail']}" if d.get("q19_detail") else "")
    if k == "q20": return s(v) if v else "none"
    if k == "q21": return "; ".join(f"{a}: {b or 'not addressed'}" for a, b in v.items())
    if k == "q25": return f"primary: {v['primary']}; secondary: {s(v['secondary']) or 'none'}; {v['reason']}"
    if k == "q24": return f"review: {v['review']}; field: {v['field']}; {v['reason']}"
    if k == "q29": return "; ".join(f"{x['type']}: {x['detail']}" for x in v) if v else "none"
    if k == "q22": return "; ".join(f"{a}: {s(b) if b else 'none'}" for a, b in v.items())
    return s(v)

def render(d):
    out = [f"**Paper:** {d['paper']}", ""]
    for g, qs in LABELS:
        if not any(k in d for k, _ in qs): continue          # older runs have no q29
        out.append(f"**{g}**")
        out += [f"**{lab}** — {ans(d, k)}" for k, lab in qs if k in d]
    return "\n".join(out) + "\n"

def note_json(note_html):
    t = re.sub(r"<br\s*/?>|</p>", "\n", note_html)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a: return None
    try: return json.loads(t[a:b + 1])
    except ValueError: return None

def api(group, path):
    r = urllib.request.Request(f"http://localhost:23119/api/groups/{group}/{path}", headers={"Zotero-API-Version": "3"})
    return json.load(urllib.request.urlopen(r))

def append(key, runfile, group):
    run = json.load(open(runfile)); e = validate(run)
    if e: sys.exit("INVALID:\n" + "\n".join(e))
    env = dict(os.environ, ZOTERO_LIBRARY_ID=str(group), ZOTERO_LIBRARY_TYPE="group")
    note_key, doc = None, {"runs": []}
    for c in api(group, f"items/{key}/children?itemType=note"):
        d = note_json(c["data"]["note"])
        if d is None: continue
        if "runs" in d: note_key, doc = c["data"]["key"], d; break
        if "q0" in d: note_key, doc = c["data"]["key"], {"runs": [d]}; break   # legacy single run
    if doc["runs"] and str(doc["runs"][-1].get("q0", {}).get("model", "")).startswith("MS (manual)") and str(run.get("q0", {}).get("model", "")).startswith("MS (manual)"):
        doc["runs"].pop()   # a newer manual decision replaces the previous manual run; model runs are never replaced
    doc["runs"].append(run)
    text = json.dumps(doc, indent=1, ensure_ascii=False)
    if note_key: cmd = ["zotero-cli", "notes", "update", "--item-key", note_key, "--text", "-"]
    else: cmd = ["zotero-cli", "notes", "create", "--item-key", key, "--text", "-"]
    subprocess.run(cmd, input=text, text=True, env=env, check=True)
    time.sleep(7)   # reads lag after writes
    for c in api(group, f"items/{key}/children?itemType=note"):
        d = note_json(c["data"]["note"])
        if d and len(d.get("runs", [])) == len(doc["runs"]):
            print(f"ok: {len(doc['runs'])} run(s) in note {c['data']['key']}"); return
    sys.exit("WARNING: could not verify the stored note; check Zotero")

if __name__ == "__main__":
    if sys.argv[1] == "append":
        g = sys.argv[sys.argv.index("--group") + 1] if "--group" in sys.argv else "5580131"
        append(sys.argv[2], sys.argv[3], g); sys.exit()
    cmd, f = sys.argv[1:3]
    d = json.load(open(f)); e = validate(d)
    if e: sys.exit("INVALID:\n" + "\n".join(e))
    if cmd == "render": print(render(d), end="")
    else: print("valid")
