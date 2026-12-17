import json,glob,html,csv,re,sys
ATLAS='--atlas' in sys.argv
PUBLIC='--public' in sys.argv or ATLAS
from pathlib import Path
def cite(r):
    a=[x.strip() for x in r['Author'].split(';') if x.strip()]
    s=a[0].split(',')[0] if a else '?'
    s+=' et al.' if len(a)>2 else (' and '+a[1].split(',')[0] if len(a)==2 else '')
    return f"{s} ({r['Publication Year']})"
P={r['Key']:r for r in csv.DictReader(open(Path.home()/"git-github/graph-ml-power-sys/data/gml4ps_atlas_papers.csv",encoding='utf-8-sig'))}
def ref(k):
    r=P.get(k)
    if not r: return html.escape(k)
    u=('https://doi.org/'+r['DOI']) if r['DOI'] else r['Url']
    return f"<a href='{html.escape(u)}' title='{html.escape(r['Title'])}'>{html.escape(cite(r))}</a>" 
H={k.lower():v for k,v in json.load(open('human_checks.json')).items()} if Path('human_checks.json').exists() else {}
# same verdict for a link with or without trailing slash or .git (2026-12-16)
for _k,_v in list(H.items()):
    _b=re.sub(r'(\.git)?/*$','',_k)
    for _a in (_b,_b+'/',_b+'.git'): H.setdefault(_a,_v)
AUTO=json.load(open('auto_checks.json')) if Path('auto_checks.json').exists() else {}
res={}
LO={}
for f in sorted(glob.glob('r_*.json')):
    r=json.load(open(f))
    for x in r.get('resources',[]):
        if x['type'] in ('data','context') and re.search(r'(?i)\bcert\b.*insider|insider threat|\blanl\b.*cyber|bot-iot|phmsa|pipeline incident|\bisot\b|\bmaven\b|cic-d|cic-ids|hai security|himawari|satellite',x['name']):
            why='not power-system data (satellite)' if re.search(r'(?i)himawari|satellite',x['name']) else 'not power-system data (IT security)'
            LO.setdefault(x['name'].lower(),{'name':x['name'],'link':re.sub(r'\s+','',x['link']),'why':why,'papers':set()})['papers'].add(r['key'])
            continue
        if x['type']=='context' or (x['type']=='data' and re.search(r'(?i)weather|meteorolog|ccmp|wind speed data \(remote|traffic|pems|openstreetmap|road network|\bmaps?\b',x['name'])):
            m=re.search(r'(?i)weather|meteorolog|ccmp|wind speed data \(remote|traffic|pems|openstreetmap|road network|\bmaps?\b',x['name'])
            why='weather' if m and re.match(r'(?i)weather|meteorolog',m.group(0)) else 'traffic' if m and re.match(r'(?i)traffic|pems',m.group(0)) else 'map' if m else 'context'
            LO.setdefault(x['name'].lower(),{'name':x['name'],'link':re.sub(r'\s+','',x['link']),'why':why,'papers':set()})['papers'].add(r['key'])
            continue
        link=re.sub(r'\s+','',x['link']).replace('\\_','_').rstrip('/.,;)')
        if re.match(r'10\.\d{4,}/',link): link='https://doi.org/'+link
        if re.match(r'(?i)(www\.)?(github|gitlab)\.',link): link='https://'+link
        if re.match(r'(?i)arxiv:',link): link='https://arxiv.org/abs/'+link[6:]
        if re.match(r'(?i)simbench',x['name']): x=dict(x,type='data')
        if re.match(r'(?i)powergym',x['name']): x=dict(x,type='benchmark',name='PowerGym')
        if re.match(r'(?i)pglib',x['name']): x=dict(x,type='testgrid')
        if re.match(r'(?i)powerflownet',x['name']): link='https://github.com/StavrosOrf/PoweFlowNet'
        for pat,nn in [(r'(?i)matpower (module|toolkit)|pypower/matpower','MATPOWER'),(r'(?i)pypower module','PYPOWER'),(r'(?i)pandapower','pandapower'),(r'(?i)powermodels?(\.jl)?\b','PowerModels.jl'),(r'(?i)py[- ]?dss|dss-python','DSSPython'),(r'(?i)pvlib','pvlib'),(r'(?i)cascades','Cascades platform')]:
            if x['type']=='tool' and re.match(pat,x['name']): x=dict(x,name=nn)
        if re.match(r'(?i)pypsa-eur',x['name']): x=dict(x,type='tool',name='PyPSA-Eur')
        if re.search(r'(?i)gridsfm',x['name']) and 'huggingface.co/microsoft' in x['link'].lower(): x=dict(x,type='weights',name='Microsoft GridSFM (open weights)')
        if re.match(r'(?i)ps[ad]-bpa',x['name']): x=dict(x,type='tool',name='PSD-BPA')
        if re.match(r'(?i)eptool',x['name']): x=dict(x,type='tool',name='Power System Toolbox')
        if re.match(r'(?i)opflearn|opf-learn|nrel opf-learn',x['name']): x=dict(x,type='data',name='NREL Opf-learn AC OPF dataset')
        if re.match(r'(?i)openei residential',x['name']): x=dict(x,name='OpenEI residential electric load data')
        if re.search(r'(?i)ieee-123 fault dataset.*li et al',x['name']): x=dict(x,type='code',name='PPGN code (Li and Deka, LANL)',link='https://github.com/lanl/PPGN')
        if re.match(r'(?i)matpower (interior|mips)',x['name']): x=dict(x,type='tool',name='MATPOWER')
        if x['type']=='tool':
            base=re.sub(r'\(.*?\)','',x['name'].lower())
            base=re.sub(r'\b(?:v(?:ersion)?\s*)?r?\d[\w.]*\b','',base)
            base=re.sub(r'\b(?:toolbox|software|library|framework|digsilent|siemens)\b','',base)
            base=re.sub(r'[^a-z0-9+/ -]','',base).strip(' -/')
            key='tool:'+re.sub(r'\s+',' ',base)
            name=re.sub(r'\s+',' ',re.sub(r'\(.*?\)','',x['name'])).strip()
            name=re.sub(r'\s+(?:v(?:ersion)?\s*)?r?\d[\w.]*$','',name).strip()
        else:
            name=x['name']
            key='data:'+re.sub(r'[^a-z0-9]','',re.sub(r'\(.*?\)','',name.lower()).split(',')[0]) or link.lower()
            if re.search(r'(?i)wind integration national dataset|wind toolkit|wtk\b|nrel wrf wind',name): key,name='data:windtoolkit','NREL Wind Integration National Dataset (WIND) Toolkit'
            if re.match(r'(?i)nyiso',name): key,name='data:nyisoload','NYISO load data'
            for pat,k2 in [(r'(?i)^pjm.*load','data:pjmhistoricalmeteredloaddata'),(r'(?i)umass smart','data:umasssmartdataset'),(r'(?i)gefcom ?2012 load|2012 global energy forecasting','data:2012globalenergyforecastingcompetitionloaddata'),
                           (r'(?i)openei commercial and residential','data:openeisubmission153'),(r'(?i)nsrdb|national solar radiation','data:nsrdb'),(r'(?i)solar integration national dataset|\bsind\b','data:nrelsolarintegrationnationaldatasettoolkit'),
                           (r'(?i)reference energy disaggregation|\bredd\b','data:redd')]:
                if re.search(pat,name): key=k2
            for pat,k2,n2 in [(r'(?i)powergraph','data:powergraph','PowerGraph benchmark dataset'),(r'(?i)^ercot','data:ercotload','ERCOT load data and load profiles'),
                              (r'(?i)electricity ?load ?diagrams|\becl\b.*uci|uci electricity','data:ucield','UCI ElectricityLoadDiagrams20112014'),(r'(?i)sdwpf','data:sdwpf','SDWPF wind power dataset (Baidu KDD Cup 2022)'),
                              (r'(?i)doe-?417|oe-?417|electric disturbance events','data:doe417','DOE-417 electric emergency and disturbance reports'),(r'(?i)opfdata','data:opfdata','OPFData'),(r'(?i)^elia\b.*(solar|pv)','data:eliasolar','Elia solar PV power generation data')]:
                if re.search(pat,name): key,name=k2,n2
        if x['type']=='testgrid' or (x['type']=='data' and re.search(r'(?i)\bieee\b.*\b(bus|feeder|test)|\d+[- ]?bus\b|test (system|case|feeder|network)|\bpegase\b|\bcase\d+|\brts[- ]?(gmlc|96|79)?\b|new england|polish (system|grid)|activsg|synthetic (texas|grid) (model|case)',name) and not re.search(r'(?i)dataset|data set|scenario|sample|measurement|pmu|simulated|time series|profile|label|fdia|attack|contingenc',name)):
            LO.setdefault('grid:'+key,{'name':name,'link':link,'why':'only known test network topology','papers':set()})['papers'].add(r['key'])
            continue
        if x['type']=='data' and re.match(r'(?i)(proteins|mutag|enzymes|cora|citeseer|pubmed|qm9|zinc|tudataset|ogb|nci1|dd\b|imdb|reddit|collab)\b',name):
            LO.setdefault('ml:'+key,{'name':name,'link':link,'why':'not power-system data (ML benchmark)','papers':set()})['papers'].add(r['key'])
            continue
        if x['type']=='tool' and re.match(r'(?i)(keras|tensorflow|pytorch(?! geometric)|torch\b|python\b|anaconda|jupyter|numpy|pandas\b|scipy|matlab|cnn_graph|gephi|ibm ilog cplex|cplex|cuda|eclipse|google colab|colab|scikit|sklearn|lightgbm|xgboost)',name):
            LO.setdefault('gen:'+key,{'name':name,'link':link,'why':'obvious (general software)','papers':set()})['papers'].add(r['key'])
            continue
        if x['type']=='tool' and re.match(r'(?i)(ibm autoai|optuna|pox\b|scip|pyscipopt|statsmodels|ampl\b|appfl|appium|dgcnn|diffrax|ecole|flask|flax|flux\.jl|gaode|tencent maps|google maps|gat code|gdn code|gnnexplainer|haiku|jax|jaxline|jieba|jraph|jump\b|knitro|ltp\b|matplotlib|mit supercloud|mitmproxy|mldatasets|multivariatestats|mumps|nmap|numba|openai gym|gymnasium|opentsne|optax|pyod|suricata|transformers|hugging face|umap|captum|cicflowmeter|ctgan|deepwalk|easy-?torch|google coll?aboratory|hydra|mmd graph|mpt3|netcat|nltk|nvidia|pymoo|scapy|shap\b|simpy|tensorboard|torchinfo|torchmetric|tpbnn|transh|yalmip|afterimage|apache|baseline official|cora\b|deepar|deephyper|diffopt|flower\b|glpk|gnan\b|heterogeneous graph transformer|mamba|mlflow|nanogpt|nnv\b|ppo\b|resnet|seaborn|stable baselines|tianshou|vosviewer|examodels|fastdtw|madnlp|official |time-series-library|petsc|lime\b|qwen|llama|gpt-?\d|smote|ibm cplex|lj?n agent|physics model implementation|baseline)',name):
            LO.setdefault('gen:'+key,{'name':name,'link':link,'why':'general software (not power-specific)','papers':set()})['papers'].add(r['key'])
            continue
        if x['type']=='tool' and re.match(r'(?i)(opal-?rt|rt-?lab|typhoon hil|psasp|labview|rtds|tsat\b|simulink|digsilent|homer energy|dsp studio|signalvu|criepi|pscad)',name):
            LO.setdefault('com:'+key,{'name':name,'link':link,'why':'commercial software, no public download','papers':set()})['papers'].add(r['key'])
            continue
        if x['type']=='tool' and re.match(r'(?i)(pytorch geometric|pyg\b|deep graph library|dgl\b|stellargraph|ignnition|higher\b|libsvm|t-sne|tsne|mtgnn|textgcn|networkx|ipopt|gurobi|mosek|ite\b|hadoop|hbase|hanlp|mininet|spyder|stanford corenlp|corenlp|bert\b|django|glove|h5py|julia\b|mysql|neo4j|py2neo|spektral|torchvision|catboost|deepke|pycharm|differentialequations|pyomo|docker|elasticsearch|tcpdump|wireshark|tshark|conda\b|cvxpy|graphgym|ansys|plexim|wrf\b|evolvegcn|mathworks|ray\b|tune\b|graphmae|cma-es|proximal policy|canos)',name):
            LO.setdefault('gen:'+key,{'name':name,'link':link,'why':'general software (not power-specific)','papers':set()})['papers'].add(r['key'])
            continue
        e=res.setdefault(key,{'name':name,'type':set(),'link':link,'papers':set()})
        if len(name)<len(e['name']): e['name']=name
        if not e['link'] and link: e['link']=link
        e['type'].add(x['type']); e['papers'].add(r['key'])
