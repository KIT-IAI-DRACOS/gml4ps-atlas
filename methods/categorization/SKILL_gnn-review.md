---
name: gnn-review
description: Sort papers of the user's GNN-for-power-systems review library into the 8 review categories (Zotero tags), staged by title, abstract and full text, one paper at a time. Use when the user asks to check, sort, tag or re-categorize papers in DRACOS or gnn-review-26-27.
---

# Libraries and tags
- DRACOS group (id 5580131) holds the papers; it uses tags, not collections:
  #forecasting, #optimization-control, #faults-reliability (Stability & Reliability),
  #grid-analysis (Grid Analysis), #cybersecurity, #data-management,
  #emerging-apps, #markets-emissions (Markets & Emissions, added 2026-12-11), #survey (Foundational & Surveys), #methodology.
- gnn-review-26-27 (id 6755273) uses collections of the same 8 names; the 2026 papers live there.
- Env: `ZOTERO_LIBRARY_ID=<id> ZOTERO_LIBRARY_TYPE=group zotero-cli ...` (each command is a new process).
- Count top-level papers via the local API: `/api/groups/<id>/items/top` (Total-Results header).
  The CLI's item count includes attachments and notes.

# Forecasting subcategories (DRACOS, applied 2026-11-26)
Every `#forecasting` paper also carries one `#fc-*` tag and sits in the matching subcollection
of the DRACOS collection "Forecasting" (key KUSDHAM6):
- `#fc-load` (Load, SQHWJBPG): aggregate/regional/grid, residential/individual, multi-energy/IES, EV charging demand.
- `#fc-wind` (Wind, 7YW9PIJ6): wind power and wind speed, incl. wake-aware power prediction.
- `#fc-solar-pv` (Solar/PV, TMVVVUSQ): PV power and solar irradiance.
- `#fc-other` (Others, 2J55ZL9X): electricity price, carbon intensity/emission, generic renewables
  (joint wind+solar, probabilistic), asset state forecasting.
- A paper covering two (e.g. demand + price) gets both tags and both collections.
- Counts at creation: load 81, wind 40, solar-pv 33, other 14 (167 papers).
- When a new paper is tagged `#forecasting`, add its `#fc-*` tag and file it in the subcollection:
  `zotero-cli collections manage --item-keys <key> --add-to <collection key>`.
- Forecast horizon (ultra-short to long) and probabilistic vs point are NOT subcategories.

# Cybersecurity subcategories (DRACOS, applied 2026-11-26)
Every `#cybersecurity` paper also carries one `#cy-*` tag and sits in the matching subcollection
of the DRACOS collection "Cybersecurity" (key UT7F7MVB). Split by WHAT THE DETECTOR READS:
- `#cy-fdia` (False data injection, MA6WYFGC, 35): attacker alters power measurements or state data
  (meters, PMU, load profiles, phase angles); detector reads power-system data.
- `#cy-intrusion` (Intrusion detection, HJMZWX42, 15): IT/communication side (intrusion, APT,
  malicious traffic, security alarms, power IoT); detector reads network traffic, logs, host events.
- `#cy-other` (Other, ZZFIT4RL, 7): attacks on the detectors themselves (adversarial/backdoor),
  detector resilience, privacy-preserving analysis, attack detection combined with another task,
  attack types left unspecified.
- When the abstract does not name the data, read the full text: input data decides the subcategory.
- Generic attack/anomaly methods with no power focus (graph anomaly detection, traffic-only,
  generic cascade games) are trashed, not tagged.

# Optimization & Control subcategories (DRACOS, applied 2026-11-26)
Every `#optimization-control` paper also carries one `#oc-*` tag and sits in the matching subcollection
of the DRACOS collection "Optimization & Control" (key KSQNCCH4). Split by WHAT IS SOLVED OR CONTROLLED:
- `#oc-opf` (OPF, Q7V7JJXM, 34): learned AC/DC OPF, constraint reduction, warm starts, LLM-OPF.
- `#oc-uc` (Unit commitment, LSD8Z9XE, 12): UC, SCUC, frequency-constrained UC.
- `#oc-energy` (Energy management & scheduling, XYT49Q8J, 40): energy management, DSM/demand response,
  EV/V2G scheduling, microgrid, storage, markets, converter-level energy control.
- `#oc-other` (Other, RV4DAM6M, 40): everything else, mainly network control (Volt-Var and voltage control,
  topology control, reconfiguration, restoration, emergency/preventive control, congestion, line flow,
  load shedding, transmission expansion), plus relay protection settings search and DC blocker placement.
  The user chose to keep only clear subcategories; a former `#oc-network` group (37) was merged into Other
  because it mixed distinct problems. Revisit in step 4c (possible split: voltage control vs topology/restoration).
- A new paper tagged `#optimization-control` gets one `#oc-*` tag and is filed in that subcollection.

# Stability & Reliability subcategories (DRACOS, applied 2026-11-26)
Every `#faults-reliability` paper also carries one `#sr-*` tag and sits in the matching subcollection
of the DRACOS collection "Stability & Reliability" (key EK568JMF). Split by the PROBLEM SOLVED:
- `#sr-fault` (Fault detection & localization, AIIHIFWN, 70): fault detection/classification/location,
  voltage sags, protection, islanding, short circuits.
- `#sr-stability` (Stability assessment, XUGGXQWF, 57): transient, voltage, frequency, small-signal stability,
  load margin, stability prediction.
- `#sr-security` (Security & contingency assessment, VXHGEV3T, 26): N-1 contingency screening, security and
  risk assessment, reliability evaluation.
- `#sr-cascade` (Cascading failures, JUS5MJL9): cascades, failure propagation, critical nodes, vulnerability, blackout risk.
- `#sr-resilience` (Resilience & restoration, 6P3KYWA2, created 2026-11-30 by splitting the old "Cascading failures & resilience"): restoration, reconfiguration, recovery and resilience planning/decisions after or before extreme events. Existing papers are re-sorted one at a time.
- `#sr-other` (Other, WVEJ2AHA, 28): equipment condition, time-series anomaly detection, event
  classification, power quality, emergency control.
