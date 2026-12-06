These two scripts produced the Atlas files from our private Zotero library. They are kept for transparency.
`export_dracos.py` writes the webpage export and the figure data. `subcategory_figures_zotero.py` is the
Zotero version of `../make_figures.py`. They need a local Zotero API with the private library and hard-coded
paths, so they cannot run elsewhere. Use `../make_figures.py` with `data/gml4ps_atlas_papers.csv` instead.