# links we add ourselves when no paper gives one (marked in the Availability column)
CANON=json.load(open('canonical_links.json')) if Path('canonical_links.json').exists() else {}
for k,e in res.items():
    if not e['link'] and k in CANON:
        e['link']=CANON[k]; H.setdefault(CANON[k].lower(),'link added by us, not given in the papers'); e['lnote']='link added by us'
# links we correct (wrong in the paper, e.g. OCR errors): {"old link": ["new link", "reason"]}
FIX=json.load(open('link_fixes.json')) if Path('link_fixes.json').exists() else {}
_fn=lambda u:re.sub(r'(\.git)?/*$','',u.strip().lower())
FIXN={_fn(k):v for k,v in FIX.items()}
for k,e in res.items():
    f=FIX.get(e['link']) or FIXN.get(_fn(e['link']))
    if f:
        new,why=f; e['link']=new; H.setdefault(new.lower(),why)
        w=why.lower(); e['lnote']='link corrected (typo in the paper)' if ('ocr' in w or 'hyphen' in w or 'typo' in w) else ('link updated (page moved by its provider)' if re.search(r'moved|offline|nlr|renamed|new address|now at',w) else 'link added by us (the paper links an article or a general page)')
# rows that end up with the same link are one resource: merge them
byl={}
for k in list(res):
    e=res[k]; l=e['link'].lower().rstrip('/')
    if not l or l.startswith('nolink:'): continue
    if l in byl:
        t=res[byl[l]]; t['type']|=e['type']; t['papers']|=e['papers']
        if len(e['name'])<len(t['name']) and not e['type']<={'tool'}: t['name']=e['name']
        del res[k]
    else: byl[l]=k
for e in res.values():
    if len(e['type'])>1: e['type'].discard('tool')
