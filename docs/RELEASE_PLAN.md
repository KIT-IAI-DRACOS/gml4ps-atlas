# GML4PS Atlas release plan (draft)

## Cadence and versions

- Release the Atlas every month, with the data cutoff at the end of the month. The first release is v2026.12.
- Use calendar versions `vYYYY.MM`, for example `v2026.12`. The release title is "GML4PS Atlas, December 2026". A correction inside a month is `vYYYY.MM.1`. A change of categories or columns is announced in the changelog.
- Every release has its own version DOI on Zenodo. The concept DOI always points to the latest version. The webpage links the concept DOI for "latest" and shows the version DOI of the data it displays.

## Steps for one release

`python3 scripts/monthly_update.py` does steps 1 to 5 and the version line of step 5. Check `git diff`, then commit and push. Steps 6 and 7 stay with the maintainer.

1. Export the library to `data/gml4ps_atlas_papers.csv` and `.json` (script `scripts/provenance/export_dracos.py`, run by the maintainers).
2. Update `data/explainability_usage_*.csv` and `data/datasets_benchmarks.csv`, and write the counts of added and removed papers into `CHANGELOG.md`.
3. Write `data/VERSION.json` with version, release date, data cutoff, paper count and the SHA-256 of the CSV file.
4. Run `scripts/make_figures.py` and check that the figure manifest matches the CSV.
5. Update `CITATION.cff` (version, date-released) and `.zenodo.json`.
6. Tag `vX.Y.Z` and publish a GitHub release. The Zenodo integration archives the repository and mints the version DOI.
7. Add the new version DOI to `data/VERSION.json` and `CITATION.cff` in a small follow-up commit. A release cannot contain its own DOI, so the DOI always arrives one commit later. The Zenodo record is the authoritative source.

## What the webpage must show

- A "How to cite" box with two entries: the review article and the current Atlas version (number, release date, version DOI), each with ready BibTeX and a copy button. A third line gives the concept DOI for "latest".
- The data version in the header next to the paper count.
- Every number and figure on the page comes from the files of one release.

## Changes needed in `index.html`

1. Load the data from `data/gml4ps_atlas_papers.csv` instead of the root `DRACOS.csv`. Keep a single copy of the file. Point the CSV link at the data file and at the Zenodo record.
2. Read `data/VERSION.json` instead of `meta.json`. Show "Atlas v1.0.0, released 2026-12-XX" and the DOI in the header.
3. Fill the cite dialog from `VERSION.json`. The dialog currently has one hard-coded BibTeX entry for the article (arXiv 2608.16494). Add the Atlas entry, built from the version, date and DOI, and keep both entries in `data/` as `.bib` files so the dialog and README stay in sync.
4. Replace the static `<noscript>` table of about 1100 hard-coded rows (lines 135 to 1227) by a block that a build script fills between markers from the CSV. Today a data update that forgets this table leaves the fallback out of date.
5. Add a "Datasets" view that renders `data/datasets_benchmarks.csv` (name, tasks, license, link, checked or unchecked). The charts (Trends, Per year, Categories) and the map are already computed in the browser from the CSV, so they follow the data without changes. Make sure `edges.json` ships with the release too.
6. Remove hard-coded counts from text. `totalCount` is already computed from the CSV.

## Changes needed in `scripts/make_figures.py`

1. Read the cutoff year, version and date from `data/VERSION.json` instead of the default of 2026. Write a `figures/MANIFEST.json` with version, CSV checksum and per-figure counts, and put the version in a comment of every TikZ file.
2. Move the other paper figures into the script so that all of them come from the release CSV: publications per year, topic trends and the application overview. Today they come from the Zotero script `provenance/export_dracos.py`.
3. Keep the palette in a file under `data/` instead of inside the script.
4. Add a check that the totals of each figure equal the numbers in the CSV, and run it in a GitHub Action together with the validation of `CITATION.cff` and `.zenodo.json`.

## Open points

- Who is listed as creator in the Zenodo record and in `CITATION.cff` (all seven authors are listed as a draft).
- Copyright holder and grant information.
- Whether the monthly release is automated by a GitHub Action or done by hand.
