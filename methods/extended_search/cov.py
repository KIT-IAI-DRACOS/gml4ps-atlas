import csv,json,re,collections,subprocess
J='/Users/gs8758/.claude/jobs/f4866005/tmp/'
fs=json.load(open(J+'cov_files.json'))
terms=['graph convolution','graph attention','graph neural network (GNN)','message passing neural','graph transformer','graph reinforcement learning','spatio-temporal graph','graph representation learning','distribution network','distribution grid/system','transmission network/grid/system','smart grid','electric grid/electrical network','microgrid','power network','power flow','energy system']
atl=json.loads(subprocess.run(['git','-C','/Users/gs8758/git-github/graph-ml-power-sys','show','origin/main:data/gml4ps_atlas_papers.json'],capture_output=True,text=True).stdout)
nt=lambda s:re.sub(r'[^a-z0-9]','',(s or '').lower())
nd=lambda s:(s or '').lower().strip().replace('https://doi.org/','')
AD={nd(p.get('DOI')) for p in atl if p.get('DOI')}; AT={nt(p['Title']) for p in atl}
def rows(f): return list(csv.DictReader(open(f,encoding='utf-8-sig')))
base=rows(fs[17]); BE={r['EID'] for r in base}
U={}; per=[]
for i,f in enumerate(fs[:17]):
  R=rows(f); inb=sum(r['EID'] in BE for r in R)
  for r in R:
    r['insurvey']=(nd(r['DOI']) in AD and nd(r['DOI'])!='') or nt(r['Title']) in AT
    U.setdefault(r['EID'],dict(r,lines=[]))['lines'].append(i+1)
  per.append((i+1,terms[i],len(R),inb,sum(r['insurvey'] for r in R)))
bi=sum(bool((nd(r['DOI']) in AD and nd(r['DOI'])) or nt(r['Title']) in AT) for r in base)
json.dump(list(U.values()),open(J+'cov_union.json','w'))
for p in per: print(p)
print('union',len(U),'in survey',sum(v['insurvey'] for v in U.values()),'| base',len(base),'base in survey',bi)
print('doc types',collections.Counter(v['Document Type'] for v in U.values()).most_common(8))
print('years',sorted(collections.Counter(v['Year'] for v in U.values()).items()))