# GitHub contents check (gh_classify.py): sets code/data/weights from the files when Martin has not decided
GHC=json.load(open('gh_classes.json')) if Path('gh_classes.json').exists() else {}
for k,e in res.items():
    l=e['link'].lower(); g=GHC.get(l)
    if not g or l in H or e['type']<={'tool'} or e['type']&{'testgrid','benchmark'}: continue
    if g['types']: e['type']=set(g['types'])
    AUTO[l]=g['note']
    if 'not found' in g['note'] or 'empty repository' in g['note'] or 'no code, data or models' in g['note']: H[l]='not found or empty (GitHub check): '+g['note'].split(': ',1)[1]
# extra types set by Martin (a resource can be both, e.g. tool + benchmark)
for k,e in res.items():
    if 'pik-icone/dynamic_stability_datasets_gnn_paper-companion' in e['link'].lower(): e['type']|={'code','data'}
    if 'shaohuiliu/gnn_opf_electricity_market' in e['link'].lower(): e['type']|={'code','data'}
    if 'tdfalc/mlopf.jl' in e['link'].lower(): e['type']={'code'}; e['name']='MLOPF.jl (own code release)'
    if 'hotnets/hot-nets' in e['link'].lower(): e['type']|={'code','data'}
    if 'nuist-cs/ms-stgnn' in e['link'].lower(): e['type']|={'code','data'}
    if 'cel-lab/net_ml' in e['link'].lower(): e['type']|={'code','data'}
    if 'stavrosorf/poweflownet' in e['link'].lower(): e['type']|={'code','weights','data'}; e['name']='PowerFlowNet (code, datasets, trained models)'
    if 'sekri0/stegnn' in e['link'].lower(): e['type']={'weights'}; e['name']='STEGNN trained models'
    if 'zenodo.8205284' in e['link'].lower() or 'records/8205284' in e['link'].lower(): e['type'].add('weights')
    if 'zenodo.10686691' in e['link'].lower() or 'records/10686691' in e['link'].lower(): e['type']={'data','weights'}; e['name']=('NetSciML paper companion (PIK)' if '10686691' in e['link'] else 'Fault-ride-through probability paper companion (PIK)')
    if 'zenodo.11193717' in e['link'].lower() or 'records/14505953' in e['link'].lower(): e['type']={'data','weights'}; e['name']=('NetSciML paper companion (PIK)' if '10686691' in e['link'] else 'Fault-ride-through probability paper companion (PIK)')
    if 'zenodo.20732390' in e['link'].lower() or 'records/20732390' in e['link'].lower(): e['type']={'code','weights'}; e['name']='Neural-Hawkes Graph (NHG) archive'
    if 'energy-management-technologies-public/engage' in e['link'].lower(): e['type']={'code','data'}
    if 'olcf/3239722' in e['link'].lower(): e['type']={'data'}; e['name']='HydraGNN OPF GFM 2026 dataset (ORNL OLCF)'
    if 'kimchangheon/pignn-attn-ls' in e['link'].lower(): e['type']={'code'}
    if 'cel-lab/multilayer_gnn' in e['link'].lower(): e['type']={'code'}
    if 'gnn_scuc' in e['link'].lower(): e['type']={'data'}
    if 'ucf-rises/gatrnn' in e['link'].lower(): e['type']={'code'}
    if 'tianxuhan/residential-load-forecasting' in e['link'].lower(): e['type']={'code','data'}
    if 'lirdon/eng2s' in e['link'].lower(): e['type']={'code','data'}
    if 'cel-lab/edgegnn' in e['link'].lower(): e['type']={'code'}
    if 'dsgvsd429/gnn' in e['link'].lower(): e['type']={'code','data'}
    if 'lanl-ansi/powermodelsgmd' in e['link'].lower(): e['type']={'tool'}; e['name']='PowerModelsGMD.jl'
    if 'bdonon/updating_case60nordic' in e['link'].lower(): e['type']={'code','data'}
    if 'mark-thu/load-point-forecast' in e['link'].lower(): e['type']={'code','data','weights'}
    if e['link'].lower().rstrip('/')=='https://github.com/grid2op/grid2op': e['type']={'tool'}
    if 'cnrc-naju/prediction-and-mitigation' in e['link'].lower(): e['type']={'code','weights'}
    if 'juiomshanti/wind_speed_forecasting' in e['link'].lower(): e['type']={'code','data'}
    if 'mshahidbhatti/streaming-ssl' in e['link'].lower(): e['type']={'code'}
    if 'energnn/energnn' in e['link'].lower(): e['type']={'tool'}
    if 'kazim01011/embedding-paper' in e['link'].lower(): e['type']={'code','data'}
    if 'timonoconrad/static-voltage-stability-ai' in e['link'].lower(): e['type']={'code','data'}
    if 'mercury0828/mg-stgnn-code' in e['link'].lower(): e['type']={'code'}; e['name']='MG-STGNN code'
    if 'pauloespinozaa/pf-gnn-paper' in e['link'].lower(): e['type']={'code','data'}
    if 'paper-companion_predicting-snbs-landscapes' in e['link'].lower(): e['type']={'code'}
    if 'joshem163/power-grid' in e['link'].lower(): e['type']={'code','data'}
    if 'timonoconrad/loadflow-ai' in e['link'].lower(): e['type']={'code','weights'}
    if 'l2rpn_nips_2020_a_ppo' in e['link'].lower(): e['type']={'code','weights'}
    if 'kit-iai-dracos/l2rpngraphreprcomparison' in e['link'].lower(): e['type']={'code','data'}
    if 'atumlin/gnnv-saiv26' in e['link'].lower(): e['type']={'code'}
    if 'faultridethroughprobabilityml' in e['link'].lower(): e['type']={'code'}
    if 'zebrother666/fae-bstgnn' in e['link'].lower(): e['type']={'code'}
    if 'jerryao/dynec' in e['link'].lower(): e['type']={'code','data'}
    if 'yangtianfang2002/cgforecast' in e['link'].lower(): e['type']={'code','weights'}
    if 'guldek1987/hybrid-bayesian-grid-risk' in e['link'].lower(): e['type']={'code'}
    if 'kit-iai/allocategnn' in e['link'].lower(): e['type']={'code'}
    if 'justinzzcj/stca-llm' in e['link'].lower(): e['type']={'code','data'}
    if 'gridmod/rts-gmlc' in e['link'].lower(): e['type']={'code','data'}
    if 'cra2ydavid/powerformer' in e['link'].lower(): e['type']={'code'}
    if 'kkhhd00/tgcngrl4uc' in e['link'].lower(): e['type']={'code','weights'}
    if 'asayghe1/gridfm' in e['link'].lower(): e['type']={'code'}; e['name']='GridFM code'
    if '111lzy/mpnn' in e['link'].lower(): e['type']={'code'}; e['name']='MPNN code (microgrid transient stability)'
    if 'matthijsdej/gnn_pn_imitation_learning' in e['link'].lower(): e['type']={'code'}
    if 'yupingeng-pi/rhpt-gnn' in e['link'].lower() or 'jyzhu03/nsgnn' in e['link'].lower(): e['type']={'code'}
    if 'pasplett/flowgnn' in e['link'].lower(): e['type']={'code'}
    if 'cshjin/swmp_ml' in e['link'].lower(): e['type']={'code','data'}
    if 'xtlg/graph-convolutional-networks-with-mask' in e['link'].lower(): e['type']={'code','data'}
    if 'bdonon/graphneuralsolver' in e['link'].lower(): e['type']={'code'}; e['papers']|={'F8QLZYGZ','268T28CC'}; e['name']='GraphNeuralSolver (Donon et al.)'
    if 'luap-pik/tree-node-classification' in e['link'].lower(): e['type']={'code'}
    if 'jeslago/epftoolbox' in e['link'].lower(): e['type'].add('benchmark'); e['name']='epftoolbox (Lago et al., EPF benchmark and library)'
