#!/usr/bin/env python3
"""Step 3 of the availability protocol: check every link by request. GitHub through the API (license, last push, file formats from the tree),
Zenodo and Hugging Face through their APIs, everything else by a plain request. Blocked links (403) are left for the Chrome check.
Usage: check_links.py EXTRACT.json CLASSIFIED.jsonl OUT.jsonl"""
import collections, json, re, subprocess, sys, urllib.request, urllib.error, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def norm(u): return u.replace("\\_", "_").replace("\xad", "").replace(" ", "").rstrip(".,;:)")
E = json.load(open(sys.argv[1])); C = [json.loads(l) for l in open(sys.argv[2]) if l.strip()]
urls = set()
for k, v in E.items():
    for u in v.get("urls", []): urls.add(norm(u["url"]))
for c in C:
    for f in ("code_url", "data_url", "weights_url"):
        if c.get(f) and re.match(r"https?://", c[f]): urls.add(norm(c[f].strip()))
FMT = {"csv": "csv", "tsv": "csv", "parquet": "parquet", "h5": "hdf5", "hdf5": "hdf5", "mat": "mat", "npz": "npz", "npy": "npy", "pkl": "pickle", "pickle": "pickle", "json": "json", "m": "matlab/matpower", "pt": "pytorch", "pth": "pytorch", "ckpt": "checkpoint", "safetensors": "safetensors", "onnx": "onnx", "ipynb": "notebook", "py": "python", "xlsx": "excel", "nc": "netcdf", "bin": "bin", "zip": "zip", "gz": "gz", "pdf": "pdf"}
UA = {"User-Agent": "Mozilla/5.0 (compatible; atlas-link-check)"}
def get(u, t=25):
    r = urllib.request.Request(u, headers=UA)
    return urllib.request.urlopen(r, timeout=t)
def gh(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=40)
    return (json.loads(p.stdout) if p.returncode == 0 and p.stdout.strip() else None), p.stderr
def exts(names):
    c = collections.Counter(FMT.get(n.rsplit(".", 1)[-1].lower()) for n in names if "." in n); c.pop(None, None); return dict(c.most_common(6))
def norm(u): return u.replace('\\_', '_').replace('\xad', '').replace('­', '').replace(' ', '').rstrip('.,;:)')
def owner_repos(o):
    d, _ = gh(f'users/{o}/repos?per_page=100')
    return [x['name'] for x in d] if isinstance(d, list) else []
