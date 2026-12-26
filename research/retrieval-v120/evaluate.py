"""Research evaluator. Only dev files read in --phase dev; fresh is sealed.
Runs local models with no external providers. No production modification.
"""
from pathlib import Path
import argparse,hashlib,json,sys,time
from collections import Counter
import rankers
ROOT=rankers.ROOT
D=ROOT/'tests'
P=Path(__file__).resolve().parent
DEV={'new':('V120-RETRIEVAL-DEV-CASES.json','3d959b0a7bcecb4013e4922ca4b6347b14cbf73a257b24b2d400af0aab1e90a7'),
     'old':('V080-RETRIEVAL-DEV-CASES.json','9840d8ef9abc75a787f741fa46121e9b0b7502b82bc82ec4242a2d0c98c97ee0')}
FRESH=('V120-FRESH-HELDOUT-CASES.json','270bb1b86654f8e807aa4e97b9fd931a921972934a2b0317daa90bb2d87548ac')
HIST=[('v110','V110-HELDOUT-CASES.json'),('v100','V100-HELDOUT-CASES.json'),('v090','V090-HELDOUT-CASES.json'),('v080','V080-HELDOUT-CASES.json'),('v070','V070-HELDOUT-CASES.json'),('v060','V060-HELDOUT-CASES.json'),('v050','V050-HELDOUT-CASES.json')]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def cases(name,digest=None):
    p=D/name
    if digest and sha(p)!=digest:raise ValueError('Frozen fixture mismatch: '+name)
    rows=json.loads(p.read_text(encoding='utf-8'))['cases']
    out=[]
    for r in rows:
        kind='positive' if r['targets'] else ('ambiguous' if r.get('kind')=='ambiguous' or r.get('category')=='ambiguous' else 'unrelated')
        out.append({**r,'kind':kind})
    return out
def metrics(rows,key):
    pos=[r for r in rows if r['kind']=='positive']
    unrelated=[r for r in rows if r['kind']=='unrelated']
    ambiguous=[r for r in rows if r['kind']=='ambiguous']
    a=[next((n+1 for n,x in enumerate(r['ranks'][key]) if x in r['targets']),None) for r in pos]
    return {'positive':len(pos),'top1':sum(x==1 for x in a),'top3':sum(bool(x and x<=3) for x in a),'top5':sum(bool(x and x<=5) for x in a),
            'mrr5':round(sum(1/x for x in a if x and x<=5)/len(a),5) if a else 0,
            'unrelated':len(unrelated),'unrelated_rejected':sum(not r['ranks'][key] for r in unrelated),
            'ambiguous':len(ambiguous),'ambiguous_rejected':sum(not r['ranks'][key] for r in ambiguous)}
def gate(new,old,key):
    a,b=new[key],new['base'];x,y=old[key],old['base']
    tests={
        'new_top3_gain_at_least_3':a['top3']>=b['top3']+3,
        'new_top5_no_decline':a['top5']>=b['top5'],
        'new_top1_at_most_1_decline':a['top1']>=b['top1']-1,
        'new_unrelated_no_decline':a['unrelated_rejected']>=b['unrelated_rejected'],
        'new_ambiguous_no_decline':a['ambiguous_rejected']>=b['ambiguous_rejected'],
        'old_top1_at_most_1_decline':x['top1']>=y['top1']-1,
        'old_top3_at_most_1_decline':x['top3']>=y['top3']-1,
        'old_top5_at_most_1_decline':x['top5']>=y['top5']-1,
        'old_unrelated_no_decline':x['unrelated_rejected']>=y['unrelated_rejected'],
        'old_ambiguous_no_decline':x['ambiguous_rejected']>=y['ambiguous_rejected']}
    return {'eligible':all(tests.values()),'criteria':tests}
def choose(new,old,keys):
    gates={key:gate(new,old,key) for key in keys}
    ok=[k for k in keys if gates[k]['eligible']]
    winner=max(ok,key=lambda k:(new[k]['top3'],new[k]['top5'],new[k]['top1'],-keys.index(k))) if ok else 'base'
    return winner,gates
def lexical_eval(rows):
    out=[]
    for c in rows:
        ranks,base=rankers.lexical_ranks(c['query'])
        assert base['assessment']['requires_context_verification'] and not base['assessment']['automatic_edit_authorized']
        out.append({**c,'ranks':ranks})
    return out
def semantic_eval(rows,pack,lex_choice):
    out=[]
    for c in rows:
        ranks=c['ranks']
        s,base=rankers.semantic_ranks(c['query'],str(pack),ranks[lex_choice])
        assert base['assessment']['requires_context_verification'] and not base['assessment']['automatic_edit_authorized']
        assert base.get('semantic',{}).get('status') in ('active','abstained'),base.get('semantic',{})
        out.append({**c,'lexical_ranks':ranks,'ranks':s,'semantic_status':base['semantic']['status']})
    return out
def reportset(rows,keys):
    return {'metrics':{key:metrics(rows,key) for key in keys},'rows':rows}
