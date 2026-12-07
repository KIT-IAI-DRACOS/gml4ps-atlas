# Availability protocol: code, data and model weights

Written 2026-12-07, before the survey. It defines what we record for each of the papers in the Atlas and how we decide it.

## Question
For each paper: is there public code, public data and are there public model weights, where are they and in which format?

## Unit and scope
One row per paper of the Atlas (all categories, papers dated up to 2027). A paper can have several resources of one kind. The row holds the best one (see levels) and the others go into `all_links`.

## Levels
Code (what the paper's own method needs to run)
- `C3` public repository or archive link that answers (GitHub, GitLab, Zenodo, Hugging Face, Code Ocean, supplementary archive).
- `C2` link given but dead, empty or private.
- `C1` code only on request, in a supplement we cannot open, or "will be released".
- `C0` no statement.

Data
- `D4` the paper releases its own dataset and the link answers.
- `D3` the paper uses a public third-party dataset with a named source (for example ERCOT, NREL, PecanStreet, a named benchmark dataset).
- `D5` the paper only uses a standard test grid (IEEE bus systems, MATPOWER or pandapower cases, SimBench grids) and simulates the data itself. These give the topology and parameters, not a dataset, so they do not count as public data. Set from the source names by a rule, not by a second reading.
- `D2` link given but dead or empty.
- `D1` on request or restricted (utility data, NDA).
- `D0` no statement.

Weights
- `W1` trained weights or checkpoints are linked and the link answers. Otherwise `W0`.

## Sources of evidence (in this order)
1. Availability statements and the section "Data availability" or "Code availability" in the full text (`dracos-markdown/<KEY>.md`).
2. Every link to a code or data host in the text (host list in the script), with 200 characters of context.
3. Phrases such as "available at", "publicly available", "upon request", "will be released".
4. The Zotero record (URL field) and the metadata.

Reference lists are cut off first, so links to other people's code in the references do not count.

## Who decides
1. A script extracts links and statements (rules only, no judgment).
2. The local model (KIT `alias.medium-local`) reads the extracted evidence of one paper and returns the levels, the format guess and a quote. It never sees more than the evidence and the title.
3. Links are checked by request (GitHub API for repositories, plain requests for the rest). Blocked and unclear links are opened in Chrome.
4. An independent second reading: a different AI model (a Claude model, run as separate reviewers) reads the full text of a sample without seeing the first verdict, and the two are compared. The sample is every paper with a public code link, own dataset or weights (185 papers together with a random sample of 100 of the rest) and a further random sample of 60 papers that no rule was tuned on. Its decisions replace the first verdict for those papers. The error rate of the first reader is measured on the fresh sample. No paper is verified by a human yet.

## Format of a resource
Read from the repository tree (GitHub API) or the landing page: csv, parquet, hdf5/h5, mat, npz, pickle, json, matpower `.m`, pandapower, pypsa netcdf, PyG or DGL objects, pt/pth/ckpt/safetensors/onnx for weights, notebooks, docker. The platform is recorded too (GitHub, Zenodo, Hugging Face, figshare, own site).

## Link status
`200` answers, `404` dead, `403` blocked (Chrome check), `moved` (redirect, new URL recorded), `empty` (repo without files), `private`. Dead links are looked up in the Wayback Machine and at the repository owner.

## Output
`data/availability.csv`: Key, Title, Year, Category, code_level, code_url, data_level, data_url, weights_level, weights_url, formats, platforms, license, link_status, evidence, checked_by, all_links.
Unchecked fields stay empty and say `unchecked`. Nothing is guessed.

## Curated resources (datasets, benchmarks, toolkits): inclusion rule
The curated list of the Resources tab holds a resource only if all of the following hold. The rule was written on 2026-12-07 and replaces the first list of 25 entries, which had no rule.
1. It is a dataset, benchmark (data with tasks and metrics), data generator or simulation toolkit, or a set of trained models, introduced or maintained as a resource that others are meant to reuse for machine learning on power systems.
2. It is public: the link answers and anyone can download it (a login is fine, a request form or a fee is not). Resources with dead links go into a separate dead list.
3. It is about power systems and is usable as a graph: grid topology data, tasks on buses and lines, or spatial data on grid nodes. Building-level or EV data without a grid is out, unless the paper ties it to the grid.
4. It is not only a third-party source that papers reuse (ERCOT, NREL load data and similar). Those are listed as named data sources.
Candidates come from two searches: (a) the papers of the Atlas that release their own data or carry a dataset keyword in the title, and (b) a web search outside the library (Google, Google Scholar, Hugging Face, GitHub, Zenodo, arXiv) with at least these queries: power system graph neural network dataset, power grid benchmark machine learning, AC OPF dataset, power flow dataset, cascading failure dataset, synthetic grid generator, power grid simulation environment. Every candidate gets a verdict (include or exclude) with the reason, and the exclusions are kept in `data/resources_excluded.csv`.

How criterion 1 is read for papers of the Atlas: a release passes when the paper offers its data, generator or trained models as a contribution for others (abstract, contributions or highlights say so) or when the data sits in its own citable data archive (Zenodo, figshare, ORNL Constellation). A code repository that only holds what is needed to rerun the paper does not pass. The verdicts with quotes are in `data/resources_review_library.json` and `data/resources_discovery_external.json`, and the sources of the table values are in `data/resources_sources.json`.

## Types of resources (badges on the page and wording in the paper)
| Badge | Type | Definition | Test |
|---|---|---|---|
| D | Dataset | Downloadable data files to train or evaluate on, such as grids, scenarios, time series or waveforms | Can you open files that hold data? |
| B | Benchmark | A defined evaluation with tasks, splits, metrics and usually baselines, maybe with a leaderboard | Is there a protocol that makes results comparable? |
| G | Generator | Code that creates data or scenarios on demand | Can you produce new data with it? |
| T | Toolkit | Software to simulate or work with grids, including simulators, RL environments and libraries | Do you run it rather than read data from it? |
| C | Code | The repository of one paper that only reproduces its experiments | Is it the code of a single paper? |
| W | Weights | Trained model files | Can you load a checkpoint? |

A resource can have several badges. A benchmark that ships its data is D and B. A benchmark that uses data of others is B. An environment is T.

## Graph classes (column "Graph")
| Class | Meaning |
|---|---|
| ready for GNN | Graph-structured samples (node and edge features, edge index, PyG, DGL or NumPy graph arrays) or trained GNN checkpoints, usable without building anything |
| grid data | Grid data that can become a graph but has to be built (MATPOWER, OpenDSS, pandapower, csv or parquet tables) |
| other | Not graph: RL environments, plain time series, waveforms, locations |

A generator is ready for GNN only if it can output GNN-ready data (for example gridfm-datakit). All classes are audited once at the end of the review.
