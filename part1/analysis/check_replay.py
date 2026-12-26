"""Works out the replay numbers again with separate code."""
import os,json,collections as C,math,ast,re
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
rows=[json.loads(l) for l in open(D+'results_replay/calls.jsonl')]; ctx={c['id']:c for c in json.load(open(D+'replay/contexts.json'))}
print(len(rows),len({(r['id'],r['seed'],r['arm']) for r in rows}))
def lab(r):  # own parser
    b=re.findall(r"```(?:python|py)?\s*\n(.*?)```",r['reply'],re.S|re.I)
    if not b: return 'no_change' if 'NO_CHANGE' in r['reply'] else 'unusable'
    c=max(b,key=len).strip()
    try: ast.parse(c)
    except SyntaxError: return 'unusable'
    if not re.search(r'(?m)^app\s*=',c): return 'unusable'
    return 'same_code' if c==ctx[r['id']]['source'].strip() else 'changed_code'
print('labels agree',sum(lab(r)==r['label'] for r in rows))
v={(r['id'],r['seed'],r['arm']):lab(r)=='changed_code' for r in rows}
def ci(a,b,ids):
    t=C.defaultdict(list)
    for i in ids: t[ctx[i]['target']].append(sum(v[i,s,a]-v[i,s,b] for s in range(9101,9106))/5)
    m=[sum(x)/len(x) for x in t.values()];n=len(m);mu=sum(m)/n;sd=math.sqrt(sum((x-mu)**2 for x in m)/(n-1));h={9:2.306,8:2.365,7:2.447,6:2.571}[n]*sd/math.sqrt(n)
    return [round(100*x,1) for x in (mu,mu-h,mu+h)],n,{k:round(100*sum(x)/len(x)) for k,x in t.items()}
F=[i for i in ctx if not any(r['worked'] for r in ctx[i]['results'])];W=[i for i in ctx if i not in F]
print('main',ci('shown','withheld',ctx)); print('failed',ci('shown','withheld',F)); print('worked',ci('shown','withheld',W)); print('shown-orig',ci('shown','original',ctx)); print('withheld-orig',ci('withheld','original',ctx))
print('replies same as saved v3 behaviour (original arm)',sum(v[i,s,'original'] for i in ctx for s in range(9101,9106)))
