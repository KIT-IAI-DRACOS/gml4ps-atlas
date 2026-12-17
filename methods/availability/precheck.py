#!/usr/bin/env python3
"""Automatic pre-check of every link on the page that has no human verdict yet.
Writes auto_checks.json {link_lower: "auto-check: ..."}; build.py shows it in the Availability column
(Martin's own verdicts in human_checks.json always win). GitHub links are checked through the GitHub API
(exists, empty, only a README). Links already auto-checked are skipped unless --all is given."""
import json, re, subprocess, sys, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = {k.lower() for k in json.load(open(HERE / 'human_checks.json'))}
A = json.load(open(HERE / 'auto_checks.json')) if (HERE / 'auto_checks.json').exists() else {}
t = (HERE / 'index.html').read_text()
t = t[:t.find('<h2 style="font-size:16px;margin-top:32px">Left out')]
links = sorted({m for m in re.findall(r"<td><a href='([^']+)'", t)})
todo = [u for u in links if u.lower() not in H and ('--all' in sys.argv or u.lower() not in A)]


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


def check(u): return u, (gh(u) or http(u))


with ThreadPoolExecutor(8) as ex:
    for u, v in ex.map(check, todo):
        A[u.lower()] = v
        print(v, '|', u, flush=True)
json.dump(A, open(HERE / 'auto_checks.json', 'w'), indent=1, ensure_ascii=False)
print(len(todo), 'links checked')
