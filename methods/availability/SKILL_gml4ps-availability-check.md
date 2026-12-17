---
name: gml4ps-availability-check
description: Reproduce, validate, improve or extend the GML4PS Atlas check of public code, data and trained models in papers on graph machine learning for power systems. Use it to check one paper, one Atlas entry or a list of papers with the same protocol and rules as the Atlas, and to send the result back in the Atlas format.
---

# GML4PS community verification

This skill applies the protocol and the rules of the GML4PS Atlas (https://kit-iai-dracos.github.io/gml4ps-atlas) to papers on graph machine learning for power systems. It finds the code, data and trained models that a paper releases or uses, checks whether they are publicly available, and sorts them into the Atlas categories.

## Principles

**Privacy and official channels**

1. Access papers only through official channels, such as open access, the publisher or your own library subscription, and never through unofficial copies.
2. Use only the repositories and data records that the authors published themselves.
3. Do not contact authors on behalf of the Atlas. If you need information from them, use the official channel of the resource, such as the issue tracker of their repository.
4. Do not collect or submit personal data, such as e-mail addresses, beyond the author names of the paper.

**Sustainability**

1. Check first whether the Atlas or an open issue already holds the result, and stop if it does. The Atlas repository (https://github.com/KIT-IAI-DRACOS/gml4ps-atlas, folder data/availability_llm) holds the page and one result file per checked paper. The issues are at https://github.com/KIT-IAI-DRACOS/gml4ps-atlas/issues.
2. Use the cheapest step that answers the question. Check links and file lists before you read a full text with a language model.
3. Prefer a local or open-weight language model.
4. Extract the text of a PDF with a dedicated text extraction or OCR tool, not with a language model.
5. Do not download datasets or models to check them. Read the file lists and descriptions that the repository provides.
6. Check each paper or entry once, and send the result only if it adds something new.

## Modes

1. **Reproduce.** Run the full protocol on one or more papers (DOI, arXiv ID or PDF). Compare your result with the Atlas entries of these papers and report every difference.
2. **Validate.** Check one existing Atlas entry (name and link). Open the link, check that the resource is still reachable and that its content and category still match the rules.
3. **Improve.** Propose a correction to an Atlas entry, such as a new or moved link, a new data release by the authors, another category or another exclusion reason. Give the evidence.
4. **Extend.** Add a paper or a resource that is not yet in the Atlas, checked with the same protocol and rules.

You may adapt this skill, for example to check further criteria such as licenses or documentation. If you change the rules or the procedure, describe the change in your submission, so that we can decide whether to adopt it for the Atlas.

## Protocol

Step 1. We convert the PDF of each of the 1067 papers to Markdown with the open-source tool Docling (version 2.154.0), including references and appendices, and decode formulas with its CodeFormulaV2 model.
Step 2. A local open-weight language model (GLM-5.3 on the KIT KI-Toolbox, deterministic decoding with temperature 0) reads each full text in one request with fixed instructions and returns every sentence on the availability of code, data or trained models verbatim, together with every resource the paper uses or releases, its type and its link.
Step 3. We compare every returned sentence character by character with the full text and flag sentences that do not occur in it.
Step 4. We normalize the links, repair links broken by the character recognition or moved by their providers, and merge resources that share a link or a name into one entry with all their source papers.
Step 5. A script requests every link and records whether it is reachable. For GitHub repositories, it reads the file tree and the README through the GitHub interface and marks code, data and trained models by file type.
Step 6. We open every link in a browser, check whether the resource is publicly available and what it contains, and record each decision with its reason and date.
Step 7. Fixed rules assign each resource to one or more categories (companion code, companion data, trained models, datasets or tools) or exclude it with exactly one reason. The rules are listed with each category below.

Steps 1 to 7 describe how the Atlas was built. You can run them with any agent and any language model. Name both in your submission.

When you run the protocol yourself:

- Use the full text of the paper including references and appendices. Quote availability sentences verbatim, without fixing OCR errors.
- For every resource, give its name, its type (code, data, weights, tool, context, testgrid) and its link exactly as the paper gives it ("" if none).
- Open every link. For a GitHub repository, read the file tree and the README and note which files are code, data or trained models.
- Record what you found and the date of the check.

## Rules

**Companion code**

1. Companion code is code that the authors release with their paper to reproduce its results, such as model, training and data-generation scripts in a public repository or archive.
2. Code is a tool instead of companion code if it is published as an installable package.
3. Reusable software that is released only as a repository therefore remains companion code. We recommend that authors publish reusable software as an installable package.

**Companion data**

4. Companion data is data that the authors release with their paper inside its code repository, in its supplement or through a share link, without its own dataset record.
5. Data that the authors release with its own dataset record, such as a DOI on Zenodo or Figshare, is a dataset even if it accompanies a single paper.

**Trained models**

6. A trained model is a set of learned parameters, such as a checkpoint or saved model file, that anyone can download and load without retraining.
7. Models trained only on non-power-system data, such as general machine-learning benchmarks, and data files that merely use a model file format are not trained models for this review.

**Datasets**

8. A dataset is power-system data that has its own published record, such as a DOI, the page of a specific dataset on a data portal or a benchmark release, and that anyone can download without a request form or a fee, although a free login is allowed.
9. A standard test network that only provides topology and parameters, such as an IEEE case, is excluded as a test network, but data generated on such a network, such as power-flow or stability samples, is a dataset.
10. Data that does not describe a power system, such as weather, traffic, maps, satellite images, IT-security traces or general machine-learning benchmarks, is excluded as not power-system data.
11. A dataset is GML-ready if it provides, in one download, the graph (nodes and edges) together with node or edge features for every sample, so that a graph model can be trained without building the graph from other sources.

**Tools**

12. A tool is power-system software that the papers use and that is published as an installable package or as a maintained program with its own documentation that is not the companion code of a single paper, such as a simulator, a power-flow solver or a grid library.
13. General software that is not specific to power systems and commercial software are excluded, even if the papers use them.
14. A tool is GML-ready if it exports grids directly as graph objects, such as NetworkX, PyTorch Geometric or DGL objects.

**Excluded**

15. These exclusion rules apply to every category. If several reasons apply, the first one in this list counts.
16. Software out of scope: general software that is not specific to power systems, and commercial software.
17. Not power-system data: weather, traffic, maps, satellite images, IT-security traces and general machine-learning benchmarks.
18. Test network only: a standard test case that provides only topology and parameters, without data generated on it.
19. Time series: data without a grid topology or measurement locations, which does not support spatio-temporal learning.
20. Not a dataset: article pages, documents, statistics pages, general portals and company pages without a specific dataset.
21. Not available: the paper gives no link, the link is dead or leads to an empty repository, or access requires a request, a registration approval or a fee.
22. Not reusable: the resource is available, but the documentation or files needed to reuse it are missing.

## Output

Return one JSON object per paper or entry, and a short justification in plain text for every decision that is not obvious.

```json
{
  "mode": "reproduce | validate | improve | extend",
  "paper": {"doi": "", "title": ""},
  "quotes": [{"text": "", "about": "code | data | weights | supplement", "status": "public link | on request | restricted | will be released | included in article/supplement | none stated", "url": ""}],
  "resources": [{
    "name": "",
    "link_in_paper": "",
    "link_checked": "",
    "reachable": true,
    "content": "what the link actually contains",
    "categories": ["companion code | companion data | trained models | dataset | tool"],
    "gml_ready": "ready | buildable | no | not applicable",
    "excluded_rule": null,
    "rules_applied": [1, 8],
    "checked_on": "YYYY-MM-DD",
    "justification": ""
  }],
  "differences_to_atlas": ""
}
```

Use `excluded_rule` (the rule number) instead of `categories` when the resource is excluded. Use the rule numbers from the list above.

## Send the result

Open an issue at https://github.com/KIT-IAI-DRACOS/gml4ps-atlas/issues with the title "Community verification: <resource or paper>" and paste the JSON and the justification. State which agent and model you used. The Atlas team reviews every submission before it changes the Atlas. The Atlas then marks the entry with "community verification" and the date.
