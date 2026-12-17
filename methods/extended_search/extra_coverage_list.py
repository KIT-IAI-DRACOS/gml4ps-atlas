"""Deduplicated list of the relevant extra-coverage papers (keyword extension + 595 + preprints) -> extra_coverage_list.csv. Rerun any time."""
import json,csv,re,os,collections,importlib.util,urllib.request
sp=importlib.util.spec_from_file_location('cs',os.path.expanduser('~/.claude/skills/gnn-review/protocol/coverage_screen.py')); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
norm=lambda s:re.sub(r'[^a-z0-9]','',(s or '').lower()); ndoi=lambda d:re.sub(r'v\d+$','',(d or '').strip().lower())
cu={x['EID']:x for x in json.load(open('backend_scripts/cov_union.json'))}
K={}; 
for l in open('coverage_screen.jsonl'):
    x=json.loads(l)
    if x['eid'] not in K or x['decision']!='error': K[x['eid']]=x
bad={r['eid'] for r in csv.DictReader(open('coverage_not_english.csv'))}
hold={'10.1109/iconstem65670.2025.11374756'}
items=[]
R5=list(csv.DictReader(open('coverage_595_report.csv'))); low={r['eid'] for r in csv.DictReader(open('coverage_595_lowconf_handoff.csv'))}
for r in R5:
    if r['handoff']=='1' or r['eid'] in low: items.append(dict(set='595',doi=r['doi'],title=r['title'],year=r['year'],category=r['category'],confidence=r['confidence'],eid=r['eid']))
rescue={'10.1016/j.ijepes.2024.110322'}
for e,x in K.items():
    if e in cu and e not in bad and not m.not_english(x['title'],x['doi'],cu[e].get('Source title')) and (x['decision']=='include' or x['doi'] in rescue):
        items.append(dict(set='keyword',doi=x['doi'],title=x['title'],year=x['year'],category=x.get('category',''),confidence=x.get('confidence',''),eid=e))
for r in csv.DictReader(open('coverage_preprints_report.csv')):
    if r['handoff']: items.append(dict(set='preprint',doi=r['doi'],title=r['title'],year=r['year'],category=r['category'],confidence=r['confidence'],eid=r['eid']))
sv=list(csv.DictReader(open(os.path.expanduser('~/git-github/graph-ml-power-sys/DRACOS.csv'),encoding='utf-8-sig')))
SD={ndoi(s['DOI']) for s in sv}-{''}; ST={norm(s['Title']) for s in sv}
out=[];seenD={};seenT={};drop=collections.Counter()
for x in items:
    d,t=ndoi(x['doi']),norm(x['title'])
    if d in hold: drop['hold']+=1; continue
    if d in SD or t in ST: drop['in survey']+=1; continue
    if (d and d in seenD) or t in seenT: drop['duplicate '+x['set']]+=1; continue
    if d: seenD[d]=1
    seenT[t]=1; out.append(x)
with open('extra_coverage_list.csv','w',newline='') as h: w=csv.DictWriter(h,['set','doi','title','year','category','confidence','eid']); w.writeheader(); w.writerows(out)
print('raw',len(items),collections.Counter(x['set'] for x in items),'dropped',dict(drop),'-> unique',len(out),collections.Counter(x['set'] for x in out))
print('keyword screen: to screen',len(set(cu)-bad),'screened',sum(1 for e in cu if e in K and K[e]['decision']!='error' and e not in bad),'errors left',sum(1 for e in cu if e in K and K[e]['decision']=='error' and e not in bad))
Z=[];s=0
while True:
    b=json.load(urllib.request.urlopen(f'http://localhost:23119/api/groups/5580131/collections/6M49H57C/items/top?limit=100&start={s}'))
    if not b: break
    Z+=b; s+=100
print('already in Zotero collection',len(Z),'without #extra-coverage',sum('#extra-coverage' not in [t['tag'] for t in z['data']['tags']] for z in Z),'with PDF',sum(bool((z.get('links') or {}).get('attachment')) for z in Z))
MD=os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-markdown/')
print('with md',sum(os.path.exists(MD+z['key']+'.md') for z in Z))
