# Second check of the extra-coverage classification (2026-12-15)

The local model (GLM-5.3 Flash, KIT alias.complex-local / Blablador) writes one protocol per paper
(`dracos-markdown/protocol_runs/<KEY>.json`). Claude then checks inclusion, category and subcategory in three steps.
Nothing is written to Zotero until Martin approves.

## Steps (redo them for papers that get a protocol later)
1. **Abstract check** (Sonnet agents, ~145 papers each, or smaller): input `batch_N.jsonl` (built from `all.jsonl`:
   key, title, abstract, model answers), rules in `rules.md` (excerpt of the gnn-review SKILL.md).
   Verdict ok / wrong / doubt -> `batch_N_result.jsonl`. Agents must copy key AND title, and `validate.py IN OUT` must print OK
   (one run had attached answers to the wrong papers and was redone, see `bad_runs/`).
2. **Introduction + conclusion check** for wrong/doubt: `full_N.jsonl` -> `full_N_result.jsonl`
   (model_right / corrected / still_unclear).
3. **Blind full-text check** of every real correction: agents see only key, title and full text (40k chars), not the
   model or the correction: `blindp_NN.jsonl` -> `blindp_NN_result.jsonl`. Answer key: `blind_answerkey.json`.
   Confirmed with medium/high confidence -> apply. Low confidence, neither, or differing subcategory -> ask Martin one by one.
- Merged table: `second_check_final.csv`. Martin's decisions: `martin_decisions.jsonl` (append-only).
- `ask.py LIST N` shows a case, `ask.py --decide KEY yes|no [cat sub] --why "..."` records it.

## Status at the end of 2026-12-15 (night)
- 866 papers checked (all with a protocol at that time). 209 real corrections; blind check: 134 confirmed,
  10 model confirmed, 65 asked.
- Martin decided: 12 unclear, 15 "neither", 10 "subcategory differs", 2 of 40 low-confidence (39 decisions in total).
- **Next:** `ask_low.json` from index 2 (SUQBA5IF, suggestion exclude), 38 left. Of the 40: 24 blind agrees with the
  correction, 14 neither, 2 agree with the model.
- Then: papers that got a protocol after 2026-12-15 01:12 (`all.jsonl` was built then) go through steps 1 to 3.
- Then: apply everything to Zotero (tags, collections, trash for excluded) as manual runs (`protocol/manual_run.py`).

## Round 2 (2026-12-15 evening, folder round2/)
- 501 papers protocoled after round 1. Step 1: 265 ok, 91 wrong, 145 doubt. Step 2 (236): 84 model right, 151 corrected
  (144 real), 1 still unclear (Y3MVVPEE). Step 3 blind (144): 100 confirmed, 4 model confirmed.
- For Martin: `round2/ask_neither.json` (6), `ask_subcategory.json` (1), `ask_low.json` (33), `ask_still.json` (1);
  use `ask.py` from the round2 folder (copy it there) or adapt paths. Agents got Martin's decision patterns in the prompt.

## Decision patterns Martin set (for consistency)
- Generic data with power only as framing (IT traffic, IoT, malware, mobile phone data) -> exclude.
- GNN named but not described or evaluated, or only one compared baseline that loses -> exclude.
- Power-plant sensor data without the electrical grid -> exclude. Pure text NLP on power-company text -> exclude.
- Category = what the GNN itself outputs (price forecast -> #me-price, partitioning -> #ga-topo).
- Attack modeled -> Cybersecurity; detector reading power measurements -> #cy-fdia.
- Image/defect classification with an object graph -> #emerging-apps #ea-other. Transmission expansion -> #oc-other.
- Surveys with a GNN section: keep, topic tag + #survey. Joint wind/PV/load forecasting: all named subcategories;
  unspecified generation is not tagged #fc-other (load only).