# types from the link-by-link review of the extra coverage (Martin, 2026-12-16): {normalized link: [types]}
LT=json.load(open('link_types.json')) if Path('link_types.json').exists() else {}
for e in res.values():
    t=LT.get(re.sub(r'(\.git)?/*$','',e['link'].strip().lower()))
    if t: e['type']=set(t)
# data, code or weights without any online link go to "Left out" (Martin, 2026-12-10)
for k in [k for k,e in res.items() if not e['link'] and not e['type']<={'tool'}]:
    e=res.pop(k); LO['nolink:'+k]={'name':e['name'],'link':'','why':'no public link (not available online)','papers':e['papers']}
# decisions by name where the paper only links its own DOI, which other entries share (Martin, 2026-12-10)
NAMEX={'esrdc notional four zone mvdc shipboard power system model':'not found: the paper links only its own DOI, no public download of the ESRDC model found (checked by Martin, 2026-12-10)',
 'freitas and coelho ggnn code':'not found: the paper links only its own DOI, no code link (checked by Martin, 2026-12-10)',
 'freitas & coelho ggnn baseline code and dataset':'not found: the paper links only its own DOI, no code link (checked by Martin, 2026-12-10)',
 'oracle cascading failure simulator':'not found: the paper links only its own DOI, no simulator link (checked by Martin, 2026-12-10)',
 'past':'not found: only mentioned by name ("PAST simulation platform"), no link or description (checked by Martin, 2026-12-10)',
 'deep statistical solver official implementation':'not found: the paper links only an arXiv article, no code link (checked by Martin, 2026-12-10)',
 'gcrdd':'not found: the paper links only its own DOI, no code link (checked by Martin, 2026-12-10)'}
for k in [k for k,e in res.items() if html.unescape(e['name']).lower() in NAMEX]:
    e=res.pop(k); LO['nx:'+k]={'name':e['name'],'link':e['link'],'why':NAMEX[html.unescape(e['name']).lower()],'papers':e['papers']}
for e in res.values():
    if html.unescape(e['name']).lower()=='synthetic power grid framework':
        e['link']='https://github.com/PIK-ICoNe/SyntheticPowerGrids.jl'; e['lnote']='link added by us'; e['type']={'code'}; e['name']='SyntheticPowerGrids.jl'
        H.setdefault(e['link'].lower(),'available, companion code of Büttner et al. (2023), not a registered package; the paper links only the framework article, link added by us (checked by Martin, 2026-12-10)')
    if html.unescape(e['name']).lower()=='safepowergraph':
        e['link']='https://github.com/LISTEnergyIntelligence/SafePowerGraph'; e['lnote']='link added by us'; e['type']={'tool'}
        H.setdefault(e['link'].lower(),'available, tool: safety-aware evaluation framework for GNNs on power grids (PyTorch Geometric); the paper links only its own DOI, link added by us (checked by Martin, 2026-12-10)')
# resources whose link cannot be found go to "Left out" (Martin, 2026-12-09)
for k in [k for k,e in res.items() if re.match(r'(?i)not found|not reachable|link dead|empty|left out',H.get(e['link'].lower(),''))]:
    e=res.pop(k); LO[k]={'name':e['name'],'link':e['link'],'why':H[e['link'].lower()],'papers':e['papers']}
# software the papers use that is irrelevant for the review: too general or commercial (Martin, 2026-12-10)
IRR=json.load(open('irrelevant.json')) if Path('irrelevant.json').exists() else {}
IR={}
for k in [k for k,e in res.items() if e['type']<={'tool'} and html.unescape(e['name']).lower() in IRR]:
    e=res.pop(k); IR[k]={'name':e['name'],'link':e['link'],'why':IRR[html.unescape(e['name']).lower()],'papers':e['papers']}
# every left-out entry gets exactly one of the left-out rules (Martin, 2026-12-10)
def locat(w):
    w=w.lower(); gone=bool(re.match(r'(left out: )?(not found|not reachable|empty|link dead)',w))
    # explicit rule in the verdict (link review 2026-12-16): "left out: <rule>, ..."
    m=re.match(r'left out: (software out of scope|not power-system data|test network only|time series|not a dataset|not available|not reusable)\b',w)
    if m: return m.group(1)[0].upper()+m.group(1)[1:]
    if re.search(r'software|company page|chinese bpa version',w): return 'Software out of scope'
    if re.search(r'context|weather|traffic|\bmap\b|it-security|it security|satellite|ml benchmark|biomedical|population|economic|census|airport|autonomous-system|appliance|natural gas|carbon emission|ics security|power iot|not power-system',w): return 'Not power-system data'
    if re.search(r'test network topology|4-node star',w): return 'Test network only'
    if not gone and re.search(r'portal|pdf|statistics|notice|project page|company|homepage|faq|blog|general term|collective mention|network repository|only current average',w): return 'Not a dataset'
    if gone: return 'Not available'
    if re.search(r'low quality|not reusable|removed after manual|almost (no|empty)|undocumented|only visualization',w): return 'Not reusable'
    return 'Not available'
for k in list(LO):
    LO[k]['cat']=locat(LO[k]['why'])
    if LO[k]['cat']=='Software out of scope': IR['lo:'+k]=LO.pop(k)
LOC={}
for e in LO.values(): LOC[e['cat']]=LOC.get(e['cat'],0)+1
import datetime
A=json.load(open('added.json')) if Path('added.json').exists() else {}
now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
for k in res: A.setdefault(k,now)
json.dump(A,open('added.json','w'),indent=1)
for k,e in res.items(): e['added']=A[k]
def pyr(k):
    y=P.get(k,{}).get('Publication Year','')
    return int(y) if str(y).isdigit() else 9999
def yr(e): return min((pyr(k) for k in e['papers']),default=9999)
def newest(e): return max((pyr(k) for k in e['papers'] if pyr(k)!=9999),default=0)
def popkey(e): return (-len(e['papers']),-newest(e),e['name'].lower())
TYPENAME={'code':'companion code','companion data':'companion data','weights':'trained models','data':'dataset','benchmark':'dataset','tool':'tool','time series':'time series'}
def cleanname(n):
    n=html.unescape(n)
    n=re.sub(r"\s*\((?:GitHub[^)]*|paper's own code[^)]*|own code[^)]*|paper's code[^)]*|code[^)]*|own code release|GitHub scripts|implementation code)\)\s*$",'',n)
    n=re.sub(r'\s+(GitHub repository|code repository|source code|code)$','',n)
    return n.strip() or html.unescape(n)
ACCEPTED={'grid2op / rl2grid','power grid model','powersas.m','shift: simple synthetic distribution feeder generation tool','unitcommitment.jl'}
def note(e):
    v=H.get(e['link'].lower(),AUTO.get(e['link'].lower(),'')) if e['link'] else ''
    if not e['link'] and html.unescape(e['name']).lower() in ACCEPTED: v='available, well-known power-system tool, the papers give no link (accepted by Martin, 2026-12-10)'
    checked=bool(re.search(r'checked by Martin|accepted by Martin',v))
    v=re.sub(r';\s*(checked|accepted) by Martin[^)]*\)',')',v)
    v=re.sub(r'\s*\((checked|accepted) by Martin[^)]*\)','',v)
    v=re.sub(r'\s*[;,]?\s*(checked|accepted) by Martin.*$','',v).strip().rstrip(';,')
    v=re.sub(r'^auto-check:\s*','automatic check: ',v)
    m=re.match(r'(available|not found|not reachable)\b[,;:]?\s*(.*)',v,re.S)
    st,rest=(m.group(1),m.group(2)) if m else ('',v)
    if rest: rest=rest[0].upper()+rest[1:]
    return checked,st,rest
