import csv,os,re,json,collections,random
J=os.path.expanduser('~/git-overleaf/graph-ml-power-systems/revision/backend_scripts/')  # outputs read by refresh_review.py
MD=os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-markdown/')
EXP=os.path.expanduser('~/Library/Mobile Documents/com~apple~CloudDocs/RESEARCH/dracos-export/')
rows=list(csv.DictReader(open('/Users/gs8758/git-github/graph-ml-power-sys/DRACOS.csv',encoding='utf-8-sig')))
for r in rows: r['K']=list(r.values())[0]
P={}  # protocol JSON is not needed for the counts
CORE=re.compile(r'x^')
ALG=re.compile(r'x^')
BASED=re.compile(r'x^')
TITLE=re.compile(r'physics[- ]informed|\bPINN|physics[- ]guided|physics[- ]constrained|physics[- ]embedded|physics[- ]enhanced|physics[- ]regulari[sz]ed',re.I)
HEAD=re.compile(r'^(#{1,6})\s+(.*\S)\s*$')
def norm(h): return re.sub(r'^[\dIVXivx]+[\.\)]?\s*([\d\.]*\s*)?','',h.strip().strip('*_ ')).lower()
INTRO=re.compile(r'introduction|^(background|motivation|overview|preliminar)')
CONC=re.compile(r'conclusion|concluding|summary and (outlook|conclusion)|future (work|research|direction|perspective)|outlook|limitations and future|discussion and conclusion')
END=re.compile(r'^(references?|bibliography|literature cited|acknowledg|declaration|author contribution|credit|data availability|funding|appendix|conflict of interest|supplementary|biograph)')
GROUPS={
 'N-1': re.compile(r'\bN\s?[-\u2010\u2011\u2012\u2013\u2212]\s?1\b'),
 'contingency': re.compile(r'contingenc(?:y|ies)',re.I),
 'line outage': re.compile(r'line outages?',re.I),
 'topology change': re.compile(r'topolog(?:y|ical)[ -]changes?|changes? (?:in|of) (?:the )?(?:\w+ )?topolog',re.I),
 'switching': re.compile(r'switching',re.I),
 'reconfiguration': re.compile(r'reconfigur\w*',re.I)}
GROUPS.update({
  'rl_core': re.compile(r'(?i:reinforcement[- ]learning|q-learning|deep q[- ]network|actor[- ]critic|policy gradient)|\b(?:RL|DRL|MARL)\b'),
  'rl_alg': re.compile(r'\b(?:PPO|DDPG|SAC|TD3|A3C|DQN)\b'),
  'pinn_core': re.compile(r'(?i:physics[- ]informed|physics[- ]guided|physics[- ]constrained|physics[- ]embedded|physics[- ]enhanced|physics[- ]regulari[sz]ed)|\bPINNs?\b'),
  'pinn_aware': re.compile(r'(?i:physics[- ]aware)'),
  'pinn_based': re.compile(r'(?i:physics[- ]based)'),
  'pinn_hyb': re.compile(r'(?i:hybrid[- ](?:model|modeling|modelling|approach|framework|method|physics|data-driven|physics-data|physics-ml|ml-physics|learning)|grey[- ]box|gray[- ]box|model-based and data-driven|combines? physics-based|physics and data|data-driven and physics)'),
  'xai_core': re.compile(r'(?i:\b(?:explainable|explainability|interpretable|interpretability)|feature attribution|integrated gradients|shapley|layer-wise relevance propagation|saliency maps?|counterfactual explanations?|post[- ]hoc explanations?|self-explaining|ante[- ]hoc|model-agnostic explanations?|gnnexplainer|pgexplainer|subgraphx|graphlime|pgm-explainer|grad-?cam)|\b(?:XAI|SHAP|LIME|LRP)\b'),
  'xai_spec': re.compile(r'(?i:feature attribution|integrated gradients|shapley|layer-wise relevance propagation|saliency maps?|counterfactual explanations?|post[- ]hoc explanations?|gnnexplainer|pgexplainer|subgraphx|graphlime|pgm-explainer|grad-?cam)|\b(?:SHAP|LIME|LRP)\b')
})
REFH=re.compile(r'(?im)^#{1,6}\s*(\d+\.?\s*)?(references?|bibliography)\b.*$')
def whole(k):
    t=open(MD+k+'.md',errors='ignore').read()
    ms=list(REFH.finditer(t))
    if ms and ms[-1].start()>0.3*len(t): t=t[:ms[-1].start()]
    return '\n'.join(l for l in t.split('\n') if not l.lstrip().startswith('[figure]'))
res={}
for r in rows:
    k=r['K']; p=MD+k+'.md'
    if not os.path.exists(p): continue
    lines=open(p,errors='ignore').read().split('\n')
    heads=[(i,h.group(1),h.group(2)) for i,l in enumerate(lines) for h in [HEAD.match(l)] if h]
    nh=[(i,lvl,norm(t),t) for i,lvl,t in heads]
    intro=next((j for j,(i,lvl,n,t) in enumerate(nh) if INTRO.search(n) and len(n)<60),None)
    start=None
    if intro is not None:
        # main text starts at next heading of same or higher level number after intro (first section after intro)
        lvl0=nh[intro][1]
        nxt=next((j for j in range(intro+1,len(nh)) if len(nh[j][1])<=len(lvl0) and not END.search(nh[j][2]) ),None)
        start=nh[nxt][0] if nxt is not None else None
    stop=None
    if start is not None:
        for j,(i,lvl,n,t) in enumerate(nh):
            if i>start and (CONC.search(n) or END.search(n)) and len(n)<70: stop=i; break
    reliable = start is not None and stop is not None and (stop-start)>40
    if reliable: txt='\n'.join(l for l in lines[start:stop] if not l.lstrip().startswith('[figure]'))
    else: txt=''
    full='\n'.join(lines)
    secs=[t[:40] for i,l,n,t in nh if (start is None or i>=start) and (stop is None or i<stop) and len(l)<=2][:30]
    mc={g:len(p.findall(txt)) for g,p in GROUPS.items()}; wt=whole(k); wc={g:len(p.findall(wt)) for g,p in GROUPS.items()}
    res[k]=dict(year=r['Publication Year'],title=r['Title'][:90],tags=[x.strip() for x in r['Manual Tags'].split(';') if x.strip()],reliable=reliable,main=mc,whole=wc)
json.dump(res,open(J+'all_counts.json','w'))
print('done',len(res))
