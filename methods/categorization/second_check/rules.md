# Libraries and tags
- DRACOS group (id 5580131) holds the papers; it uses tags, not collections:
  #forecasting, #optimization-control, #faults-reliability (Stability & Reliability),
  #grid-analysis (Grid Topology & State), #cybersecurity, #data-management,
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
- Grid Topology & State: physics emulation, power flow, state estimation (also voltage prediction, probabilistic power flow).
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

### Filing principles from the 2026-11-29 flag review (decided one paper at a time)
- **Category = what the GNN predicts or decides.** Downstream or surrounding modules (OPF/PSO/MILP solvers, MPC, DRL scheduling, risk scoring, blockchain, ARIMA, GA) do not set the category, and the paper is not filed there as a second category unless the GNN also serves that task. Default is "move only", not "add".
- Predicting a grid state or quantity (voltage, line loss, system limits, converter performance) is Grid Analysis (`#ga-se`, `#ga-pf`, `#ga-other`); predicting overload, fault, stability or cascade risk is Stability & Reliability; EV charging demand, wind, PV, load, price and carbon intensity are Forecasting; a paper forecasting wind, PV and load together goes to Load, Wind and Solar/PV.
- A GNN as TSA/security surrogate inside a TSC-OPF stays in Stability assessment (GNN learns stability, the OPF solver is not graph-based).
- Relay setting calculation, learning a MILP solution (market clearing), converter modelling: Optimization & Control > Other / Emerging Apps (markets) / Grid Analysis > Other as before; the model's "primary category" flags on these are noise.
- GNN only as helper (feature completion, user classification) with a non-graph forecaster or pricing model after it: the helper's field does not decide; keep the topic category (project/asset management, customer analysis -> Emerging Apps).
- Vision papers proposing a GNN foundation model are not Surveys.
- Trash when the graphs are not grids and no power data is used (program graphs for code vulnerabilities, satellite telemetry, water treatment testbeds, general time-series benchmarks), even if the title suggests a power link.
- Tag changes go one tag per `zotero-cli edit` call; `#datasets` is not a category tag (Datasets & benchmarks = `#methodology`).