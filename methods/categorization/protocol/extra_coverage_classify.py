#!/usr/bin/env python3
"""Full-paper classification (protocol q1..q29) of the extra-coverage papers, following the Docling converter.
Every --poll seconds: papers in DRACOS collection 6M49H57C (#extra-coverage) that have <KEY>.md but no protocol run
are passed to run_protocol.py (runs saved locally in protocol_runs/, NOT appended to Zotero).
Stop: touch STATE/STOP_CLASSIFY. Log: STATE/classify.log.
Start: cd ~/.claude/skills/gnn-review/protocol && nohup zsh -ic 'python3 -I extra_coverage_classify.py' >/dev/null 2>&1 &"""
import argparse, json, subprocess, sys, time, urllib.request
from pathlib import Path

MD = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-markdown"
RUNS = MD / "protocol_runs"
STATE = Path.home() / "git-overleaf/graph-ml-power-systems/revision/backend_scripts/extra_coverage_state"
B = "http://localhost:23119/api/groups/5580131"
ap = argparse.ArgumentParser(); ap.add_argument("--provider", default="blablador"); ap.add_argument("--model", default="alias-glm-5.3-flash")
ap.add_argument("--workers", type=int, default=3); ap.add_argument("--poll", type=int, default=300); a = ap.parse_args()
log = open(STATE / "classify.log", "a", buffering=1)
def say(m): log.write(time.strftime("%Y-%m-%d %H:%M:%S ") + m + "\n")

def todo():
    z, s = [], 0
    while True:
        b = json.load(urllib.request.urlopen(f"{B}/collections/6M49H57C/items/top?limit=100&start={s}"))
        if not b: break
        z += b; s += 100
    ks = [x["key"] for x in z if "#extra-coverage" in [t["tag"] for t in x["data"]["tags"]]]
    return [k for k in ks if (MD / f"{k}.md").exists() and not (RUNS / f"{k}.json").exists() and not (RUNS / f"{k}.failed.txt").exists()]

say(f"start provider {a.provider} model {a.model}")
while not (STATE / "STOP_CLASSIFY").exists():
    try: ks = todo()
    except Exception as e: say(f"zotero error {e}"); ks = []
    if ks:
        say(f"{len(ks)} to classify")
        p = subprocess.run([sys.executable, "-I", str(Path(__file__).parent / "run_protocol.py"), "--provider", a.provider, "--model", a.model,
                            "--workers", str(a.workers), "--keys", *ks], capture_output=True, text=True)
        for l in (p.stdout + p.stderr).splitlines(): say("  " + l)
    done = sum(1 for _ in RUNS.glob("*.json"))
    time.sleep(a.poll)
say("stopped")