def deltas(a,b):
    return {k:a[k]-b[k] for k in ('top1','top3','top5','unrelated_rejected','ambiguous_rejected')}
def fresh_gate(a,b):
    ds=deltas(a,b)
    return {'eligible':ds['top3']>=3 and ds['top5']>=0 and ds['top1']>=-1 and ds['unrelated_rejected']>=0 and ds['ambiguous_rejected']>=0,'deltas':ds}
def dev(pack):
    sets={}
    for name,args in DEV.items():
        t=time.perf_counter();rows=lexical_eval(cases(*args))
        sets[name]={'lexical':reportset(rows,['base',*rankers.FIELD_RANKERS])}
        print(name,'lexical',sets[name]['lexical']['metrics'],round(time.perf_counter()-t,2),flush=True)
    choose_lex,lexgates=choose(sets['new']['lexical']['metrics'],sets['old']['lexical']['metrics'],list(rankers.FIELD_RANKERS))
    # Semantic feature candidates are evaluated using selected lexical ordering.
    for name in sets:
        t=time.perf_counter();rows=semantic_eval(sets[name]['lexical']['rows'],pack,choose_lex)
        sets[name]['semantic']=reportset(rows,['base',*rankers.FUSED_RANKERS])
        print(name,'semantic',sets[name]['semantic']['metrics'],round(time.perf_counter()-t,2),flush=True)
    choose_sem,semgates=choose(sets['new']['semantic']['metrics'],sets['old']['semantic']['metrics'],list(rankers.FUSED_RANKERS))
    result={'status':'Explicit development-only candidate selection, not heldout evidence. Fresh fixture not opened.','baseline_commit':'e85db249d535996f300f4b3ab8a94527d90322c1','protocol_sha256':sha(P/'PROTOCOL.md'),'ranker_sha256':sha(P/'rankers.py'),'evaluator_sha256':sha(__file__),'fresh_fixture_sealed_sha256':FRESH[1],'dev_fixture_sha256':{k:v[1] for k,v in DEV.items()},'selected':{'lexical':choose_lex,'semantic':choose_sem},'eligibility':{'lexical':lexgates,'semantic':semgates},'sets':sets}
    print('SELECTION',result['selected'],flush=True)
    (P/'DEV-RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
def confirm(pack):
    d=json.loads((P/'DEV-RESULT.json').read_text())
    assert d['protocol_sha256']==sha(P/'PROTOCOL.md') and d['ranker_sha256']==sha(P/'rankers.py') and d['evaluator_sha256']==sha(__file__)
    lc,sc=d['selected']['lexical'],d['selected']['semantic']
    # The sealed hold-out is opened for the first time only after model/ranker selection.
    def run(name,digest=None):
        rows=lexical_eval(cases(name,digest))
        lkeys=list(dict.fromkeys(['base',lc])); l=reportset([dict(c,ranks={k:c['ranks'][k] for k in lkeys}) for c in rows],lkeys)
        semrows=semantic_eval(rows,pack,lc);skeys=list(dict.fromkeys(['base',sc]))
        s=reportset([dict(c,ranks={k:c['ranks'][k] for k in skeys},lexical_ranks={k:c['lexical_ranks'][k] for k in lkeys}) for c in semrows],skeys)
        return {'lexical':l,'semantic':s}
    tests={'fresh':run(*FRESH)}
    for h,f in HIST:tests[h]=run(f)
    gates={}
    for mode,c in [('lexical',lc),('semantic',sc)]:
        m=tests['fresh'][mode]['metrics'];g=fresh_gate(m[c],m['base'])
        losses=[deltas(tests[h][mode]['metrics'][c],tests[h][mode]['metrics']['base'])['top5'] for h,_ in HIST]
        g['historical_top5_deltas']=losses;g['historical_top5_each_at_most_two_loss']=min(losses)>=-2;g['historical_top5_aggregate_at_most_three_loss']=sum(min(0,x) for x in losses)>=-3
        g['release_candidate']=g['eligible'] and g['historical_top5_each_at_most_two_loss'] and g['historical_top5_aggregate_at_most_three_loss'] and c!='base'
        gates[mode]=g
    print('FRESH', {m:tests['fresh'][m]['metrics'] for m in ['lexical','semantic']},flush=True);print('GATES',gates,flush=True)
    out={'status':'One-time fresh independent comparison and repeated historical regression, no tuning. Subject labels not passed to query.', 'dev_report_sha256':sha(P/'DEV-RESULT.json'),'selection':d['selected'],'fresh_fixture_sha256':FRESH[1],'ranker_sha256':sha(P/'rankers.py'),'evaluator_sha256':sha(__file__),'release_gates':gates,'test_sets':tests}
    (P/'CONFIRM-RESULT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--phase',required=True,choices=('dev','confirm'));p.add_argument('--pack',required=True,type=Path);a=p.parse_args()
    assert a.pack.is_absolute() and sha(a.pack/'passages.npy')=='95a5bf9340678a4004a5d9edc574020a1cb2fa74b32b3f86d04ef2f8be4ca697'
    if a.phase=='dev':dev(a.pack)
    else:confirm(a.pack)
