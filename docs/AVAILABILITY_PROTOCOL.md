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
- `D3` the paper uses only public third-party data and names the source (for example IEEE test cases, ERCOT, NREL, PecanStreet, a named benchmark).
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