- The first cut was by title keywords; stability vs security overlap, so read the abstract when unclear.
- A new paper tagged `#faults-reliability` gets one `#sr-*` tag and is filed in that subcollection.

# Data Management subcategories (DRACOS, applied 2026-11-26)
Every `#data-management` paper also carries one `#dm-*` tag and sits in the matching subcollection
of the DRACOS collection "Data Management" (key NP3FU8XU). Scope: data quality (imputation, missing data
recovery), knowledge graphs of grid data, digital twins, load disaggregation, synthetic data, data fusion.
- `#dm-impute` (Missing data & imputation, LE5UA2VZ, 7): missing data recovery, PMU reconstruction, data consistency.
- `#dm-kg` (Knowledge graphs, ESXVWFGA, 8): knowledge graph construction, completion, alignment, reasoning, retrieval.
- `#dm-twin` (Digital twins, UJYNQL48, 3): digital twin models.
- `#dm-generation` (Generation, BIPY2GFW, created 2026-11-26): the GNN itself generates synthetic data,
  scenarios or anomalous events. Simulation-generated datasets that only TEST a GNN are not generation.
- `#dm-other` (Other, MPNF4DB9, 11): load disaggregation, clustering/profiling/pattern mining, data fusion, misc.
- Out of scope (not Data Management): communication-network papers go to `#emerging-apps`; generic
  knowledge-graph methods with one power dataset go to `#methodology`; project-management or systems
  (stream processing) papers with a nominal GNN are trashed.
- A new paper tagged `#data-management` gets one `#dm-*` tag and is filed in that subcollection.

# Grid Analysis subcategories (DRACOS, applied 2026-11-26)
Every `#grid-analysis` paper also carries one `#ga-*` tag and sits in the matching subcollection
of the DRACOS collection "Grid Analysis" (key D4RZDQ4A). Split by the PROBLEM SOLVED:
- `#ga-pf` (Power flow, YMVKY4PF, 35): learned AC/DC power flow, three-phase/unbalanced, probabilistic PF, PF surrogates.
- `#ga-se` (State estimation & monitoring, KJAK95XX, 40): state estimation, voltage estimation, state
  calculation, PMU-based monitoring, node state prediction.
- `#ga-topo` (Topology & parameter identification, VN5C6MCB, 13): topology identification, branch/line
  parameter identification, network partitioning.
- `#ga-other` (Other, D34ADLJR, 22): dynamics, system-level quantities (transfer limits,
  loadability), grid representation/mapping, converter modelling, foundation models.
- Predicting a grid state or quantity is NOT forecasting (see todo 29012); it belongs here.
- A new paper tagged `#grid-analysis` gets one `#ga-*` tag and is filed in that subcollection.
- Duplicate checks done: PowerFlowMultiNet preprint JR7ACFD8 trashed (journal G5KBYFCY kept); the
  operational-risk papers (GV7D696V conference, 67QBZ8KW journal, Q3ERHMGY preprint) are kept.

# Markets & Emissions (DRACOS, added 2026-12-11, Martin)
Category tag `#markets-emissions`, collection "Markets & Emissions" (ZC99TSIW), color Tol muted wine #882255.
Subcategories: `#me-price` (Prices, 8UYRE33G: electricity price forecasting), `#me-market` (Market operation,
UEJZ9W5T: bidding, clearing, trading), `#me-emission` (Emissions, EV8GZIRE: carbon intensity/emission forecasting
and accounting). Price and carbon forecasting moved here from Forecasting > Others. EV charging load stays
Forecasting > Load (`#fc-load`). Survey count after this change: 1,091 (2026-12-11).

# Emerging Apps subcategories (DRACOS, applied 2026-11-26)
Every `#emerging-apps` paper also carries one `#ea-*` tag and sits in the matching subcollection of the
DRACOS collection "Emerging Apps" (key ZQ6NIQVV). Scope: applications beyond operation/analysis (markets,
grid planning, asset management, EV and charging, wind-farm layout, carbon monitoring, smart-grid comms).
- `#ea-comm` (Communication networks, 3KAB3H9V, 4): SDN routing, grid data traffic, ICT-side fault analysis.
- `#ea-other` (Other, JCH8IXRU, 15): planning, asset/defect classification, carbon, wind farm, EV, DSM.
  EV is kept inside Other until the modality-axis decision (todo 28921).
- Image/text-modality papers (line inspection images, defect texts) are judged case by case (todo 29002).
- A new paper tagged `#emerging-apps` gets one `#ea-*` tag and is filed in that subcollection.

# Foundational & Surveys collections (DRACOS, created 2026-11-26)
DRACOS collection "Foundational & Surveys" (key WKJDQKJG) has three subcollections, each mirroring a tag:
- `#survey` (Surveys, R6ZH52FV): reviews and surveys, benchmark-plus-review papers. A survey that has a
  clear topic ALSO carries the topic tag and sits in that topic subcollection too (e.g. wind forecasting
  survey -> `#forecasting` + `#fc-wind`; PF survey -> `#grid-analysis` + `#ga-pf`; fault diagnostics
  review -> `#faults-reliability` + `#sr-fault`). Broad surveys (graph RL, graph ML, foundation models)
  carry `#survey` alone.
- `#datasets` (Datasets & benchmarks, 875CCWQC): datasets and benchmark papers, with the topic tag when
  the benchmark is for one task (fault localization benchmark -> `#faults-reliability` + `#sr-fault`).
- `#methodology` (Methodology, PPEM4FKS): see the Methodology definition below (architecture made or
  inspired by power systems, or a generic method that SHOWS a power application). Pure methods papers
  (e.g. the quantum Kuramoto oscillator paper U65X5U5E) stay in Methodology (user, 2026-11-26).
- A preprint plus journal pair: keep the journal; the arXiv/SSRN copy is merged or trashed.