def showname(e):
    n=cleanname(e['name'])
    if re.match(r"(?i)(paper|source code|companion code|github data supplement|authors'|zenodo archive|zenodo dataset|supplementary|trained gnn models)\b",n) and e['link']:
        slug=[p for p in re.sub(r'(/tree/.*|\.git)$','',e['link']).rstrip('/').split('/') if p][-1]
        n=slug if 'zenodo' not in e['link'] and 'doi.org' not in e['link'] else n
    return n
GML=json.load(open('gml.json')) if Path('gml.json').exists() else {}
def row(e,sec=''):
    checked,st,rest=note(e)
    if PUBLIC: st,rest=('initial check, 10 Dec 2026',e.get('lnote',''))
    g=GML.get(e['link'].lower().rstrip('/')) if sec in ('Datasets','Tools') else None
    gtag={'ready':"",'buildable':"<span class=gb>graph can be built</span>"}.get(g,"<span class=gu>GML: unclear</span>" if sec=='Datasets' else '')
    SECT_T={'Companion code':'companion code','Companion data':'companion data','Trained models':'trained models','Datasets':'dataset','Tools':'tool','Excluded: time series':'time series'}
    other=sorted({TYPENAME.get(t,t) for t in e['type']}-{SECT_T.get(sec,'')})
    link=("<a href='"+html.escape(e['link'])+"'>"+html.escape(re.sub(r'^https?://(www\.)?','',e['link']))+'</a>') if e['link'] else '<span style=color:#999>no link</span>'
    src=ref(next(iter(e['papers']))) if len(e['papers'])==1 else '<details><summary>'+str(len(e['papers']))+' papers</summary>'+'<br>'.join(ref(k) for k in sorted(e['papers'],key=pyr))+'</details>'
    if ATLAS:
        link=link.replace("<a href=","<a title='"+html.escape(e['link'])+"' href=",1)
        return f"<tr{' class=gmlr' if g=='ready' else ''}><td class=nm>{html.escape(showname(e))} {gtag}"+(f"<div class=also>also: {', '.join(other)}</div>" if other else '')+f"</td><td class=lk>{link}"+(f"<div class=nt>{html.escape(rest)}</div>" if rest else '')+f"</td><td class=sp>{src}</td></tr>"
    badge='' if PUBLIC else ("<span class=ok title='checked manually, 2026-12'>&#10003;</span>" if checked else "<span class=au title='automatic check only'>auto</span>")
    return (f"<tr{' class=gmlr' if g=='ready' else ''}><td class=nm>{html.escape(showname(e))} {gtag}"+(f"<div class=also>also: {', '.join(other)}</div>" if other else '')+f"</td><td class=lk>{link}</td><td class=sp>{src}</td><td class=av>{badge} {html.escape(st)}"+(f"<div class=nt>{html.escape(rest)}</div>" if rest else '')+"</td></tr>")
# time-series datasets get their own section (Martin, 2026-12-10)
TS={u.lower().rstrip('/') for u in json.load(open('timeseries.json'))} if Path('timeseries.json').exists() else set()
for e in res.values():
    l=e['link'].lower().rstrip('/')
    if e['type']&{'data','benchmark'} and (l in TS or 'time series' in H.get(e['link'].lower(),'')): e['type']=(e['type']-{'data','benchmark'})|{'time series'}
# datasets vs companion data (Martin, 2026-12-10): data inside a paper's code repository, supplement or share link is companion data;
# data with its own dataset record (DOI, data portal, benchmark) is a dataset
DK=json.load(open('data_kind.json')) if Path('data_kind.json').exists() else {}
for e in res.values():
    if 'data' not in e['type']: continue
    l=e['link'].lower().rstrip('/'); k=DK.get(l)
    if not k: k='companion' if re.search(r'//(www\.)?(github\.com|gitlab\.|bit\.ly)|10\.1016/j\.apenergy',l) or re.search(r'(?i)supplementary',e['name']) else 'dataset'
    if k=='companion': e['type']=(e['type']-{'data'})|{'companion data'}
SECT=[('Companion code','code released with a paper to reproduce its results',lambda t:'code' in t,'Released with the papers'),('Companion data','data released with a paper, inside its code repository or supplement',lambda t:'companion data' in t,'Released with the papers'),('Trained models','trained models and checkpoints',lambda t:'weights' in t,'Released with the papers'),('Datasets','standalone datasets, benchmarks and data portals',lambda t:bool(t&{'data','benchmark'}),'Used by the papers'),('Tools','reusable power-system software (libraries, simulators, frameworks)',lambda t:'tool' in t,'Used by the papers'),('Excluded: time series','data without a grid topology or measurement locations',lambda t:'time series' in t,'Excluded')]
def table(sel):
    es=sorted([e for e in res.values() if sel(e['type'])],key=popkey)
    return len(es),es
RN=[0]
rows=''; NAV=[]
TH="<table class=res><colgroup><col style='width:28%'><col style='width:30%'><col style='width:16%'><col style='width:26%'></colgroup><tr><th>Name</th><th>Link</th><th>Mentioned in</th><th>"+('Note' if PUBLIC else 'Availability')+"</th></tr>"
if ATLAS: TH="<table class=res><colgroup><col style='width:36%'><col style='width:44%'><col style='width:20%'></colgroup><tr><th>Name</th><th>Link</th><th>Mentioned in</th></tr>"
for title,desc,sel,grp in SECT:
    k,es=table(sel)
    sid=re.sub(r'\W+','-',title.lower()); NAV.append((sid,title.replace('Excluded: ','').capitalize() if title.startswith('Excluded') else title,k,grp,False))
    rows+=f"<h2 id='{sid}' style='font-size:17px;margin-top:28px'>{title} ({k})</h2>"
    if title in ('Datasets','Tools'):
        gr=[e for e in es if GML.get(e['link'].lower().rstrip('/'))=='ready']; ot=[e for e in es if e not in gr]
        NAV.append((sid+'-gml','GML-ready',len(gr),grp,True))
        rows+=f"<h3 id='{sid}-gml' class=gmlh>GML-ready ({len(gr)})</h3>"+TH+''.join(row(e,title) for e in gr)+"</table>"
        rows+=f"<h3 style='font-size:14px;margin:18px 0 4px;color:#555'>Other {title.lower()} ({len(ot)})</h3>"+TH+''.join(row(e,title) for e in ot)+"</table>"
    else:
        rows+=(TH+''.join(row(e,title) for e in es)+"</table>") if k else "<p style='color:#999'>none yet</p>"
