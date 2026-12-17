#!/usr/bin/env python3
"""Review page for the link-by-link pass over the extra-coverage links (review_extra.json -> review_extra.html).
One row per unique link, ordered code, trained models, then data, problems first inside each group.
Martin's verdicts go into human_checks.json as before ({link: verdict}), rerun this script to refresh the page."""
import json, csv, html, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / 'review_extra.json'))
H = {k.lower(): v for k, v in json.load(open(HERE / 'human_checks.json')).items()}
P = {r['Key']: r for r in csv.DictReader(open(HERE.parent / 'gml4ps_atlas_papers.csv', encoding='utf-8-sig'))}
TITLE = {'code': 'Code', 'weights': 'Trained models', 'data': 'Data'}

links = {}
for x in R:
    e = links.setdefault((x['type'], x['link'].lower()), {**x, 'keys': []})
    e['keys'].append(x['key'])


def rank(e):
    a = e['auto']
    if e['flags']: return 0
    if re.search(r'not found|not reachable|empty|only a README', a): return 1
    if 'unclear' in a or 'arXiv' in a: return 2
    return 3


def paper(k):
    p = P.get(k, {})
    t = html.escape((p.get('Title') or k)[:90])
    doi = p.get('DOI') or ''
    href = f"https://doi.org/{doi}" if doi else (p.get('Url') or '')
    return f"<a href='{html.escape(href)}' title='{t}'>{k}</a>" if href else k


css = """body{font:14px/1.45 -apple-system,Helvetica,sans-serif;color:#222;margin:24px;max-width:1300px}
h1{font-size:20px}h2{font-size:16px;margin-top:28px}table{border-collapse:collapse;width:100%}
td,th{border-bottom:1px solid #ddd;padding:4px 6px;vertical-align:top;text-align:left}th{color:#555;font-weight:600}
td.n{color:#888;width:3em}td.l{word-break:break-all;max-width:420px}.f{color:#CC3311}.bad{color:#CC3311}
.unc{color:#EE7733}.ok{color:#009988}.h{color:#0077BB;font-weight:600}.mut{color:#888}"""
out = [f"<!doctype html><meta charset=utf-8><title>Link review: extra coverage</title><style>{css}</style>",
       "<h1>Link review: extra-coverage papers</h1>"]
n_all = len(links); n_h = sum(1 for e in links.values() if e['link'].lower() in H)
out.append(f"<p class=mut>{len(R)} links in {len({x['key'] for x in R})} papers, {n_all} unique links per type. "
           f"Reviewed: {n_h} of {n_all}. Order: code, trained models, data. Inside each group: flagged links first, "
           "then not found / not reachable, then unclear, then reachable. Verdicts go into human_checks.json.</p>")
i = 0
for t in ('code', 'weights', 'data'):
    es = sorted((e for (tt, _), e in links.items() if tt == t), key=lambda e: (rank(e), e['link'].lower()))
    out.append(f"<h2>{TITLE[t]} ({len(es)} links)</h2><table><tr><th>#</th><th>Link</th><th>Papers</th><th>Automatic check</th><th>Flags</th><th>Verdict (Martin)</th></tr>")
    for e in es:
        i += 1
        a = e['auto'].replace('auto-check: ', '')
        c = 'bad' if rank(e) == 1 else 'unc' if rank(e) == 2 else 'ok' if rank(e) == 3 else ''
        h = H.get(e['link'].lower(), '')
        shown = e['link'] if e['clean'] == e['link'] else f"{e['link']}<br><span class=mut>cleaned: {html.escape(e['clean'])}</span>"
        url = e['clean'] if re.match(r'https?://', e['clean']) else 'https://' + e['clean']
        out.append(f"<tr id=l{i}><td class=n>{i}</td><td class=l><a href='{html.escape(url)}' target=_blank>{shown}</a></td>"
                   f"<td>{', '.join(paper(k) for k in e['keys'])}</td><td class={c}>{html.escape(a)}</td>"
                   f"<td class=f>{html.escape('; '.join(e['flags']))}</td><td class=h>{html.escape(h)}</td></tr>")
    out.append("</table>")
(HERE / 'review_extra.html').write_text('\n'.join(out))
print(i, 'rows ->', HERE / 'review_extra.html')
