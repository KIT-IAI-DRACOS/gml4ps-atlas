# Methods: AI-assisted steps of the GML4PS review

This folder documents the three steps of the review in which language models assist, with their prompts, rules,
model names, dates and the share checked by hand. Paper scope: publications up to 2026 (papers dated 2027 are on
the Atlas page but not counted in the paper).

Model aliases: `alias.complex-local` is the large local tier of the KIT KI-Toolbox (GLM-5.3 Flash at the time of the
runs, open weights, temperature 0). `alias-glm-5.3-flash` is the same model on Blablador (Forschungszentrum Jülich).
Claude models ran as Claude Code agents.

## (a) Category proposals (`categorization/`)

| | |
|---|---|
| Prompt and rules | `SKILL_gnn-review.md` (categories, subcategories, decision rules), questionnaire q0–q25 in `protocol/protocol.py` |
| Run scripts | `protocol/run_protocol.py` (one request per full text), `protocol/manual_run.py`, `protocol/extra_coverage_classify.py` |
| Models | `alias.complex-local` (KIT): 2,511 protocols. `alias-glm-5.3-flash` (Blablador): 33. Claude Sonnet 5.5 proposal, entered by hand (MS): 475 |
| Dates | 2026-11-28 to 2026-12-16 (field q0 of every protocol) |
| Hand check | Core search: every category assigned by hand, the model only proposes, and every disagreement is reviewed. Extended search: second check of all 1,367 protocols (abstract, then introduction and conclusion, then a blind full-text check of every correction, by Claude agents, `second_check/README.md`). 125 cases decided by Martin one by one (`second_check/martin_decisions.jsonl`) |
| Not in this folder | The 3,020 per-paper protocols (`protocol_runs/*.json`, also stored as Zotero notes). They contain long quotes from the full texts, so they are not redistributed |

## (b) Screening of the extended search (`extended_search/`)

| | |
|---|---|
| Prompt | `PROMPT` in `coverage_screen.py` (title and abstract, include/exclude, confidence, reason) |
| Model | `alias.complex-local` (KIT) for all 2,436 screening records |
| Dates | 2026-12-10 and 2026-12-11 |
| Inputs and outputs | `coverage_keyword_extension.csv` (1,671 deduplicated Scopus records, 126 already in the survey), `coverage_screen.jsonl` (one decision per record), `coverage_not_english.csv`, `coverage_595_report.csv` (rescreen of base-query records), `coverage_preprints_report.csv`, `extra_coverage_list.csv` (1,492 candidates) |
| Hand check | Every included paper went through the second check of step (a) on the full text. 163 removed (136 out of scope, 27 without obtainable full text) |
| Missing | The exact strings of the 17 Scopus queries (Dec 10). Only the export file names name the terms (e.g. `scopus_line01_graph_convolution.csv`). The query strings must be added by hand |

## (c) Availability of code, data and trained models (`availability/`)

| | |
|---|---|
| Prompt and rules | `INSTRUCTIONS` in `run_llm.py`, `protocol.json`, `rules.json`, the community skill `SKILL_gml4ps-availability-check.md` |
| Models (2,350 checked papers + 10 dated 2027) | `alias.complex-local` (KIT) 1,641. `alias-glm-5.3-flash` (Blablador) 80. `claude-opus-5-5` (Claude Code subagents, partly on a second machine) 425. KIT `alias.complex-local` via the opencode agent mac-llm-dataset-check-opensource (round v2, 2026-12-09) 210, so KIT 1,851 in total. Manual (unreadable PDFs) 4 |
| Results | `results/availability_results.jsonl` (one record per paper: verbatim quotes, flags, resources, model) |
| Quote check | Every quote compared character by character with the full text (`not_verbatim` field) |
| Link check | `precheck.py`, `precheck_extra.py` (script check of every link). Every link of every released resource reviewed by hand: `human_checks.json` (680 verdicts with date), `link_check_extra_*_2026-12-16.csv`, `martin_flag_decisions.tsv` |
| Sorting | `build.py` applies the fixed rules (`link_types.json`, `data_kind.json`, `timeseries.json`, `irrelevant.json`, `gml.json`, `link_fixes.json`, `canonical_links.json`) and writes the Atlas resources page |
| Note | The model of the 210 round-v2 results was added afterwards (2026-12-17) from the coordination messages of that run |

## Known limits of reproducibility

- Scripts use absolute paths of the authors' machines (Zotero local API, iCloud folder of the Markdown full texts). They document the procedure, but they do not run unchanged elsewhere.
- The full texts (PDF and Markdown) are not redistributed (copyright).
- `categorization/protocol/all_count.py` (full-text term counts) reads an intermediate file from an agent job folder. Its output is stored in the paper repository.