def squash(x): return re.sub(r'[^a-z0-9]', '', x.lower())
def check(u0):
    u0 = norm(u0)
    u = u0 if re.match(r'https?://', u0, re.I) else 'https://' + u0
    res = {"url": u0}
    try:
        m = re.match(r"https?://(?:www\.)?github\.com/([^/\s#?]+)/([^/\s#?]+?)(?:\.git)?(?:[/#?].*)?$", u, re.I)
        if m:
            o, r = m.group(1), m.group(2); d, err = gh(f"repos/{o}/{r}")
            res["platform"] = "github"
            if not d:
                res["status"] = "404" if "Not Found" in err else "error"; res["note"] = err.strip()[:120]
                if res["status"] == "404":
                    cands = [n for n in owner_repos(o) if squash(n) == squash(r) or (len(squash(r)) > 6 and (squash(n).startswith(squash(r)) or squash(r).startswith(squash(n)) and len(squash(n)) > 6))]
                    if len(cands) == 1:
                        res["repaired"] = f"https://github.com/{o}/{cands[0]}"; sub = check(res["repaired"]); sub["url"] = u0; sub["repaired_from"] = u0; sub["repaired"] = res["repaired"]; return sub
                    if cands: res["note"] = "owner repos that look similar: " + ", ".join(cands[:4])
                return res
            res["status"] = "200"; res["license"] = (d.get("license") or {}).get("spdx_id") or ""; res["pushed"] = (d.get("pushed_at") or "")[:10]; res["size_kb"] = d.get("size"); res["archived"] = d.get("archived"); res["lang"] = d.get("language"); res["stars"] = d.get("stargazers_count")
            res["final"] = d.get("html_url")
            if d.get("size", 0) == 0: res["status"] = "empty"
            t, _ = gh(f"repos/{o}/{r}/git/trees/{d.get('default_branch','HEAD')}?recursive=1")
            if t and t.get("tree"):
                names = [x["path"] for x in t["tree"] if x["type"] == "blob"]; res["files"] = len(names); res["formats"] = exts(names)
                low = [n.lower() for n in names]; res["has_readme"] = any(n.startswith("readme") for n in low)
                res["weights_files"] = [n for n in names if re.search(r"\.(pt|pth|ckpt|safetensors|onnx|h5|pkl)$", n, re.I)][:5]
                res["data_files"] = len([n for n in names if re.search(r"\.(csv|mat|npz|npy|parquet|h5|hdf5|json|xlsx|nc)$", n, re.I)])
            rel, _ = gh(f"repos/{o}/{r}/releases?per_page=3")
            res["releases"] = len(rel) if isinstance(rel, list) else 0
            return res
        m = re.search(r"zenodo\.org/(?:records?|doi)/(?:10\.5281/zenodo\.)?(\d+)", u) or re.search(r"10\.5281/zenodo\.(\d+)", u)
        if m:
            res["platform"] = "zenodo"
            try:
                d = json.load(get(f"https://zenodo.org/api/records/{m.group(1)}"))
                res["status"] = "200"; res["license"] = (d.get("metadata", {}).get("license") or {}).get("id", ""); fs = d.get("files", []); res["files"] = len(fs)
                res["formats"] = exts([f["key"] for f in fs]); res["size_kb"] = sum(f.get("size", 0) for f in fs) // 1024; res["final"] = d.get("links", {}).get("self_html", "")
                res["weights_files"] = [f["key"] for f in fs if re.search(r"\.(pt|pth|ckpt|safetensors|onnx|h5|pkl)$", f["key"], re.I)][:5]
            except urllib.error.HTTPError as e: res["status"] = str(e.code)
            return res
        m = re.match(r"https?://huggingface\.co/((?:datasets|models|spaces)/)?([^/\s]+/[^/\s#?]+)", u)
        if m:
            kind = (m.group(1) or "models/").rstrip("/"); res["platform"] = "huggingface"
            try:
                d = json.load(get(f"https://huggingface.co/api/{kind}/{m.group(2)}"))
                res["status"] = "200"; names = [s["rfilename"] for s in d.get("siblings", [])]; res["files"] = len(names); res["formats"] = exts(names)
                res["license"] = next((t.split(":", 1)[1] for t in d.get("tags", []) if t.startswith("license:")), ""); res["hf_kind"] = kind
                res["weights_files"] = [n for n in names if re.search(r"\.(pt|pth|ckpt|safetensors|onnx|bin)$", n, re.I)][:5]
            except urllib.error.HTTPError as e: res["status"] = str(e.code)
            return res
        res["platform"] = urllib.parse.urlparse(u).netloc.replace("www.", "")
        with get(u) as r: res["status"] = str(r.status); res["final"] = r.geturl() if r.geturl() != u else ""
    except urllib.error.HTTPError as e: res["status"] = str(e.code)
    except Exception as e:
        res["status"] = "moved-domain" if re.search(r"nrel\.gov", u) else "error"; res["note"] = str(e)[:100]
    return res
if len(sys.argv) > 4: urls |= {norm(u) for u in json.load(open(sys.argv[4]))}
print(len(urls), "links", flush=True)
with ThreadPoolExecutor(6) as ex: R = list(ex.map(check, sorted(urls)))
Path(sys.argv[3]).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in R) + "\n")
print(collections.Counter(r.get("status") for r in R))