# Optimization & Control sweep rules (DRACOS, in progress 2026-11-26)
- Pure power flow solvers (even with "optimal" in the title or physics-informed) go to `#grid-analysis`;
  learned OPF / unit commitment / voltage control / dispatch stay in `#optimization-control`.
- Smart-grid communication-network papers (SDN routing, power IoT, grid data traffic, power network
  comm control) are IN scope since 2026-11-26: tag `#emerging-apps` (a "Communication networks" group is
  planned there). Only generic wireless/network papers without grid data (e.g. RU9QT3XZ) are trashed.
  (Earlier OC trashes SR3PV56L, 4CGB245B, LC38ZAE2 are to be restored, todo 29014.)
  Preprint + journal version of the same paper: compare the full texts, keep the journal.
- EV papers are filed by task: demand prediction -> Forecasting, charging scheduling / power control ->
  Optimization & Control, navigation / pricing / traffic / blockchain charging -> Emerging Apps.

# Category definitions
- Forecasting: input prediction (load, wind, PV, price, carbon intensity; EV charging demand counts as load).
- Grid Analysis: physics emulation, power flow, state estimation (also voltage prediction, probabilistic power flow).
- Optimization & Control: OPF, voltage control, unit commitment, market prices learned from OPF.
- Stability & Reliability: faults, transient stability, cascading failures, outages, predictive maintenance.
- Cybersecurity: FDIA, theft detection, attacks.
- Data Management: imputation, synthetic data, digital twins, load disaggregation, clustering/profiling, knowledge graphs.
- Foundational & Surveys: surveys, benchmarks, datasets, theory.
- Methodology (`#methodology`, user definition 2026-11-26): papers where the GNN ARCHITECTURE is made or
  inspired by power systems (designed for power-system properties: topology changes, buses, physics,
  unbalanced phases, ...), OR where a generic method can be directly applied to power systems and the
  paper SHOWS it (a demonstration on power data), not merely mentions it. NOT methodology: a generic GNN
  that only mentions power systems as a motivation or application, or a standard GNN used as a classifier. Earlier methodology tags on generic-method papers (HQI96GCE, TR9PWUU3,
  TPDTZSXH, ...) were made before this definition and are to be re-checked (todo 28974).
- Emerging Apps: markets, planning, asset management, wind-farm layout.

# Category columns and language field (DRACOS, done 2026-11-26)
- Zotero has no tag/collection column, so each DRACOS paper carries its category in `Archive` and its
  subcategory in `Loc. in Archive` (shown via right-click on the column header). Several categories are
  joined with " | " in the same order in both fields; several subtags of one category with " + ".
  Built from the tags: `#forecasting` -> Forecasting, `#faults-reliability` -> Stability & Reliability,
  `#survey/#datasets/#methodology` -> Foundational & Surveys with subcategory Surveys / Datasets &
  benchmarks / Methodology, etc. Set with `zotero-cli edit KEY --field "archive=..." --field
  "archiveLocation=..."`. Refresh these two fields for every paper after any retagging (it overwrote the
  old import value "Scopus" in `Archive`).
- The `Language` field is the single value `English` on every paper (not `en`, not empty); set it on each
  newly added paper (`edit --language English`).

# Moving papers from the staging library to DRACOS (procedure, done 2026-11-26)
Staging library gnn-review-26-27 (6755273) was emptied into DRACOS (5580131) category by category.
- Order: dedupe against DRACOS (DOI, then normalized title); trash staging copies that already exist
  there; put clear papers through automatically; discuss the unsure ones THREE at a time (key, year, title,
  abstract, "GNN task" line, one recommendation, one alternative); read the full text when the abstract
  does not say what is predicted or what the GNN does. After the user answers, add, verify, trash the original.
- Where the user chose two categories, add both tag sets and both subcollections (the protocol note still
  keeps only the primary; today's explicit user choices override that).
- Adding one paper: `zotero-cli add doi <DOI> --tags '[...]' --collections K1,K2 --attach-file <pdf>`
  (storage path `~/Zotero/storage/<attachmentKey>/*.pdf`). arXiv DOIs (10.48550/arXiv.*) are not in Crossref:
  use `add url https://arxiv.org/abs/<id>` (attaches the PDF itself). Papers without a DOI (SSRN) or with a
  DOI Crossref lacks: `add csl-json --json -` built from the staging metadata (title, authors, year,
  container, abstract, URL, DOI), then `attach --file`. Run `add` with `--if-exists skip`.
- After every add: write the abstract (`edit --abstract`, import leaves it empty), remove the `#NotRead`
  tag the import adds, check the title has no HTML, copy the "No PDF access" note when the paper has no
  PDF, then trash the staging original (`delete item`, goes to Trash). Never trash a PDF with annotations.
- Parse metadata JSON with `json.loads(..., strict=False)` (some abstracts contain invalid escapes that
  break `jq`). Run one batch job at a time; a transient "no verdict" from the shell classifier means
  retry once. `collections create --parent KEY NAME` (parent before the name).
- DRACOS tag scheme per category: Grid Analysis `#ga-pf|se|topo|other`, Data Management
  `#dm-impute|kg|twin|generation|other`, Emerging Apps `#ea-comm|other`; every category tag is paired with
  its subtag and subcollection. Fix any paper that has a category tag without its subtag.
- Trashed by user decision (not in scope): cellular/telecom networks without grid data, computer vision on
  workers (helmet detection), weather/wildfire hazard classification without grid data, construction-site
  environmental monitoring, a digital-twin testbed whose GNN is only an inherited predictor, a legal
  compliance knowledge-graph paper, a spiking/quantum toy model on a 3-node network is questionable.

# Library cleanup (gnn-review-26-27, done 2026-11-26)
Run after a Scopus/SSRN import, before sorting. Each step only after the user's yes.
- Duplicates: `zotero-cli duplicates find --method both`, then `duplicates merge --keeper-key K
  --duplicate-keys D1,D2` (merge keeps tags, collections and attachments; duplicates go to Trash).
  Keep the copy with the better metadata (real issue/pages, DOI), not automatically the newest;
  for a preprint plus journal version keep the journal version. Show the pairs first.
- Imported tags: keep only tags starting with `#` (`#NotRead`, `#forecasting`, ...); every other
  tag is a publisher keyword, the user adds none by hand. Remove by replacing the tag list with
  the `#` tags only: `zotero-cli edit <key> --tags '["#NotRead", ...]'` per item.
  `get recent --limit 1000` lists all papers with their tags; it can miss one, so re-check.
- Imported notes: the Scopus export became one note per field (EID, Export Date, Cited By,
  Correspondence Address, Funding details/text, Conference name/code/date, CODEN). Delete these
  with `zotero-cli notes delete --item-key <NOTE key>` (goes to Trash). Keep the user's own notes,
  notes saying why a PDF is missing, and arXiv "Comment:" notes that name a venue.
- Collections: the `scopus_*` import collections and `Unsorted` are removed once every paper
  sits in a category collection; deleting a collection keeps its papers.
- Missing PDFs: `zotero-cli coverage --limit 2000` lists them. Try OpenAlex/arXiv first (title
  match >= 0.9, check the bytes start with `%PDF`; never send the user's email to Unpaywall).
  The rest: open the DOI or SSRN abstract page in Chrome in batches of 5 and let the user
  download; attach from ~/Downloads with `zotero-cli attach <key> --file <ABSOLUTE path>`.
  For paywalled or SSRN-removed papers add a note "No PDF access through KIT (<publisher>,
  checked <date>): <url>". A DOI that does not resolve: ask, then trash the item.
- Attachments (DRACOS, 2026-11-26): imported `page-N.html` files, web snapshots, Notion links,
  link-only PDFs and `*.ocr.pdf` OCR copies are junk; keep one real PDF per paper (manual file over
  browser "Full Text PDF", published over arXiv/submitted). List them via the local API
  `/api/groups/<id>/items?itemType=attachment&limit=100&start=N` (the CLI is too slow for this).
- NEVER delete the user's annotations (highlights, comments, image boxes, notes in the Zotero
  reader). Before deleting any PDF, count annotations per attachment
  (`itemType=annotation`, group by `parentItem`) and keep every attachment that has some.
