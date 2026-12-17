#!/usr/bin/env python3
"""Automatic link check for the extra-coverage papers (queue_extra.txt), same checks as precheck.py.
Takes every code, weights and data link in public_links of these papers, flags OCR artifacts and placeholders,
requests each link (GitHub through the GitHub API), stores the verdict in auto_checks.json (shared with build.py)
and writes review_extra.json, the ordered queue for the link-by-link review (code, weights, then data).
Links already auto-checked are skipped unless --all is given. Martin's verdicts (human_checks.json) always win."""
import json, re, subprocess, sys, html, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = {k.lower(): v for k, v in json.load(open(HERE / 'human_checks.json')).items()}
A = json.load(open(HERE / 'auto_checks.json')) if (HERE / 'auto_checks.json').exists() else {}
Q = [l.strip() for l in open(HERE / 'queue_extra.txt') if l.strip()]
ORDER = {'code': 0, 'weights': 1, 'data': 2}


def flags(u):
    """OCR artifacts and placeholders, found from the link text alone."""
    f = []
    if '\\' in u: f.append('OCR artifact: backslash')
    if '&amp;' in u or html.unescape(u) != u: f.append('OCR artifact: HTML entity')
    if re.search(r'\s', u): f.append('OCR artifact: whitespace')
    if re.search(r'[.,;:)\]]$', u): f.append('OCR artifact: trailing punctuation')
    if re.search(r'[-_]$', u): f.append('possibly cut at line break')
    if re.search(r'example\.(com|org)|your[-_]?(user|name|repo)|username|xxx+|<[^>]+>|\.\.\.|placeholder|anonymous\.4open|anonymized', u, re.I):
        f.append('placeholder or anonymized link')
    if re.search(r'arxiv\.org/(abs|pdf)/|doi\.org/10\.(1109|1016|1049|3390|1145|1007)/', u, re.I):
        f.append('link to a paper, not the resource')
    return f


def clean(u):
    return re.sub(r'\s+', '', html.unescape(u).replace('\\', '')).rstrip('.,;:)]')


def gh(u):
    m = re.match(r'https?://(?:www\.)?github\.com/([^/#?]+)/([^/#?]+)', u, re.I)
    if not m: return None
    repo = f"{m.group(1)}/{re.sub(r'\.git$', '', m.group(2))}"
    r = subprocess.run(['gh', 'api', f'repos/{repo}', '-q', '"\\(.size) \\(.pushed_at) \\(.full_name)"'], capture_output=True, text=True)
    if r.returncode: return 'auto-check: not found (GitHub 404)'
    size, pushed, full = r.stdout.strip().split(' ', 2)
    files = subprocess.run(['gh', 'api', f'repos/{full}/contents', '-q', '.[].name'], capture_output=True, text=True).stdout.split()
    moved = f'; repo is now {full}' if full.lower() != repo.lower() else ''
    if not files: return f'auto-check: empty repository{moved}'
    if [f.lower() for f in files] == ['readme.md']: return f'auto-check: only a README, no code or data{moved}'
    return f'auto-check: GitHub repo exists ({int(size)//1024} MB, {len(files)} entries, last push {pushed[:10]}){moved}'


def http(u):
    if re.search(r'arxiv\.org/(abs|pdf)/', u): return 'auto-check: link is a paper on arXiv, not the data itself'
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Macintosh)'})
        with urllib.request.urlopen(req, timeout=20) as r:
            ct = r.headers.get('Content-Type', '')
            return f'auto-check: reachable (HTTP {r.status}{", PDF" if "pdf" in ct else ""})'
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429): return f'auto-check: unclear, blocked for scripts (HTTP {e.code}), check in browser'
        if e.code in (404, 410): return f'auto-check: not found (HTTP {e.code})'
        return f'auto-check: unclear (HTTP {e.code})'
    except Exception as e:
        return f'auto-check: not reachable ({type(e).__name__})'


def check(u):
    c = clean(u)
    if not re.match(r'https?://', c): c = 'https://' + c.lstrip('/')
    return u, (gh(c) or http(c))


rows = []
for k in Q:
    p = HERE / f'r_{k}.json'
    if not p.exists(): continue
    r = json.load(open(p))
    for t in ('code', 'weights', 'data'):
        for u in r['public_links'].get(t, []):
            rows.append({'type': t, 'key': k, 'link': u, 'clean': clean(u), 'flags': flags(u)})

todo = sorted({x['link'] for x in rows if x['link'].lower() not in H and ('--all' in sys.argv or x['link'].lower() not in A)})
with ThreadPoolExecutor(8) as ex:
    for u, v in ex.map(check, todo):
        A[u.lower()] = v
        print(v, '|', u, flush=True)
json.dump(A, open(HERE / 'auto_checks.json', 'w'), indent=1, ensure_ascii=False)

for x in rows:
    x['auto'] = A.get(x['link'].lower(), '')
    x['human'] = H.get(x['link'].lower(), '')
rows.sort(key=lambda x: (ORDER[x['type']], x['link'].lower(), x['key']))
json.dump(rows, open(HERE / 'review_extra.json', 'w'), indent=1, ensure_ascii=False)
print(len(todo), 'links checked,', len(rows), 'rows in review_extra.json')
