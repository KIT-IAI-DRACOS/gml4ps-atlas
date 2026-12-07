This website is a companion site to the article "Graph Machine Learning: An Opportunity for Power Systems" (in revision at Renewable and Sustainable Energy Reviews, no DOI yet).

The website is live at: https://kit-iai-dracos.github.io/gml4ps-atlas/.

## GML4PS Atlas: survey data

GML4PS Atlas (Graph Machine Learning for Power Systems) is the data release behind the companion article. It lists 1082 publications on graph machine learning in power systems with a category and subcategory for each paper. Version v1.0.0 has a search cutoff of 30 November 2026.

### Files

| File | Content |
|---|---|
| `data/gml4ps_atlas_papers.csv` and `.json` | The 1082 papers (metadata and our tags) |
| `data/CODEBOOK.md` | Definitions of the eight categories and the subcategories, and the counts of removed papers by reason |
| `data/explainability_usage_95.csv` | How 92 papers use the terms explainable and interpretable. The column In fig:xai_trend marks the 79 papers counted in the figure. |
| `scripts/make_figures.py` | Rebuilds the publication figures from the CSV file |
| `scripts/provenance/` | The Zotero-based scripts that produced the files (for transparency, they need our private library) |

### Data dictionary (`gml4ps_atlas_papers.csv`)

| Column | Meaning |
|---|---|
| Key | Internal identifier (Zotero key), stable within this release |
| Item Type | journalArticle, conferencePaper, preprint, bookSection, book or document |
| Publication Year, Date | Year and publication date as recorded by the publisher |
| Author, Title, Publication Title | Bibliographic metadata, authors separated by semicolons |
| DOI, Url | Persistent identifier (1014 papers) or link. Four papers have neither. |
| Manual Tags | Category tags, separated by semicolons. 58 papers carry two categories. |
| Subcategory | Subcategory labels, separated by semicolons |
| Citations | Citation count from OpenAlex at export time. Empty if OpenAlex has no match (78 papers). |
| Subcategory Tags | Machine-readable subcategory tags such as `#fc-load` |

Abstracts and full texts are not part of the release because of publisher copyright.

### How the data were built

We searched Scopus and the Scopus preprint search with `TITLE-ABS-KEY("Graph Neural Networks" AND ("Power Grid" OR "Power Systems"))` and added works known to the authors. We screened title, abstract and full text. A local language model proposed a category from the full text of nearly all papers. We reviewed every disagreement with our existing category before we fixed the final one. The explainability usage types were proposed by a language model, and the authors decided the three unclear cases.

### Use of AI tools

We used a local language model (KIT KI-Toolbox) and Claude (Anthropic) to propose categories and usage types, and to write the scripts and figure code. We checked the results. The code of the companion webpage was generated with Gemini (Google) and checked by the authors.

### Rebuild the figures

```bash
python3 scripts/make_figures.py --out figures     # needs a LaTeX installation with latexmk
python3 scripts/make_figures.py grid --no-compile # only write the TikZ file
```

### Citation

Please cite the Zenodo record of the version you use (DOI to be added after the first release) and the companion article, which is in revision at Renewable and Sustainable Energy Reviews (no DOI yet). The file `CITATION.cff` gives the citation.

### Licenses

Code: MIT, see `LICENSE`. Data in `data/`: CC BY 4.0, see `LICENSE-DATA.md`. Third-party files in `vendor/` and `fonts/`: see `THIRD_PARTY_LICENSES.md`.
