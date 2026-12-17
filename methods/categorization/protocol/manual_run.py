#!/usr/bin/env python3
"""Record a manual decision (MS) as a new run in the paper's Zotero protocol note: copies the latest run,
sets q0.model to "MS (manual)", clears the filing flags in q29 (quality flags stay) and overwrites q25 (and optionally q6/q7).
q0.changes lists every changed field as {from, to} relative to the model run; q0.time is the time of day.
Answers other than q6/q7/q9/q25/q29 are copied from the model run (q0.based_on says which). A newer manual run replaces the previous manual run in the note.
Usage: manual_run.py KEY --primary '#grid-analysis' [--secondary '#cybersecurity' ...] --reason "why" [--subcat NAME]"""
import argparse, json, sys, time, subprocess
from pathlib import Path
RUNS = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-markdown/protocol_runs"
ap = argparse.ArgumentParser(); ap.add_argument("key"); ap.add_argument("--primary", required=True); ap.add_argument("--secondary", nargs="*", default=[])
ap.add_argument("--reason", required=True); ap.add_argument("--subcat"); ap.add_argument("--q9"); a = ap.parse_args()
sys.path.insert(0, str(Path(__file__).parent)); import protocol as P
d = json.load(open(RUNS / f"{a.key}.json")); r = d["runs"][-1] if "runs" in d else d
base = json.loads(json.dumps(r)); r = json.loads(json.dumps(r)); r["q0"] = {"model": "MS (manual), proposed by Claude Sonnet 5.5 (Claude Code)", "date": time.strftime("%Y-%m-%d"), "time": time.strftime("%H:%M"), "based_on": r["q0"].get("based_on") or f'{r["q0"]["model"]} {r["q0"]["date"]}'}
r["q25"] = {"primary": a.primary, "secondary": a.secondary, "reason": a.reason}
r["q6"] = [a.primary] + a.secondary
if a.subcat: r["q7"] = {"tag": a.subcat, "reason": a.reason}
if a.q9: r["q9"] = a.q9
FILING = {"wrong_category", "wrong_subcategory", "metadata_mismatch", "wrong_item_type"}
r["q29"] = [x for x in (base.get("q29") or []) if x.get("type") not in FILING]   # filing flags are settled by this run; quality flags (other, not_graph_ml, not_power_systems, duplicate) stay visible
r["q0"]["changes"] = {k: {"from": base.get(k), "to": r.get(k)} for k in r if k != "q0" and r.get(k) != base.get(k)}   # every field this manual run changed, with old and new value
e = P.validate(r)
if e: sys.exit("INVALID:\n" + "\n".join(e))
f = RUNS / f"{a.key}.manual.json"; f.write_text(json.dumps(r, indent=1, ensure_ascii=False))
print(subprocess.run([sys.executable, "-I", str(Path(__file__).parent / "protocol.py"), "append", a.key, str(f)], capture_output=True, text=True).stdout.strip())