- Gotchas: run one zotero-cli batch job at a time (overlapping runs gave empty output and
  segfaults); a loop must export `ZOTERO_LIBRARY_ID=6755273 ZOTERO_LIBRARY_TYPE=group`.

# Workflow
1. Stage 1, title: keyword prefilter, then judge titles.
2. Stage 2, abstract: read abstracts of doubtful ones.
3. Stage 3, full text (`zotero-cli get fulltext <key>`): contributions, conclusion, term counts.
4. Present ONE paper at a time: key, year, full title, full abstract, the TASK OF THE GNN IN THIS
   PAPER (one line: what the graph network itself does, and which parts are non-GNN), a recommended
   action (tag changes) and the alternatives. Wait for the user's answer before the next paper.
   Log each answer to `decisions.csv` in the scratchpad.
4b. Final re-check by the local model: once categories and subcategories are set, the user wants
   the KIT local model (opencode, `kit/alias.complex-local`) to read each paper's full text again
   and confirm that its category and subcategory still fit. It reports mismatches only; the user
   decides. Run it as a separate pass after tagging, never in place of the stages above.
4c. After the local-model re-check, review the scheme itself: are new subcategories needed (a
   subcategory that has grown too broad, or many papers in "Other"), or should any be renamed?
   Propose names and which papers would move, and wait for the user's yes before changing tags
   or collections.
5. Apply with `zotero-cli edit <key> --add-tags/--remove-tags` only after the user approves
   the batch. Read the tags back to verify. Never trash without explicit OK.
6. After every tag or collection change (and for every newly added paper) update the two category
   columns `Archive` (category) and `Loc. in Archive` (subcategory) from the tags, and set `Language`
   to `English`; see "Category columns and language field". Do this for the changed papers right away,
   or rebuild it for the whole library when many tags changed.

# Decision rules learned from the user
- RULE (user, 2026-11-26): for every paper first answer "what is the task of the GNN in this
  paper?" and state it in the presentation. When a paper would get two or more categories, first
  try to put it in ONE category, chosen by WHAT THE GNN IS USED FOR (the task the graph network
  itself solves).
  Parts done by non-GNN methods (conventional optimizers, MILP, metaheuristics, LSTM/transformer
  forecasters, RL without a graph encoder) do not earn a tag. Only if the GNN really does two jobs
  does the paper get two categories. Ask the user when the GNN's role is unclear. Examples: GNN only
  in the forecaster, UC solved conventionally -> Forecasting only (38DP4XW3); GNN only evaluates
  resilience inside a design optimization -> Stability & Reliability only (UBNLSTY8).
- Dual-field papers get both tags only when the GNN is used for both fields (see the rule above);
  off-topic (generic, traffic-only, CFD) go to Trash.
- Forecasting with a real second contribution gets a second tag
  (optimization, cybersecurity, data management, survey) only if the GNN serves that second job.
- Imputation built into a forecaster is NOT a separate tag; a separate cleaning pipeline
  (data correction, imputation, recovery) is #data-management.
- Time-series anomaly / bad-data detection on grid measurements (no attack modeled) is
  #faults-reliability + #sr-other (user decision 2026-11-26, e.g. GDN anomaly detection protecting
  state estimation; DRACOS already files 10 such papers there). Only the correction/recovery
  pipeline around it is #data-management. If an attack is modeled, it is Cybersecurity instead.
- Learning OPF prices/solutions is #optimization-control, not forecasting.
- Non-intrusive load monitoring/disaggregation with a learned graph model (device or appliance-state graphs) -> `#emerging-apps` + `#ea-other` (decided 2026-11-30: IBCVQJBY, GHCLZK9G); NILM only as graph signal processing before a non-graph CNN -> trash (EISCT749); NILM used to forecast load -> Forecasting > Load (KQ95TZFD). Knowledge-graph feature mining: #data-management.
- Wake-loss / wind-farm power estimation: #emerging-apps; keep in Forecasting only when
  the paper frames it as power prediction.