n=len(glob.glob('r_*.json'))
ST={'papers':n,'raw_resources':sum(len(json.load(open(f)).get('resources',[])) for f in glob.glob('r_*.json')),
 'papers_with_quote':sum(1 for f in glob.glob('r_*.json') if json.load(open(f)).get('quotes')),
 'papers_with_resource':sum(1 for f in glob.glob('r_*.json') if json.load(open(f)).get('resources')),
 'entries_total':len(res)+len(IR)+len(LO),'included':len(res),'excluded_software':len(IR),'excluded_other':len(LO),'excluded_other_by_rule':LOC,
 'excluded_software_by_reason':{w:sum(1 for e in IR.values() if e['why']==w) for w in set(e['why'] for e in IR.values())},
 'sections':{t:sum(1 for e in res.values() if f(e['type'])) for t,d,f,g in SECT},
 'papers_per_section':{t:len(set(k for e in res.values() if f(e['type']) for k in e['papers'])) for t,d,f,g in SECT},
 'papers_any_released':len(set(k for e in res.values() if e['type']&{'code','companion data','weights'} for k in e['papers'])),
 'gml_ready':{t:sum(1 for e in res.values() if f(e['type']) and GML.get(e['link'].lower().rstrip('/'))=='ready') for t,d,f,g in SECT if t in ('Datasets','Tools')},
 'gml_ready_papers':{t:len(set(k for e in res.values() if f(e['type']) and GML.get(e['link'].lower().rstrip('/'))=='ready' for k in e['papers'])) for t,d,f,g in SECT if t in ('Datasets','Tools')},
 'included_checked':sum(1 for e in res.values() if re.search('checked by Martin|accepted by Martin',H.get(e['link'].lower(),'')))}
json.dump(ST,open('stats.json','w'),indent=1)
from overview_svg import svg as _ovsvg
_q=sum(len(json.load(open(f)).get('quotes',[])) for f in glob.glob('r_*.json'))
_nf=sum((lambda v: v if isinstance(v,int) else len(v))(json.load(open(f)).get('not_verbatim',0)) for f in glob.glob('r_*.json'))
OV='<h2 id=overview style="font-size:17px;margin-top:8px">Overview</h2>'+_ovsvg(ST,_q,_nf)+'<p style="font-size:12px;color:#666">Entries can belong to several included categories. Paper counts give the number of papers with at least one entry in the category.</p>'
_R=json.load(open('rules.json')); _i=0; _rl=''
for _c in ['Companion code','Companion data','Trained models','Datasets','Tools','Excluded']:
    _rl+=f'<p style="margin:10px 0 2px;font-weight:600">{_c}</p>'
    for _x in _R.get(_c,[]):
        _i+=1; _rl+=f'<p style="margin:3px 0"><b>Rule {_i}.</b> '+html.escape(_x)+'</p>'
