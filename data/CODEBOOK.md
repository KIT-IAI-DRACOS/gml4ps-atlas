# GML4PS Atlas codebook (draft)

Version v1.0.0. This file defines the eight categories and the subcategories of the GML4PS Atlas (Graph Machine Learning for Power Systems). Counts come from `papers.csv` (1080 papers). A paper that serves two categories carries two category tags, so the category counts add up to more than 1080 (58 papers carry two category tags).

## Rule for assigning a category

The category is what the graph model itself does in the paper. Parts solved by other methods do not earn a tag. Examples are a conventional optimizer after a GNN forecaster, a plain LSTM next to the graph model, or reinforcement learning without a graph encoder. A paper gets a second category only if the graph model does both jobs. Scope is graph machine learning, not only graph neural networks. A learning method on a graph that is implemented or evaluated counts. Knowledge graph construction, graph mining without a trained model and papers that only mention GNNs do not count.

## Categories and subcategories

### 1. Forecasting (tag `#forecasting`, 248 papers)
Graph models that predict future values of grid inputs such as load, wind, solar power, prices or carbon intensity. Predicting a state of the grid at the current time is not forecasting and belongs to Grid Analysis.
- Load (118): aggregate, regional, residential, multi-energy and EV charging demand.
- Wind (65): wind power and wind speed, including wake-aware prediction.
- Solar/PV (50): PV power and solar irradiance.
- Others (26): electricity price, carbon intensity and emissions, generic renewables, asset state forecasting.

### 2. Grid Analysis (tag `#grid-analysis`, 159 papers)
Graph models that estimate or compute a grid state or quantity from measurements or inputs.
- Power flow (58): learned AC and DC power flow, probabilistic power flow, surrogates.
- State estimation & monitoring (63): state and voltage estimation, PMU-based monitoring.
- Topology & parameter identification (16): topology, line parameter and network partition identification.
- Other (14): dynamics, system-level quantities such as transfer limits, grid representation, converter modeling, foundation models.

### 3. Optimization and Control (tag `#optimization-control`, 215 papers)
Graph models that solve or accelerate optimization problems or learn control policies.
- OPF (50): learned optimal power flow, constraint reduction, warm starts.
- Unit commitment (18): unit commitment and its variants.
- Energy management & scheduling (68): energy management, demand response, EV and storage scheduling, microgrids, markets.
- Other (69): network control such as voltage control, topology control, reconfiguration, restoration, emergency control, congestion, load shedding and expansion planning.

### 4. Fault Diagnosis, Stability, and Reliability (tag `#faults-reliability`, 301 papers)
Graph models that detect, assess or predict faults, instability, contingencies and failures.
- Fault detection & localization (101): fault detection, classification and location, protection, islanding.
- Stability assessment (77): transient, voltage, frequency and small-signal stability.
- Security & contingency assessment (46): N-1 screening, risk and reliability evaluation.
- Cascading failures (43): cascades, failure propagation, vulnerability and blackout risk.
- Resilience & restoration (11): restoration, recovery and resilience decisions around extreme events.
- Other (19): equipment condition, event classification, power quality.

### 5. Cybersecurity (tag `#cybersecurity`, 104 papers)
Split by what the detector reads.
- False data injection (55): the attacker alters measurements or state data, and the detector reads power system data.
- Intrusion detection (28): the detector reads network traffic, logs or host events on the IT side.
- Other (14): attacks on the detectors, adversarial and backdoor robustness, privacy-preserving analysis, attack types left open.

### 6. Data Management (tag `#data-management`, 40 papers)
Data quality, knowledge graphs of grid data, digital twins, load disaggregation, synthetic data and data fusion.
- Missing data & imputation (9), Knowledge graphs (9), Digital twins (4), Generation (6, the graph model generates data or scenarios), Other (7).

### 7. Emerging Apps (tag `#emerging-apps`, 31 papers)
Applications beyond operation and analysis, such as markets, planning, asset management, carbon monitoring and smart grid communication.
- Communication networks (7), Other (22).

### 8. Foundational & Surveys (tags `#survey` 22, `#methodology` 16, `#datasets` 5)
Reviews, datasets and benchmarks, and methods papers where the architecture comes from power systems or shows a power application.

Note: the counts of Other are for papers with a single category tag. Papers with two category tags are listed in `papers.csv` with both tags.

## Columns of papers.csv
Key (internal Zotero key), Item Type, Publication Year, Author, Title, Publication Title, DOI, Url, Date, Manual Tags (category tags, separated by semicolons), Subcategory (separated by semicolons if a paper has two), Citations (OpenAlex count, empty if not found).

## Papers removed as out of scope

During curation we removed 49 papers after reading them. We do not publish the list. The reasons are counted here.

| Reason | Papers |
|---|---|
| Not about power systems (graph machine learning applied to another domain) | 22 |
| No graph machine learning (no learning on a graph, or the graph model is only mentioned) | 12 |
| Conceptual paper without experiments or data | 7 |
| Content could not be validated (unrelated reference lists, results from other fields, unfinished manuscript) | 6
| Duplicate (preprint of a published paper in the collection) | 2 |

We did not rank papers by venue, citation count or impact.