- Surveys of forecasting get the topic tag plus #survey.
- Carbon intensity forecasting stays in Forecasting.
- "Forecasting" in a title is not enough. The Forecasting category is only for predicting INPUTS to
  the grid (load, wind, PV, price, carbon intensity). Predicting grid OUTCOMES or states is filed by
  the problem solved: voltage/line-flow/state prediction -> #grid-analysis; overload, outage, fault,
  stability or cascade prediction -> #faults-reliability; asset condition -> #fc-other only when it
  is a time-series forecast of the equipment state. A forecaster used only as a helper inside a
  capacity/optimization pipeline is not tagged #forecasting. (Learned 2026-11-26, e.g. 26ZKPP5E
  overload-risk forecasting -> #faults-reliability + #sr-security only.)
- Clustering, load profiling and consumption pattern mining (no prediction step) -> #data-management,
  even when it supports dispatch.
- Decisions from the 2026-11-26 sweep (user): relay protection settings / extreme operating condition
  search -> `#oc-other`; device-level power-quality, ride-through and converter controllers with a GNN ->
  `#oc-other`; metaheuristic + GNN energy management hybrids -> `#oc-energy`; sensor/PMU placement ->
  `#oc-other`; GNN scheduling surrogates and warm starts for SCED/Benders -> `#oc-energy`; unit
  commitment and OPF solved or warm-started by a GNN -> `#oc-uc` / `#oc-opf`.
- Critical-node identification, cascade/outage risk, vulnerability -> `#sr-cascade`; restoration, resilience design and extreme-event response -> `#sr-resilience`;
  N-1 contingency screening, risk and security scores -> `#sr-security`; oscillation localization and
  stability prediction -> `#sr-stability`; equipment condition, predictive maintenance, anomaly detection
  on measurements -> `#sr-other`; fault diagnosis and localization -> `#sr-fault`.
- Cybersecurity split by data read: power measurements -> `#cy-fdia`; network traffic/logs/IT-side ->
  `#cy-intrusion`; adversarial/camouflage attacks on detectors, privacy, cyber-physical mixed data,
  software vulnerability code graphs, theft detection, BESS telemetry anomaly -> `#cy-other`.
- Not Forecasting even if "forecasting/demand" is in the title: material demand for grid projects
  (procurement) -> `#emerging-apps`; overload risk, line flow, voltage, state -> by problem solved;
  long-horizon planning indicators (2020-2050) -> `#emerging-apps`. Price and carbon intensity
  prediction stay Forecasting (`#fc-other`).
- Planning, markets, asset/project management, EV and
  storage planning -> `#emerging-apps` + `#ea-other`; ICT-side data path or link papers -> `#ea-comm`.
- PV hosting capacity and renewable carrying capacity estimation (the GNN predicts a system-level limit) -> `#grid-analysis` + `#ga-other` (decided 2026-11-29, QNC42YPD, CHBFEZ53).
- Online inertia/damping estimation from PMU data = system monitoring -> `#grid-analysis` + `#ga-se` (decided 2026-11-29, EFQAJDM4).
- Carbon emission flow (CEF): when the GNN solves/infers it as a physics-informed power-flow model -> `#grid-analysis` + `#ga-pf`; carbon intensity prediction stays Forecasting.
- Foundation models: forecasting foundation model -> topic forecasting tag; PF/SE foundation model ->
  `#ga-other`; topology-generalizable OPF model -> `#oc-opf`.
- A paper that measures what a GNN does only as a baseline or helper (feature completion, bias correction
  of weather fields, user classification inside a pricing game) does not take the GNN's field as category.
- Graph ML beyond GNNs is in scope (random walk fingerprints, spectral, simplicial); OpenProject task 29040
  tracks a search for such papers.
- Check the actual tag on each item, not just the candidate list.

# Pitfalls
- 5620 items counts attachments; use items/top (798 top-level papers).
- Keyword prefilters miss typos ("Forcasting") and missing abstracts.
- A paper can carry a category tag only by hand; verify before assuming membership.

# Protocol note template (one Zotero child note per paper)

**Workflow (JSON first):** the model outputs ONE JSON object per paper (keys `paper`, `q0`..`q29` (`q29` optional in older runs), `q19_detail`; controlled values and types are enforced by `protocol/protocol.py`; worked example `protocol/CJCS2BW3.json`). Run `python3 -I protocol/protocol.py validate X.json`; on INVALID, feed the error list back to the model and retry. Then `python3 -I protocol/protocol.py append <PAPERKEY> X.json [--group ID]` adds it to the paper's single protocol note, stored as `{"runs": [run, run, ...]}` (creates the note if missing). NEVER overwrite or delete earlier runs: a rewrite by a newer model is a new run, so models and dates can be compared (`q0` identifies model and date). The model outputs only its own run, never the whole array. The Zotero plugin `~/git-github/zotero-protocol-view` shows the newest run, with a dropdown for older ones. `render` (readable text) is optional. Closed values: q5 journal|conference|preprint|unreviewed; q9 forecasting|prediction|not_applicable; q11 list of node|edge|graph; q12 real|synthetic|both|not_stated; q15 {level: transmission|subtransmission|distribution|mixed|not_stated, nodes}; q16 static|dynamic|not_stated; q17 tested|claimed_untested|not_addressed|no; q18 {types: graph_convolution|message_passing|attention|transformer|other, detail}; q19 main|module|baseline|mentioned; q21 {explainability, interpretability, trustworthiness} each string or null; q22 {data, models, code} lists of URLs; q23 string; q24 {review, field, reason}; q25 {primary: tag, secondary: [tags], reason}; q26, q27, q28 strings ("not stated" if absent). q6 and q25 hold ONLY the category tags (#forecasting, #optimization-control, #faults-reliability, #grid-analysis, #cybersecurity, #data-management, #emerging-apps, #survey, #methodology); cross-cutting topics such as explainability are later hashtags, not categories, and are described in q21. Question numbers are stable ids (25-27 were added later and sit inside groups B and E). Rule for multi-category papers: tag only the PRIMARY category in Zotero (where the GNN is actually employed, e.g. the paper forecasts although `optimization` is in the title); secondaries stay in q25 only, so no duplicate tags.

