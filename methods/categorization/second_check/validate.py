"""Check a result file against its input: same keys in the same order, and each line's "title" equals the input title.
Usage: python3 validate.py INPUT.jsonl RESULT.jsonl   -> prints OK or the mismatching lines, exit 1 on any problem."""
import json, sys
I = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
O = [json.loads(l) for l in open(sys.argv[2]) if l.strip()]
bad = []
if len(I) != len(O): bad.append(f"line count {len(O)} != {len(I)}")
for n, (i, o) in enumerate(zip(I, O), 1):
    if o.get("key") != i["key"]: bad.append(f"line {n}: key {o.get('key')} != {i['key']}")
    elif (o.get("title") or "").strip() != i["title"].strip(): bad.append(f"line {n} {i['key']}: title does not match the input title")
print("OK" if not bad else "\n".join(bad[:30]))
sys.exit(1 if bad else 0)