RL='<h2 id=rules style="font-size:17px;margin-top:20px">Rules</h2>'+_rl
if ATLAS:
    # fragment for the Public resources tab of the GML4PS Atlas (loaded by index.html, no internal notes)
    _main=''; _ts=''; _tabs=''
    for title,desc,sel,grp in SECT:
        k_,es_=table(sel)
        sid=re.sub(r'\W+','-',title.lower())
        if title.startswith('Excluded'): _ts=es_; continue
        _g=ST['gml_ready'].get(title); _rel=title in ('Companion code','Companion data','Trained models')
        _tabs+=f"<div class='prtile {'rel' if _rel else 'use'}'><button type=button class=prtab data-sec='{sid}'><span class=tn>{title}</span><span class=tc>{k_}</span><span class=tp>{100*ST['papers_per_section'][title]/ST['papers']:.0f}% of the papers</span></button>"+(f"<a class=prgml href='#pr-{sid}?gml'>{_g} GML-ready</a>" if _g else '')+"</div>"
        if title in ('Datasets','Tools'):
            gr=[e for e in es_ if GML.get(e['link'].lower().rstrip('/'))=='ready']; ot=[e for e in es_ if e not in gr]
            body=''.join(row(e,title).replace('<tr class=gmlr>','<tr class=gmlrow>',1) for e in gr)+''.join(row(e,title) for e in ot)
            _main+=f"<div class=prsec id='pr-{sid}' data-sec='{sid}'><label class=gmltog><input type=checkbox class=gmlonly> GML-ready only ({len(gr)} of {k_})</label>"+TH+body+"</table></div>"
        else:
            _main+=f"<div class=prsec id='pr-{sid}' data-sec='{sid}'>"+TH+''.join(row(e,title) for e in es_)+"</table></div>"
    _main="<div class=prbar><input id=prq placeholder='Filter by name, link or paper'></div>"+_main
    def _names(es): return ', '.join(sorted({html.escape(cleanname(e['name'])) for e in es},key=str.lower))
    _ex_counts=[('Software out of scope',len(IR))]+[(c,LOC.get(c,0)) for c in ['Not power-system data','Test network only']]+[('Time series',len(_ts))]+[(c,LOC.get(c,0)) for c in ['Not a dataset','Not available','Not reusable']]
    _ex="<h3 id='pr-excluded'>Excluded</h3><p class=note>"+', '.join(f"{c}: {n_}" for c,n_ in _ex_counts)+".</p>"
    _ex+="<details id='pr-ex-time-series'><summary>Time series ("+str(len(_ts))+")</summary><p class=note>"+_names(_ts)+"</p></details>"
    _ex+="<details id='pr-ex-software-out-of-scope'><summary>Software out of scope ("+str(len(IR))+")</summary><p class=note>"+_names(IR.values())+"</p></details>"
    for c in ['Not power-system data','Test network only','Not a dataset','Not available','Not reusable']:
        es_=[e for e in LO.values() if e['cat']==c]
        _ex+=f"<details id='pr-ex-{re.sub(r'[^a-z]+','-',c.lower())}'><summary>{c} ({len(es_)})</summary><p class=note>"+_names(es_)+"</p></details>"
    _pr="<details><summary>Protocol and rules</summary>"+''.join('<p><b>Step '+str(i)+'.</b> '+html.escape(x.replace('{N}',str(ST['papers'])))+'</p>' for i,x in enumerate(json.load(open('protocol.json')),1))+_rl+"</details>"
    _hdr="<div class=prhead><span class=ver>Version 1.0 (10 Dec 2026)</span><span class=cc title='coming soon'>Community check (coming soon)</span></div>"
    _nav="<p class=prnav>"+' '.join(f"<a href='#pr-{a}'>{b} ({c})</a>" for a,b,c,g,sub in NAV if not sub and g!='Excluded')+" <a href='#pr-excluded'>Excluded</a></p>"
    _css="""<style>#pr h4{font-size:.93em;margin:12px 0 4px;color:var(--muted,#555)}#pr h4.gmlh{background:#DDCC77;border-left:6px solid #B8A04A;padding:6px 12px;display:block;color:#3d3200;font-size:1em}#pr h4.gmlh+table.res{border-left:6px solid #DDCC77;background:var(--gold-row,#FDF8E6)}
#pr table.res{table-layout:fixed;width:100%;border-collapse:collapse;font-size:.93em}#pr table.res td,#pr table.res th{border-bottom:1px solid var(--border,#ddd);padding:5px 6px;vertical-align:top;text-align:left}#pr td.lk a{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#pr .also{font-size:.87em;color:var(--muted,#6b6b6b)}#pr .nt{font-size:.87em;color:var(--muted,#6b6b6b)}#pr .gb{font-size:.87em;color:var(--muted,#6b6b6b);background:var(--hover,#f1f1f1);padding:1px 4px}
#pr .prhead{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:4px 0 10px}#pr .ver{font-size:.93em;color:var(--muted,#666)}#pr .cc{font-size:.87em;font-weight:600;color:var(--muted,#6b6b6b);background:var(--hover,#f1f1f1);padding:4px 12px}#pr #prq{background:var(--card);color:var(--text);width:100%;max-width:360px;font:inherit;padding:4px 8px;border:1px solid var(--border,#ccc)}
#pr .prnav a{margin-right:10px;font-size:.93em}#pr .prtiles{display:grid;grid-template-columns:repeat(5,1fr);gap:6px 12px;margin:14px 0}#pr .prg{font-size:.93em;font-weight:600}#pr .prg.rel{grid-column:1/4;color:var(--accent,#0077BB)}#pr .prg.use{grid-column:4/6;color:#009988}#pr .prtile{--c:var(--accent,#0077BB);display:flex;flex-direction:column;border:1px solid var(--border);border-top:4px solid var(--c)}#pr .prtile.use{--c:#009988}#pr .prtab{font:inherit;text-align:left;border:none;background:none;color:var(--text);cursor:pointer;padding:10px 14px;flex:1;display:grid;grid-template-columns:1fr auto;align-content:start;column-gap:8px}#pr .prtab:hover{background:var(--panel)}#pr .prtile.on .prtab{background:color-mix(in srgb,var(--c) 14%,transparent)}#pr .tn{font-weight:600}#pr .tc{font-size:1.35em;font-weight:700;line-height:1;grid-row:1/3;grid-column:2;align-self:center;color:var(--c)}#pr .tp{font-size:.87em;color:var(--muted)}#pr a.prgml{background:#DDCC77;color:#3d3200;font-weight:600;font-size:.93em;padding:5px 14px;text-decoration:none}#pr a.prgml:hover{background:#d3bf5e}#pr .prinfo{display:flex;flex-wrap:wrap;gap:0 28px}#pr .prinfo details[open]{flex-basis:100%}#pr .prbar{margin:10px 0 8px}#pr .prsec{display:none}#pr .prsec.on{display:block}#pr tr.gmlrow td{background:var(--gold-row,#FDF8E6)}#pr table.res tr.gmlrow td:first-child{padding-left:16px;box-shadow:inset 6px 0 0 #DDCC77}#pr .gmltog{display:inline-block;margin:4px 0 8px;padding:4px 10px;background:#DDCC77;color:#3d3200;font-weight:600;font-size:.93em;cursor:pointer}#pr th{cursor:pointer}#pr details{margin:6px 0}#pr td details{margin:0}#pr summary{cursor:pointer;color:var(--accent,#0077BB)}#pr svg{max-width:100%}@media(max-width:700px){#pr .prtiles{grid-template-columns:1fr 1fr}#pr .prg.rel,#pr .prg.use{grid-column:1/-1}#pr .prg.rel{order:1}#pr .prtile.rel{order:2}#pr .prg.use{order:3}#pr .prtile.use{order:4}#pr table.res,#pr table.res tbody,#pr table.res tr,#pr table.res td{display:block}#pr table.res colgroup,#pr table.res tr:first-child{display:none}#pr table.res tr{border-bottom:1px solid var(--border,#ddd);padding:6px 0}#pr table.res td{border:none;padding:1px 6px}#pr table.res td.nm{font-weight:600}#pr table.res .also{font-weight:400}}</style>"""
    _lk={'Companion code':'#pr-companion-code','Companion data':'#pr-companion-data','Trained models':'#pr-trained-models','Datasets':'#pr-datasets','Tools':'#pr-tools','GML-ready datasets':'#pr-datasets?gml','GML-ready tools':'#pr-tools?gml'}
    _ts_only=sum(1 for e in res.values() if e['type']=={'time series'}); _listed=len(res)-_ts_only
    _exc=[('Software out of scope',len(IR))]+[(c,LOC.get(c,0)) for c in ['Not available','Test network only','Not power-system data']]+[('Time series',_ts_only)]+[(c,LOC.get(c,0)) for c in ['Not a dataset','Not reusable']]
    assert _listed+sum(n_ for _,n_ in _exc)==ST['entries_total']
    print('listed',_listed,_exc)
    _intro="<p class=note>We checked the "+str(ST["papers"])+" papers of the Atlas with an accessible full text for the code, data and trained models they release or use, and sorted every resource by fixed rules.</p>"
    _ov=f"<div class=prtiles><span class='prg rel'>Released with the papers</span><span class='prg use'>Used by the papers</span>{_tabs}</div>"
    _x="<details><summary>Excluded resources ("+str(sum(n_ for _,n_ in _exc))+" of "+str(ST['entries_total'])+")</summary><p class=note>"+', '.join(f"{c} {n_}" for c,n_ in _exc)+"</p></details>"
    _pr="<div class=prinfo>"+_pr+_x+"</div>"
    import pathlib
    out=pathlib.Path.home()/'git-github/graph-ml-power-sys/data/public_resources.html'
    out.write_text("<div id=pr>"+_css+_intro+_hdr+_ov+_pr+_main+"</div>")
    print('atlas fragment', out.stat().st_size//1024, 'kB'); sys.exit(0)
_page=(f"""<!doctype html><meta charset=utf-8><base target="_blank">{'' if PUBLIC else '<meta http-equiv=refresh content=20>'}<title>Public resources</title><style>
body{{font:14px/1.45 system-ui;margin:0;color:#222;background:#fff}}#nav{{position:fixed;top:0;left:0;width:190px;height:100vh;overflow:auto;padding:24px 14px;border-right:1px solid #ddd;background:#fafafa;box-sizing:border-box}}#nav a{{display:block;color:#222;text-decoration:none;padding:4px 6px;font-size:13px}}#nav a:hover{{background:#e8eef5}}#nav .n{{color:#888;float:right}}#nav .g{{font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:#666;margin:14px 6px 2px}}#main{{margin-left:190px;padding:24px;max-width:1100px}}@media(max-width:700px){{#nav{{position:static;width:auto;height:auto;border-right:0;border-bottom:1px solid #ddd}}#main{{margin-left:0}}}}h1{{font-size:20px}}table{{border-collapse:collapse;width:100%}}
td input{{font:inherit;width:9em;margin-left:4px}}td,th{{border-bottom:1px solid #ddd;padding:6px 8px;text-align:left;vertical-align:top}}th{{font-size:12px;color:#555}}a{{color:#0077BB}}.ts{{font-size:12px;color:#888;white-space:nowrap}}tr.tool td{{color:#666}}td.auto{{color:#888;font-style:italic}}td.nm{{font-weight:500}}.also{{font-size:11px;color:#777;font-weight:400;margin-top:2px}}td.lk{{word-break:break-all;font-size:13px}}table.res td{{font-size:13px;word-wrap:break-word}}td.sp{{font-size:13px}}td.av{{font-size:13px}}.nt{{font-size:12px;color:#666;margin-top:2px}}.ok{{color:#117733;font-weight:600}}.gr{{font-size:10px;color:#5a4a00;background:#DDCC77;padding:1px 4px;font-weight:600}}.gb{{font-size:10px;color:#555;background:#EEEEEE;padding:1px 4px}}.gu{{font-size:10px;color:#888;border:1px dashed #bbb;padding:0 3px}}.au{{font-size:10px;color:#888;border:1px solid #ccc;padding:0 3px}}table.res{{table-layout:fixed}}#nav a.gmln{{margin-left:12px;background:#FBF0C8;font-size:12px}}#nav a.gmln:hover{{background:#F5E3A0}}h3.gmlh{{font-size:14px;margin:10px 0 4px;padding:3px 8px;background:#FBF0C8;border-left:4px solid #DDCC77;display:inline-block;}}details summary{{cursor:pointer;color:#0077BB}}</style>
<nav id=nav><input id=q placeholder="Search name, link, paper, note" style="width:100%;box-sizing:border-box;font:inherit;font-size:13px;padding:5px 7px;border:1px solid #ccc;margin-bottom:6px">
<input type=checkbox id=fchk hidden><input type=checkbox id=fauto hidden>
<b style="font-size:13px">Sections</b><a href='#overview' target=_self>Overview</a><a href='#protocol' target=_self>Protocol</a><a href='#rules' target=_self>Rules</a>{''.join((f"<div class=g>{g}</div>" if g!=(NAV[i-1][3] if i else None) else '')+f"<a href='#{a}' target=_self{' class=gmln' if sub else ''}>{b}<span class=n>{c}</span></a>" for i,(a,b,c,g,sub) in enumerate(NAV))}<a href='#irrelevant' target=_self>Software<span class=n>{len(IR)}</span></a><a href='#left-out' target=_self>Other<span class=n>{len(LO)}</span></a></nav><div id=main>
<h1 style='margin-top:4px'>Public code, data and trained models in {ST['papers']} papers on graph machine learning for power systems</h1>
<div style='display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:4px 0 6px'><span style='font-size:12px;color:#555;border:1px solid #ccc;padding:2px 10px'>Version 1.0 (10 Dec 2026)</span>{("<span style='font-size:13px;font-weight:600;color:#666;background:#EEEEEE;padding:5px 12px;cursor:default' title='coming soon'>Community check (coming soon)</span>") if PUBLIC else "<a href='skill/SKILL.md' style='font-size:13px;font-weight:600;color:#fff;background:#0077BB;padding:5px 12px;text-decoration:none'>Community verification</a>"}</div>
{'' if PUBLIC else "<p style='font-size:13px;color:#444;margin:0 0 10px'>This page was last updated on 10 December 2026. With our community verification skill and your own AI agent, you can check code, data and trained models for your own research and help the community by verifying an entry or adding a missing paper and sending us the result.</p>"}{OV}
{('<h2 id=protocol style="font-size:17px;margin-top:8px">Protocol</h2><div style="margin:4px 0 16px">'+''.join('<p style="margin:4px 0"><b>Step '+str(i)+'.</b> '+html.escape(x.replace('{N}',str(ST['papers'])))+'</p>' for i,x in enumerate(json.load(open('protocol.json')),1))+'</div>') if Path('protocol.json').exists() and json.load(open('protocol.json')) else ''}{RL}
{rows}
<h2 id=irrelevant style="font-size:16px;margin-top:32px">Excluded: software ({len(IR)})</h2>
<p style="color:#555">Software the papers use that is not specific to power systems, or commercial software.</p>
<table class=res><colgroup><col style='width:24%'><col style='width:30%'><col style='width:28%'><col style='width:18%'></colgroup><tr><th>Name</th><th>Reason</th><th>Link</th><th>Mentioned in</th></tr>{''.join("<tr><td>"+html.escape(e['name'])+"</td><td>"+(('commercial software' if 'commercial' in e['why'] else 'not specific to power systems') if PUBLIC else e['why'])+"</td><td>"+(("<a href='"+html.escape(e['link'])+"'>"+html.escape(re.sub(r'^https?://(www\.)?','',e['link']))+"</a>") if e['link'] else '')+"</td><td>"+(ref(next(iter(e['papers']))) if len(e['papers'])==1 else '<details><summary>'+str(len(e['papers']))+' papers</summary>'+'<br>'.join(ref(k) for k in sorted(e['papers'],key=pyr))+'</details>')+"</td></tr>" for e in sorted(IR.values(),key=lambda e:(e['why'],)+popkey(e)))}</table>
<h2 id=left-out style="font-size:16px;margin-top:32px">Excluded: other ({len(LO)})</h2>
<p style="color:#555">Every entry gets exactly one of the rules above ({len(LO)} entries). Time series and software are excluded in their own sections. Links to the article itself are never listed.</p>
<p style="color:#555">{', '.join(f"{c}: {n}" for c,n in sorted(LOC.items(),key=lambda x:-x[1]))}</p>
<table class=res><colgroup><col style='width:20%'><col style='width:14%'><col style='width:26%'><col style='width:24%'><col style='width:16%'></colgroup><tr><th>Name</th><th>Rule</th><th>Reason</th><th>Link</th><th>Mentioned in</th></tr>{''.join("<tr><td>"+html.escape(e['name'])+"</td><td>"+e['cat']+"</td><td>"+('' if PUBLIC else e['why'])+"</td><td>"+(("<a href='"+html.escape(e['link'])+"'>"+html.escape(re.sub(r'^https?://(www\.)?','',e['link']))+"</a>") if e['link'] and not e['link'].startswith('nolink:') else '')+"</td><td>"+(ref(next(iter(e['papers']))) if len(e['papers'])==1 else '<details><summary>'+str(len(e['papers']))+' papers</summary>'+'<br>'.join(ref(k) for k in sorted(e['papers'],key=pyr))+'</details>')+"</td></tr>" for e in sorted(LO.values(),key=lambda e:(e['cat'],)+popkey(e)))}</table></div><script>
(function(){{
var q=document.getElementById('q'),c=document.getElementById('fchk'),a=document.getElementById('fauto');
try{{var st=JSON.parse(sessionStorage.getItem('f')||'{{}}');q.value=st.q||'';c.checked=!!st.c;a.checked=!!st.a;var y=sessionStorage.getItem('y');}}catch(e){{}}
function run(){{
 var t=q.value.toLowerCase().trim();
 try{{sessionStorage.setItem('f',JSON.stringify({{q:q.value,c:c.checked,a:a.checked}}))}}catch(e){{}}
 var cnt={{}};
 document.querySelectorAll('#main table').forEach(function(tb){{
  var n=0;
  tb.querySelectorAll('tr').forEach(function(tr,i){{
   if(i==0)return;
   var txt=tr.textContent.toLowerCase()+' '+Array.from(tr.querySelectorAll('a')).map(function(x){{return x.href+' '+(x.title||'')}}).join(' ').toLowerCase();
   var ok=(!t||txt.indexOf(t)>=0);
   if(c.checked)ok=ok&&!!tr.querySelector('.ok');
   if(a.checked)ok=ok&&!!tr.querySelector('.au');
   tr.style.display=ok?'':'none'; if(ok)n++;
  }});
  var h=tb.previousElementSibling,sub=null; while(h&&h.tagName!='H2'){{if(h.tagName=='H3'&&h.id&&!sub)sub=h.id;h=h.previousElementSibling;}}
  [h&&h.id,sub].forEach(function(id){{if(!id)return;cnt[id]=(cnt[id]||0)+n;}});
 }});
 Object.keys(cnt).forEach(function(id){{var link=document.querySelector("#nav a[href='#"+id+"'] .n"); if(link){{if(!link.dataset.t)link.dataset.t=link.textContent; link.textContent=(t||c.checked||a.checked)?cnt[id]+' / '+link.dataset.t:link.dataset.t;}}}});
}}
q.addEventListener('input',run);c.addEventListener('change',run);a.addEventListener('change',run);
run(); if(y)window.scrollTo(0,+y);
window.addEventListener('beforeunload',function(){{try{{sessionStorage.setItem('y',window.scrollY)}}catch(e){{}}}});
}})();
</script>""")
if PUBLIC:   # the public page shows only the included resources, the excluded ones are only counted in the overview
    _page=re.sub(r"<h2 id='excluded-time-series'.*?(?=<h2 id=irrelevant)","",_page,flags=re.S)
    _page=re.sub(r"<h2 id=irrelevant.*?</table></div><script>","</div><script>",_page,flags=re.S)
    _page=re.sub(r"<div class=g>Excluded</div>.*?</nav>","</nav>",_page,flags=re.S)
open('public.html' if PUBLIC else 'index.html','w').write(_page)

print(len(res))