**Scope (user decision 2026-11-28):** the review is about graph MACHINE LEARNING in power systems, not only GNNs. Graph-based ML without a neural network (spectral clustering, graph signal processing, random-walk or simplicial methods, graph-based classical ML) is in scope; q18 `other` + detail covers it and q19 describes the role of the graph-ML component. Graph ML needs a learning method on a graph that is implemented or evaluated: knowledge-graph construction, graph mining without a trained model (association rules, path analysis, plain community detection) and papers that only describe or mention GNNs do NOT count. A paper is out of scope if it has no graph-based learning in this sense (flag `not_graph_ml`) or is not about power systems (`not_power_systems`).

**q29 flags (optional list, [] if nothing):** the model compares the paper with its CURRENT Zotero data (category, subcategory, title, year, item type) and reports inconsistencies: `wrong_category`, `wrong_subcategory`, `metadata_mismatch`, `duplicate`, `not_graph_ml` (older runs: `not_gnn`, same meaning, accepted), `not_power_systems`, `wrong_item_type`, `other`, each with a concrete detail. Flags are suggestions for the user, never applied automatically. `protocol/run_protocol.py` runs the local model over papers (JSON into `protocol_runs/`, one request per paper, shared KIT counter), `protocol/append_runs.py` adds finished runs to the Zotero notes.

Rendered note format:

Every checked paper gets one child note in Zotero so later (newer/local) models can redo or audit the review. Answer from the full text, one short sentence per question, "not stated" if absent. First line of the note = title (Paper line). Questions 23-24 are the model's own judgment, not extracted facts: q23 = opinion (2-3 sentences, strengths/weaknesses, what is interesting); q24 = {review, field, reason} with grades marginal|low|medium|high|essential, `review` = relevance for OUR review paper, `field` = importance for the GNN-for-power-systems field. Be critical and state if the authors belong to our group (possible bias).

(`append` handles note creation/update and verification; avoid `head -c -4` pipes.) Question 0 = model id + date (e.g. `claude-sonnet-5-5, 2026-11-26`). Reference example: Sadric et al., DRACOS `CJCS2BW3`, note `6DCSJ79E`.

```
**Paper:** <title> · <authors> · <year> · <venue> · DOI <doi> · Zotero DRACOS `<key>`

**Record**
**0. Which model wrote this note, and on which date?** —
**A. The paper**
**1. Which research question does the paper state?** —
**2. What is the main contribution?** —
**3. What does the paper claim as first/new?** —
**4. Limitations and future work named by the authors?** —
**5. Peer reviewed (journal/conference), preprint, or unreviewed?** —
**B. Classification**
**6. Application field(s) (tags)?** —
**7. Subfield (subcategory tag) and why it belongs there (one sentence)?** —
**8. Component-level paper? Which component (converter, transformer, circuit, other)?** —
**9. If forecasting: actual forecasting (future load, wind, PV, price) or prediction of a state/quantity?** —
**25. If two or more categories apply: which is where the GNN is actually employed (primary), which are secondary, and why?** —
**C. Task and data**
**10. Which task(s) and target(s)?** —
**11. Prediction node-, edge- or graph-level (or mix)?** —
**12. Real-world data or only synthetic/simulated?** —
**13. Data information (size, test systems, availability)?** —
**D. Graph**
**14. What are nodes and edges?** —
**15. System level (transmission/subtransmission/distribution) and graph size (number of nodes)?** —
**16. Static or dynamic (topology change)?** —
**17. Generalizes across topologies/systems (inductive transfer), and tested?** —
**E. Method**
**18. Graph-ML type (graph convolution, message passing, graph attention, graph transformer, other; non-neural graph methods such as spectral clustering = other + detail)?** —
**19. Role of the graph-ML component (GNN or other graph method): main method, one module of several, only a baseline, or only mentioned? If several parts, which part does graph ML serve?** —
**28. Task of the graph model in the method (one sentence, required for every paper, e.g. "encodes grid topology and features as the state for the RL agent")?** —
**20. Buzzwords/learning paradigms combined (RL, physics-informed ML/NNs, federated, foundation models, ...)?** —
**21. Explainability, interpretability, trustworthiness: which of the three, separately, and how?** —
**26. Why do the authors say GNNs are good for this task/subtask (if stated)?** —
**27. Disadvantages or weaknesses of GNNs named by the authors (if stated)?** —
**F. Open science**
**22. Links to data, models, code?** —
**G. Model opinion**
**23. Opinion of the model (subjective, 2-3 sentences)?** —
**24. Relevance grade for our review and for the field, with reason?** —
```

## Export: public CSV, review figures, citation counts

`protocol/export_dracos.py [--write] [--last-year 2025]` (dry run without `--write`; needs Zotero running) exports all DRACOS papers that carry a category tag:
- private full CSV: `iCloud RESEARCH/dracos-export/DRACOS_full.csv`
- public CSV for the webpage: `~/git-github/graph-ml-power-sys/DRACOS.csv` (columns Key, Item Type, Publication Year, Author, Title, Publication Title, DOI, Url, Date, Manual Tags = category tags only, Citations)
- review figures: numbers in `~/git-overleaf/graph-ml-power-systems/revision/tikz/{publications_per_year,topic_trend_category_trends,applications_overview}_tikz.tex` (figures stop at `--last-year`; `transmission_distribution_tikz.tex` is not count-based and untouched)
- citation counts: OpenAlex `cited_by_count` by DOI (arXiv URLs map to the 10.48550/arxiv.<id> DOI), cached in `dracos-export/citations.json`, refreshed when older than 30 days. Optional `OPENALEX_API_KEY` for a private daily budget. Zotero is not modified.

