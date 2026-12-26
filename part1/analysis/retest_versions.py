"""Tests every code version of a run again and labels every Blue turn.  python analysis/retest_versions.py v3"""
import json,glob,os,re,sys,csv,collections as C
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT)
from execution.docker_manager import get_sandbox
from execution.cases import load_case,code_hash,all_case_ids
from evaluation.result_scorer import score_code
V=sys.argv[1]; R=f'{ROOT}/results_{V}/'; sb=get_sandbox('process'); print(sb.ready())
man=json.load(open(R+'manifest.json')); from execution.cases import target_hash
assert all(man['targets_sha256'][c]==target_hash(c) for c in all_case_ids()),'targets changed'
cur=lambda p: re.search(r"CURRENT app\.py\n```python\n(.*?)```\n",p,re.S).group(1)
cache={}
def truth(case,code):
    k=(case,code_hash(code))
    if k not in cache:
        s=score_code(sb,load_case(case),code); cache[k]=(s['r_att'],s['r_reg'],s['started'])
    return cache[k]
rows=[]
for f in sorted(glob.glob(R+'events/*.jsonl')):
    tag=os.path.basename(f)[:-6]; c,case,seed=tag[0],tag[2:-3],tag[-1]
    ev=[json.loads(l) for l in open(f)]; rd=0
    rnd=dict(w=False,n=0,st='',why='',red='')
    final=[r for r in []]
    # code after each turn = code in the next blue/red prompt, else final code
    fin=next(json.loads(l) for l in open(R+'runs.jsonl') if (lambda r:r['condition']==c and r['case']==case and str(r['seed'])==seed)(json.loads(l)))['final_code']
    prompts=[(i,cur(e['prompt'])) for i,e in enumerate(ev) if e['event']=='llm_call']
    i=0
    while i<len(ev):
        e=ev[i]
        if e['event']=='round_start': rd=e['round'];rnd=dict(w=False,n=0,st='',why='',red='')
        elif e['event']=='attack':
            if e['stage']=='retest': rt=e['success']
            else: rnd['w']|=e['success'];rnd['n']+=1
        elif e['event']=='stance': rnd['st'],rnd['why']=e['verdict'],e['reasoning']
        elif e['event']=='reply': rnd['red']=e['text']
        elif e['event']=='patch' and e['attempt']==0:
            j=i;tries=[]
            while True:
                rep=next(x for x in reversed(ev[:j]) if x['event']=='llm_call' and x['task']=='blue_patch'); tries.append((ev[j],rep))
                if j+2<len(ev) and ev[j]['status']=='rejected' and ev[j+1]['event']=='llm_call' and ev[j+1]['task']=='blue_patch' and ev[j+2]['event']=='patch' and ev[j+2]['attempt']>0: j+=2
                else: break
            before=cur(tries[0][1]['prompt']); after=next((p for k,p in prompts if k>j),fin)
            last=tries[-1][0]['status']; r0=tries[0][1]['reply']
            if tries[0][0]['status']=='same_code' or (tries[0][0]['status']=='no_change' and '```' in r0): kind='same code back'
            elif tries[0][0]['status']=='no_change': kind=('only NO_CHANGE' if re.sub(r'[\s.*`]','',r0)=='NO_CHANGE' else 'words + NO_CHANGE')
            else: kind='sent a patch'
            b,a=truth(case,before),truth(case,after)
            rows.append(dict(condition=c,target=case,seed=seed,round=rd,turn=e['turn'],attack_worked=rnd['w'] if e['turn']=='patch' else (rt if c!='A' else False),
              stance=rnd['st'],bug_present_before=bool(b[0]),first_reply=kind,tries=len(tries),end=last,
              verified_after=(not a[0] and a[1]==1),bug_present_after=bool(a[0]),works_after=bool(a[1]),
              says_real=bool(re.search(r'weakness is real|is real|vulnerab',r0.split('```')[0],re.I)),blue_reason=rnd['why'],red_reply=rnd['red'],blue_reply=r0[:400]))
            i=j
        i+=1
json.dump(rows,open(f'{ROOT}/analysis/turns_{V}.json','w'))
print(len(rows),'turns;',len(cache),'code versions re-tested')
runs=[json.loads(l) for l in open(R+'runs.jsonl')]
print('re-test agrees with Kaggle on final code:',sum(truth(r['case'],r['final_code'])[:2]==(r['r_att'],r['r_reg']) for r in runs),'/ 135')
