#!/usr/bin/env python3
"""Applies the hand review of 2026-12-07 (rows 1 to 48 of the Resources review queue, see data/resources_review_log.csv) to
data/datasets_benchmarks.csv: names, types, links, licenses, years. The key is the name the row had before the review."""
import csv, datetime, json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; today = datetime.date.today().isoformat()
P = {  # old name (prefix) -> field changes
 "IEEE bus systems": dict(name="MATPOWER (power system simulation toolbox with case files)", type="toolkit"),
 "PowerGraph": dict(license_data="CC BY 4.0 (figshare record, version 5), 5.23 GB", doi_or_arxiv="10.6084/m9.figshare.22820534"),
 "SafePowerGraph": dict(type="benchmark + dataset", link="https://huggingface.co/datasets/LISTTT/NeurIPS_2025_BMDB_JOSN", code_link="https://github.com/LISTEnergyIntelligence/SafePowerGraph_Powergrid", weights_link="", license_data="Data MIT on the Hugging Face page, CC BY 4.0 in the GitHub README (unresolved). Code MIT", source_paper="Ma et al., Energy and AI 25 (2026) 100819, doi 10.1016/j.egyai.2026.100819; arXiv 2024 earlier version"),
 "SimBench": dict(link="https://simbench.de/en/download/datasets/", license_data="ODbL 1.0 (from the DaKS record, not reopened)", formats="csv, PowerFactory, INTEGRAL, SINCAL"),
 "ACTIVSg": dict(name="Texas A&M synthetic grid test cases (ACTIVSg and others)", license_data="Free for commercial or non-commercial use (statement on the case pages, no standard license). Cite the Texas A&M papers. Email form for download", tasks="Synthetic grids from 37 to 80,000 buses with dynamics models, time series and weather, in PowerWorld, PSS/E, PSLF, MATPOWER and OpenDSS formats"),
 "Grid2Op": dict(name="Grid2Op environments and L2RPN grids", link="https://github.com/Grid2op/grid2op", code_link="https://grid2op.readthedocs.io/en/latest/available_envs.html", license_data="Code MPL-2.0, data license not stated", tasks="15 environments of 5 to 118 substations with time series, attacks, redispatching and storage, downloaded on first use"),
 "RL2Grid": dict(license_data="Code MIT. The paper is CC BY 4.0"),
 "PF-delta": dict(license_data="Data CC BY 4.0 (Hugging Face card). Code MIT (GitHub README, not reopened)", tasks="859,800 solved power flow instances on 14, 30, 57, 118, 500 and 2000 bus grids with N, N-1 and N-2 contingencies"),
 "LIPS": dict(name="LIPS (Learning Industrial Physical Simulation benchmark suite)", type="benchmark", weights_link="", license_data="Code MPL-2.0. Hugging Face model card MIT, weights file not confirmed", source_paper="Leyli-Abadi et al., NeurIPS 2022, vol. 35, pp. 28095-28109"),
 "PowerFlowNet": dict(type="dataset + weights", link="https://surfdrive.surf.nl/files/index.php/s/Qw4RHLvI2RPBIBL", code_link="https://github.com/StavrosOrf/PoweFlowNet", weights_link="https://surfdrive.surf.nl/files/index.php/s/iunfVTGsABT5NaD", license_data="Code MIT, data license not stated", formats="npy (data), pt (models)", doi_or_arxiv="10.1016/j.ijepes.2024.110112"),
 "OPFData": dict(license_data="CC BY 4.0", tasks="AC OPF solutions for ten PGLib-OPF grids from 14 to 13,659 buses, standard and N-1, 2.61 TB"),
 "PGLearn": dict(name="PGLearn (OPF datasets and generator)", code_link="https://github.com/AI4OPT/PGLearn.jl", license_data="Data CC BY-SA 4.0 (28 of 30 sets), one MIT. Code MIT", tasks="30 datasets for 15 grids from 14 to 24,000 buses, Small to ExtraLarge, with N-1 versions, parquet", formats="parquet"),
 "ML-OPF-Bench": dict(license_data="Dataset MIT (Hugging Face). Code: no license stated"),
 "EPIGRIDS": dict(name="EPIGRIDS synthetic electric network models", link="https://zenodo.org/records/23814538", license_data="CC BY 4.0", tasks="Seven synthetic US transmission models from 250 to 78,484 buses in PowerWorld, MATPOWER and PSS/E formats, one 81 MB zip", year="2026"),
 "gridfm-datakit": dict(name="gridfm-datakit (PF and OPF data generator)", code_link="https://gridfm.github.io/gridfm-datakit/", license_data="Code Apache-2.0. License of generated data not stated"),
 "EvEMTBench": dict(license_data="Data CC BY 4.0. Code MIT", doi_or_arxiv="arXiv 2609.28149", tasks="EMT waveform data on four grids with 24 protection tasks and nine baselines. Loosely graph based (waveforms, global view)"),
 "PGLib-OPF": dict(name="PGLib-OPF (Power Grid Lib, AC OPF benchmark cases)", license_data="Creative Commons Attribution (version not stated)", tasks="MATPOWER format OPF cases in three groups (base, heavily loaded, small angle difference). Network cases only, source grids of OPFData and PGLearn"),
 "Dynamic stability datasets": dict(type="dataset", weights_link="", license_data="CC BY 4.0 (both Zenodo records)", tasks="10,000 grids with 20 nodes, 10,000 with 100 nodes and one Texas grid of 1,910 nodes with dynamic stability targets. Companion record 10.5281/zenodo.8205284 holds training runs (2.7 GB)"),
 "case60nordic": dict(license_data="Data CC BY 4.0 (Zenodo, Standard variant). Code license not stated"),
 "ENGAGE": dict(name="ENGAGE (generalization benchmark for GNN power flow on SimBench grids)", type="benchmark + generator + dataset", link="https://zenodo.org/records/15464235", code_link="https://gitlab.lrz.de/energy-management-technologies-public/engage", license_data="Data CC BY 4.0. Code license not stated", tasks="3,000 distribution grids (10 SimBench base grids with 300 variants each), 11.6 GB, PyG format", doi_or_arxiv="10.1145/3679240.3734610"),
 "Grid health index dataset": dict(name="Grid health index datasets and GAT models for IEEE 118-bus (OAJPE)", type="dataset + weights", license_data="Free use, cite the repository (README statement, no license file)", tasks="25,225 power flow snapshots, dynamic simulation time series and pre-trained GAT models, hosted in the GitHub repo AllDataset/"),
 "Extreme weather outage": dict(name="Synthetic distribution networks and weather data for outage prediction (GATRNN)", license_data="CC BY 4.0, 119.78 MB", tasks="Six synthetic urban distribution networks (NREL SHIFT, Orange County FL) with synthetic weather and real NOAA storm weather. No real outage records"),
 "GNN explanation study": dict(type="weights", link="https://doi.org/10.5281/zenodo.20128840", license_data="CC BY 4.0", tasks="open-models.zip, 32 MB. The data record holds only model input files (two HDF5 files)"),
 "Cyber-physical attack dataset": dict(name="Cyber-physical attack dataset on the IEEE 118-bus system (FDIA, FCIA, cyber-only)", type="dataset + generator", license_data="CC BY 4.0, 841 MB", formats="npz, ndjson, npy, csv"),
 "PPTopoGym": dict(license_data="Not stated in the README"),
 "HydraGNN_OPF_GFM_2026": dict(license_data="Not stated on the record. Download via Globus (ORNL Constellation), 20.33 TB"),
 "PSML": dict(year="2021", license_data="CC BY 4.0 per the README, which also says non-commercial research use (conflict)"),
 "OPF-Learn": dict(name="OPF-Learn (OPFLearn.jl) and OPFLearnData", link="https://data.openei.org/submissions/8232", code_link="https://github.com/NatLabRockies/OPFLearn.jl", license_data="Data CC BY 4.0 (OEDI). Code BSD-3-Clause", tasks="Julia generator of AC OPF datasets and 10,000 samples for each of five PGLib networks (5 to 118 buses)"),
 "PowerDiT": dict(name="PowerDiT dataset (processed PF and OPF graph data)", year="2026", license_data="MIT (dataset card)", tasks="Processed graph samples for 21 PGLib grids (3 to 793 buses) for PF and OPF, generated with gridfm-datakit, NumPy arrays"),
 "Gym-ANM": dict(year="2021", license_data="MIT"),
 "PowerGym": dict(year="2021", license_data="MIT"),
 "PowerGridworld": dict(year="2022", link="https://github.com/NatLabRockies/PowerGridworld", license_data="BSD-3-Clause"),
 "MAPDN": dict(name="MAPDN (multi-agent active voltage control environment and data)", type="toolkit + dataset", link="https://huggingface.co/datasets/hsvgbkhgbv/Multi-Agent-Power-Distribution-Networks", code_link="https://github.com/Future-Power-Networks/MAPDN", license_data="MIT (code)"),
 "RL-ADN": dict(type="toolkit + dataset"),
 "ding0": dict(license_data="AGPL-3.0 or later"),
 "pylovo": dict(license_data="Code MIT. Data files in the repo have separate licenses"),
 "bayesgrid": dict(license_data="Code MIT"),
 "SING": dict(link="https://github.com/NatLabRockies/SING", license_data="BSD 3-Clause"),
 "SMART-DS": dict(year="2020", license_data="CC BY 4.0"),
 "GridSFM": dict(name="GridSFM (grid foundation model, US grid dataset and pipeline)", type="weights + dataset + generator", link="https://huggingface.co/microsoft/GridSFM_Open", code_link="https://github.com/microsoft/GridSFM", other_links="https://huggingface.co/datasets/microsoft/GridSFM_US_power_grid", license_data="MIT", tasks="Heterogeneous GAT for AC-OPF (61 MB checkpoint), 48-state US grid models with AC and DC OPF results (240 MB), Julia scenario pipeline"),
 "gridfm-graphkit": dict(license_data="Apache-2.0"),
 "IEEE 39-bus transient": dict(year="2021", license_data="CC BY 4.0", tasks="9,360 simulated PMU-type signals on IEEE 39-bus for transient stability assessment, one 3.78 GB RAR"),
 "GridSTAGE": dict(license_data="Not stated (GitHub NOASSERTION)"),
 "DER-Fault": dict(license_data="CC BY 4.0"),
 "SoCal 28-Bus": dict(license_data="Data CC BY 4.0, code BSD-3-Clause. Sample open, full dataset (over 10 TB) needs registration", tasks="Real 28-bus California distribution grid: magnitudes 1 s, phasors 10 s, waveforms 2.5 kHz, time-varying topology"),
 "Self-supervised graph neural networks for full-scale tertiary": dict(name="EnerGNN (GNN library for energy networks)", type="toolkit", link="https://github.com/energnn/energnn", code_link="", license_data="MPL-2.0 (README silent)"),
}
rows = list(csv.DictReader(open(ROOT / "data/datasets_benchmarks.csv", encoding="utf-8-sig"))); cols = list(rows[0].keys())
for c in ("verified", "formats"):
    if c not in cols: cols.append(c)
hit = set()
for r in rows:
    for k, ch in P.items():
        if r["name"].startswith(k) and r.get("origin") != "library":
            r.update({a: b for a, b in ch.items() if a in cols or a == "other_links"}); r["verified"] = "by hand " + today; hit.add(k); break
    else:
        if r.get("origin") == "survey": r["verified"] = "link live via API " + today
        elif r.get("origin") == "library": r["verified"] = "API or browser " + today
miss = set(P) - hit
with open(ROOT / "data/datasets_benchmarks.csv", "w", newline="", encoding="utf-8-sig") as o:
    w = csv.DictWriter(o, fieldnames=cols, restval=""); w.writeheader(); w.writerows(rows)
print(len(hit), "patched,", len(miss), "not found:", sorted(miss))