The script never commits or pushes: check `git diff` in both repos, then commit and push (no AI co-author trailers). Hard-coded numbers in the review prose (`04_applications.tex`) are not updated automatically.

## Reviewing model flags (wrong_category / wrong_subcategory)
- Go through `dracos-export/wrong_category_queue.json` one paper at a time: `protocol/show_queue.py wrong_category_queue N` (shows current collections, tags, the model's q25 and flag, opens the item in Zotero).
- Zotero has no "primary" category: a paper in several categories is fine when the right ones are among them. A flag that only wants a different primary is noise.
- Forecasting = inputs only (load, wind, PV, price, carbon intensity); predicting voltage/flow states is #grid-analysis (the model keeps flagging this wrongly).
- Highlight what the GNN does: for each paper shown, add a pink (Zotero `magenta`) highlight on the sentence/paragraph that states the GNN's task: the sentence must show the APPLICATION (what the GNN predicts/classifies/decides for which task), never a generic line such as "GNNs capture the structure" or a GNN definition; find the sentence in the Markdown, page via `zotero-cli read KEY --find "..."`, PDF key via `zotero-cli path KEY`, then `zotero-cli annotations create --attachment-key ATT --page N --text "exact sentence" --color magenta`. Never remove existing annotations.
- Record every decision that differs from the model as a manual run: `protocol/manual_run.py KEY --primary TAG [--secondary TAG ...] --reason "why"`. It appends a run with q0.model "MS (manual)" and clears q29, so the note shows the settled answer. The model's runs stay. `q0` of a manual run holds `model`, `date`, `time`, `based_on` (the model run it copies) and `changes` (every changed field as `{from, to}`), so each later run documents exactly what it changed. A newer manual run replaces the previous manual run, never a model run.

### Filing principles from the 2026-11-29 flag review (decided one paper at a time)
- **Category = what the GNN predicts or decides.** Downstream or surrounding modules (OPF/PSO/MILP solvers, MPC, DRL scheduling, risk scoring, blockchain, ARIMA, GA) do not set the category, and the paper is not filed there as a second category unless the GNN also serves that task. Default is "move only", not "add".
- Predicting a grid state or quantity (voltage, line loss, system limits, converter performance) is Grid Analysis (`#ga-se`, `#ga-pf`, `#ga-other`); predicting overload, fault, stability or cascade risk is Stability & Reliability; EV charging demand, wind, PV, load, price and carbon intensity are Forecasting; a paper forecasting wind, PV and load together goes to Load, Wind and Solar/PV.
- A GNN as TSA/security surrogate inside a TSC-OPF stays in Stability assessment (GNN learns stability, the OPF solver is not graph-based).
- Relay setting calculation, learning a MILP solution (market clearing), converter modelling: Optimization & Control > Other / Emerging Apps (markets) / Grid Analysis > Other as before; the model's "primary category" flags on these are noise.
- GNN only as helper (feature completion, user classification) with a non-graph forecaster or pricing model after it: the helper's field does not decide; keep the topic category (project/asset management, customer analysis -> Emerging Apps).
- Vision papers proposing a GNN foundation model are not Surveys.
- Trash when the graphs are not grids and no power data is used (program graphs for code vulnerabilities, satellite telemetry, water treatment testbeds, general time-series benchmarks), even if the title suggests a power link.
- Tag changes go one tag per `zotero-cli edit` call; `#datasets` is not a category tag (Datasets & benchmarks = `#methodology`).

## Keyword coverage: screening missed papers with the local model (background, added 2026-12-10)
Why: the base Scopus query (`"Graph Neural Networks" AND ("Power Grid" OR "Power Systems")`) misses papers that say
"graph convolution", "graph attention", "distribution network", ... A 17-line keyword extension (Martin's Chrome export,
2026-12-10, analyzed by backend) found 1,756 extra documents, about 850 to 1,130 relevant, 126 already in the survey.
Data: `~/git-overleaf/graph-ml-power-systems/revision/backend_scripts/cov_union.json` (Scopus rows with abstract, `lines`,
`insurvey`), summary CSV `revision/coverage_keyword_extension.csv`. Biggest gaps: graph convolution, graph attention.
- Run (background, resumable, shares the KIT counter): `nohup zsh -ic 'python3 -I protocol/coverage_screen.py IN.json OUT.jsonl --workers 3' > OUT.log 2>&1 &`
  The 2026-12-10 run writes `revision/coverage_screen.jsonl` (log `coverage_screen.log`). Re-running the same command
  continues where it stopped (e.g. after the daily budget). `--min-cited N` screens highly cited papers first.
- The prompt applies the scope rules above (graph ML implemented or evaluated, ELECTRIC power system) and must quote the
  abstract for both. The script re-checks that both quotes really occur in the abstract and turns an include without them
  into an exclude. The plain prompt without quotes included about 70% of everything (too lenient).
- Summary: `coverage_screen.py --summary OUT.jsonl SUMMARY.csv` (includes first, sorted by citations, with the proposed
  category and the GNN task). Papers without an abstract or with failed requests are listed with their link for
  manual opening in Chrome.
- Nothing goes to Zotero automatically. Martin decides whether missed papers are ADDED (then: present includes one at a time
  as in the Workflow, most-cited first) or only REPORTED as a limitation in Appendix A (OpenProject #30040).

## Updating everything after papers are added or retagged (review numbers)
Adding papers changes numbers all over the paper. Order:
1. Zotero (DRACOS): tags + subtag + subcollection, `Archive`/`Loc. in Archive`, `Language`, PDF (see procedures above).
2. Full text: Markdown into iCloud `RESEARCH/dracos-markdown` (`protocol/to_markdown.py`), then `run_protocol.py --keys ... --append`.
3. `protocol/export_dracos.py --write`: DRACOS.csv, publication figures (`revision/tikz/*_tikz.tex`), citation counts.
   `protocol/subcategory_figures.py` for the subcategory figures.
4. Atlas (backend, repo graph-ml-power-sys): `data/gml4ps_atlas_papers.json` (the survey list, 1,080 on 2026-12-10).
5. Full-text counts (backend scripts, copies in `revision/backend_scripts/`): `all_count.py` (physics-informed, RL,
   explainability shares per year), `topo_count.py` (topology share, 178 of 993), resource check `stats.json`
   (code 9%, data 3%, public dataset 7%, 1,067 checked).
**One command for steps 3 to 6 and all checks (local only, never commits or pushes):**
`python3 -I protocol/refresh_review.py [--export] [--atlas] [--resources] [--write] [--no-build] [--no-web]`
- `--export` runs export_dracos.py (Zotero must run). `--atlas` copies DRACOS.csv into the atlas data and rebuilds the
  atlas figures. `--resources` rebuilds the public resources page (`data/availability_llm/build.py --atlas`, copied to
  `data/public_resources.html`). Without these flags it only checks.
- Numbers: recomputed from the sources (atlas JSON = survey list; `data/availability_llm/stats.json` = code/data check;
  `revision/backend_scripts/{all,topo}_counts.json` = full-text counts; the atlas tags = category shares; the Venn macros)
  and compared with every place in the text that the registry `REG` knows: both versions, abstract, rebuttal, updates
  file. Old wording inside `\chreplaced{..}{OLD}`, `\chold`, `\chdeleted` and comments is ignored. `--write` fixes mismatches.
  Covered: survey size, per-year counts, 2027 papers, 1,067 checked, all code/data/tool percentages, "fewer than 10%/5%"
  (true share must be below), topology 178 of 993, category shares (optimization, grid), RL/physics-informed/XAI caption
  numbers vs the figure bars, the bars vs a recount from the full-text counts (XAI vs its own counts), the explainability
  pie labels vs its counts and the text (27%, 23%), the Venn sums (both + only = totals, survey = atlas) and its caption.
- Builds: review_changes (2x), rebuttal_letter, the clean template; test-compiles every `revision/tikz/*_tikz.tex` into
  /tmp (committed PDFs stay untouched).
- Webpage: DRACOS.csv, data csv and json agree, unique keys, every paper has a category tag, index/meta/edges parse.
  Public resources page: one resource check (`r_<key>.json`) per paper with full text, stats.json matches, no checked
  paper that left the survey, the page shows the current paper count.
- "please open manually in Chrome": papers whose full text is missing (PDF not downloadable or not converted), with the
  DOI/SSRN link. Martin downloads them in Chrome, then attach in Zotero and convert (to_markdown.py). The same rule holds
  for every script in this skill: whatever it cannot fetch is LISTED with its link, never skipped silently.
- Ends with "BROKEN: ..." lines and exit code 1 when anything fails. Run it after every library change and before every
  push. When a new number appears in the text, add an anchored pattern to `REG` (or `LESS` for "fewer than").
- Not automated yet: rerunning `all_count.py`/`topo_count.py` and the availability LLM step for NEW papers (they need the
  Markdown full texts); the refresh flags it (bars vs recount, papers without resource check) so it is never missed.
6. Hard-coded numbers the registry does not know are NOT updated by any script. Check and update by hand (both `chapters/` and
   `revision/review_chapters/`, plus abstract in `els-cas-templates/cas-sc-template.tex` / `revision/review_changes.tex`,
   Appendix, `revision/rebuttal_letter.tex`, `revision/updates_beyond_reviewers.tex`): total surveyed (1,080), per-year
   counts in Ch. 4 (190/323/372), Fig. caption "1,071 of 1,080, nine dated 2027", 1,067 checked, 9%/3%/7%/2%/8%/27%,
   "fewer than 10%/5%", 178 of 993 (18%), trend shares in figure captions (RL, physics-informed, XAI), Venn numbers in
   `revision/tikz/search_coverage_tikz.tex` (1,495/900/180/595). `grep -n "1,080\|1,067\|993"` finds most of them.

## Automatic pipeline for new or changed papers (added 2026-12-10)
`nohup zsh -ic 'python3 -I protocol/update_new_papers.py' > update.log 2>&1 &` (run from the skill folder; `--dry-run` shows
what is missing, `--skip 1,3` skips steps). For every paper in the survey list it finds what is missing and runs only that:
1. full text: `to_markdown.py --only KEYS` (Docling, PDF from Zotero);
2. protocol: `run_protocol.py --keys KEYS --append` (q1..q29 note in Zotero);
3. data/code/weights: `data/availability_llm/run_llm.py` with the SAME instructions as for the 1,067 checked papers, the
   quote check of watch.sh, `fix_nrel.py`, `gh_classify.py`, `build.py --atlas` (applies the inclusion rules: test network
   only, not reusable, time series, not power-system data, commercial software ...), copy to `data/public_resources.html`;
4. counts: `all_count.py`, `topo_count.py` (copies of backend's scripts, outputs in `revision/backend_scripts/`);
5. `refresh_review.py` (numbers, figures, builds, webpage).
Typical use: after papers are added to Zotero, `refresh_review.py --export --atlas`, then `update_new_papers.py`.
Never commits or pushes.

**The model must say when it is unsure.** All three model steps report doubt instead of guessing silently:
`run_protocol.py` adds a q29 flag `other` with "uncertain: q<n>, ..."; `coverage_screen.py` returns `confidence`
high/low and `uncertain_about`; availability quotes that are not found verbatim in the full text are flagged.
`update_new_papers.py` and `coverage_screen.py --summary` list all of these for Martin, together with everything that could
not be fetched (no PDF, conversion failed, model error, links no human has checked yet), each with its link to open in Chrome.

## Trashing papers: always record why
Use `protocol/trash_paper.py KEY "reason"`: it adds a child note "Trashed <date>: <reason>" to the paper (it stays with the item if restored) and a line to `dracos-export/trash_log.tsv`, then trashes the paper. Trash only papers the user has named; one paper at a time (key, facts from the protocol run, recommendation, open it in Zotero with `zotero-cli open KEY`). Empty trash only on the user's explicit request.
