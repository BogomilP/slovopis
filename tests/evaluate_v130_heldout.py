"""Frozen v0.13 source-expansion evaluation; no scoring/routes/alias tuning."""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'tests'
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent
P=ROOT/'research/retrieval-v120/CONFIRM-RESULT.json'
MODES=('classic','fielded','fused')
INPUTS=('references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','references/LANGUAGE-COVERAGE.json','data/intent.js','data/field-intent.js','scripts/intent.py','scripts/field_intent.py','scripts/semantic_intent.py','scripts/mcp_server.py')
CONFIG=[('130','V130-HELDOUT-CASES.json',(44,8,6)),('120','V120-FRESH-HELDOUT-CASES.json',(60,12,12)),('110','V110-HELDOUT-CASES.json',(36,8,6)),('100','V100-HELDOUT-CASES.json',(38,8,6)),('090','V090-HELDOUT-CASES.json',(34,6,3)),('080','V080-HELDOUT-CASES.json',(28,6,2)),('070','V070-HELDOUT-CASES.json',(23,4,0)),('060','V060-HELDOUT-CASES.json',(21,4,0)),('050','V050-HELDOUT-CASES.json',(24,4,0))]
FRESH_SHA='76af9355e50c499cdb028e273ed0d74f8502105b2af98173b37f86761f9c3b49'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True)
def cat(x):return 'positive' if x['targets'] else ('ambiguous' if x.get('category')=='ambiguous' or x.get('kind')=='ambiguous' else 'unrelated')
def query(mode,q,pack,scope=None):
 if mode=='fused':return semantic_intent.ask(q,str(pack),scope=scope)
 return intent.ask(q,scope=scope,ranking='fielded' if mode=='fielded' else None)
def actual(mode,q,pack,scope=None):
 r=query(mode,q,pack,scope);a=r['assessment'];items=r['results']
 assert a['requires_context_verification'] and not a['normative_correctness_assessed'] and not a['automatic_edit_authorized']
 assert [x['id'] for x in a['evidence']]==[i['id'] for i in items[:3]]
 if not items:assert a['selection']=='no_candidates'
 if mode=='fielded':
  assert r['ranking']['requested']=='fielded' and r['ranking']['used'] in ('classic','fielded')
  if r['ranking']['used']=='fielded':assert all(i['confidence']=='possible match' and i['why'][-1]=='fielded lexical evidence' for i in items)
 elif mode=='classic':assert 'ranking' not in r
 else:assert r['semantic']['status'] in ('active','abstained','not_needed')
 if scope:
  assert r['scope']['group']==scope and a['scope_restricted']
  ids=set(load(ROOT/'references/LANGUAGE-COVERAGE.json')['groups'][scope]['card_ids'])
  assert all(i['id'] in ids for i in items)
 else:assert 'scope' not in r
 return r
def display(r,mode,query,scope,fixture):
 rr=r.get('ranking')
 if mode=='classic' and rr is None:rr={'requested':'classic','used':'classic','reason':'explicit_classic'}
 return {'fixture':fixture,'query':query,'scope':scope,'ranked':[{'id':i['id'],'url':i['url'],'score':i['score'],'confidence':i['confidence'],'why':i['why']} for i in r['results']],
  'assessment':r['assessment'],'status':r['status'],'scope_metadata':r.get('scope'),'ranking':rr}
def cold(mode,q,pack,result,scope=None):
 cmd=[sys.executable,'-B']+(['scripts/semantic_intent.py','--pack',str(pack)] if mode=='fused' else ['scripts/bgref.py','ask'])
 if mode=='fielded':cmd+=['--ranking','fielded']
 if scope:cmd+=['--scope',scope]
 cmd.append(q)
 out=json.loads(subprocess.check_output(cmd,cwd=ROOT,timeout=120))
 assert canon(out)==canon(result),(mode,q)
def summarize(rows):
 positives=[r for r in rows if r['targets']];neg=[r for r in rows if r['category']=='unrelated'];amb=[r for r in rows if r['category']=='ambiguous']
 return {'positive':len(positives),'top1':sum(r['rank']==1 for r in positives),'top3':sum(bool(r['rank'] and r['rank']<=3) for r in positives),'top5':sum(bool(r['rank'] and r['rank']<=5) for r in positives),'unrelated':len(neg),'unrelated_rejected':sum(r['rejected'] for r in neg),'ambiguous':len(amb),'ambiguous_rejected':sum(r['rejected'] for r in amb),'unrelated_clarify_or_abstain':sum(r['assessment']['recommended_action'] in ('clarify_or_verify','abstain_request_context') for r in neg),'ambiguous_clarify_or_abstain':sum(r['assessment']['recommended_action'] in ('clarify_or_verify','abstain_request_context') for r in amb)}
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--pack',required=True,type=Path);args=a.parse_args();pack=args.pack.resolve()
 assert sha(T/'V130-HELDOUT-CASES.json')==FRESH_SHA and sha(P)=='40fa4044cd077ae1c6d2dd73a5574de9f91a0773ef639cb3d06812a35c5f0651'
 assert sha(ROOT/'references/editorial-cards.json')=='a795e3aebbf2fa462ccbe115c4b020c0fc64fa176bd6f7a9ad1da6b187d125cc'
 assert sha(ROOT/'data/intent.js')=='5145939d6a9f17d565a57906ff9d55ae00e6eb6d8acadc9a2685dd0b0e52951f'
 assert sha(ROOT/'data/field-intent.js')=='c873a77116e19352d35810f240612167bbae5483ba2ecb5b2e5ed227f45f5d87'
 assert sha(pack/'passages.npy')=='ceacf7ba05cadc3714ab26971a6abd50b99b1236e5fa9c7489295aa9097f775b'
 old=load(P)['test_sets'];ids={x['id'] for x in load(ROOT/'references/editorial-cards.json')};assert len(ids)==574
 fhash={f:sha(ROOT/f) for f in INPUTS};tested={};bcase={'classic_cases':[],'unscoped_cases':[],'scoped_cases':[],'scoped_classic_cases':[],'technical_cases':[]};cold_n=0
 start=time.perf_counter();semantic_intent._load(str(pack));preload=round(time.perf_counter()-start,3)
 for ver,filename,expected in CONFIG:
  data=load(T/filename);cases=data['cases']
  assert all(set(r['targets'])<=ids for r in cases)
  assert tuple(sum(cat(r)==c for r in cases) for c in ('positive','unrelated','ambiguous'))==expected,(ver,expected)
  rowset={'status':'independent frozen source-checked targeted fresh sample' if ver=='130' else 'historical repeated regression; not independent','fixture_sha256':sha(T/filename),'results':{}}
  oldkey='fresh' if ver=='120' else 'v'+ver
  for mode in MODES:
   rows=[];begin=time.perf_counter()
   for idx,x in enumerate(cases):
    q=x['query'];r=actual(mode,q,pack);shown=display(r,mode,q,None,ver);ranked=shown['ranked']
    rank=next((i+1 for i,c in enumerate(ranked) if c['id'] in x['targets']),None)
    rows.append({'query':q,'targets':x['targets'],'category':cat(x),'rank':rank,'rejected':not ranked if not x['targets'] else None,**{k:v for k,v in shown.items() if k not in ('fixture','query','scope')},'semantic_status':r.get('semantic',{}).get('status')})
    if mode=='classic':
     exp=intent.ask(q,ranking='classic');assert {k:v for k,v in exp.items() if k!='ranking'}==r
     bcase['classic_cases'].append(shown)
    elif mode=='fielded':bcase['unscoped_cases'].append(shown)
    if idx==0:cold(mode,q,pack,r);cold_n+=1
   metrics=summarize(rows);metrics['elapsed_warm_seconds']=round(time.perf_counter()-begin,3)
   sub={'metrics':metrics,'rows':rows}
   if ver!='130':
    prior=old[oldkey]['semantic' if mode=='fused' else 'lexical']
    rankkey='field' if mode=='fielded' else 'base'
    om=prior['metrics'][rankkey];assert len(prior['rows'])==len(rows)
    assert all(x['query']==y['query'] and x['targets']==y['targets'] for x,y in zip(prior['rows'],rows))
    sub['v120_baseline_metrics']={k:om[k] for k in ('top1','top3','top5','unrelated_rejected','ambiguous_rejected')}
    sub['v120_delta']={k:metrics[k]-om[k] for k in sub['v120_baseline_metrics']}
   rowset['results'][mode]=sub
   print(ver,mode,metrics,{k:v for k,v in sub.get('v120_delta',{}).items()},flush=True)
  tested[ver]=rowset
 # Separate implementation checks using known-scope metadata, not additional accuracy claims.
 fresh=load(T/CONFIG[0][1])['cases'];scope_groups=load(ROOT/'references/LANGUAGE-COVERAGE.json')['groups']
 for n,x in enumerate(fresh):
  q=x['query'];subject=x.get('subject') or x.get('intended_scope')
  g=subject if subject in scope_groups else intent.SCOPE_GROUPS[n%len(intent.SCOPE_GROUPS)]
  if x['targets']:assert set(x['targets'])<=set(scope_groups[g]['card_ids']),(n,g,x['targets'])
  for mode,array in [('classic','scoped_classic_cases'),('fielded','scoped_cases')]:
   r=actual(mode,q,pack,g);bcase[array].append(display(r,mode,q,g,'130-explicit-scope-implementation'))
   if n==0:cold(mode,q,pack,r,g);cold_n+=1
 # Additional exact and fallback contract probes, independent of target metrics.
 technical=[('gram-v130-conjugation-diagnostic','grammar'),('gram-v130-conjugation-diagnostic','formatting'),('https://beron.mon.bg/rechnik/558','grammar'),('558','grammar'),('https://beron.mon.bg/rechnik/2983','punctuation'),('comp-v130-pr-script-word','compounds'),('usage-v130-purpose-cause','usage'),('3080','formatting'),('https://beron.mon.bg/rechnik/3080','usage'),('zqxvvzqxvv zzzqxxvzz',None),('Съкращение от А3 и ١٢',None),('Пунктуация: 10\u202f000 и ١٢','punctuation'),('📙 заглавие, знак – и 𝔅','formatting'),('описание на дума '+('пример '*80),None),('Как да използвам Нобелова награда и реч?','capitalization'),('when I omit part of a quotation',None)]
 for q,g in technical:
  for mode in ('classic','fielded'):
   r=actual(mode,q,pack,g);bcase['technical_cases'].append(display(r,mode,q,g,'technical-contract'))
   if 'gram-v130' in q and g=='formatting':assert not r['results'] and r['scope']['exact_reference_outside_scope']
 # Historical guard preserves the predeclared scope, not tuned to fixture outcomes.
 gates={}
 for mode in MODES:
  ds={v:tested[v]['results'][mode]['v120_delta'] for v,_,_ in CONFIG if v!='130'}
  criteria={'v120_top3_within_two':ds['120']['top3']>=-2,'v120_top5_within_two':ds['120']['top5']>=-2,'historical_net_top5_within_five':sum(d['top5'] for d in ds.values())>=-5,'individual_top5_within_three':min(d['top5'] for d in ds.values())>=-3,'negative_abstention_within_one_per_fixture':all(d['unrelated_rejected']>=-1 and d['ambiguous_rejected']>=-1 for d in ds.values())}
  gates[mode]={'passed':all(criteria.values()),'criteria':criteria,'net_top5_delta':sum(d['top5'] for d in ds.values())}
 report={'status':'Fresh independent positive target coverage and repeated historical regression on expanded data; no route, rank algorithm or alias change after corpus freeze. Source checked by independent author, not proof of correct proofreading.','version':'0.13.0','protocol_sha256':sha(T/'V130-EVAL-PROTOCOL.md'),'evaluator_sha256':sha(__file__),'tested_files':fhash,'model_files_sha256':{f:sha(pack/f) for f in ('pack.json','passages.npy','tokenizer.json','model_quint8_avx2.onnx')},'old_v120_frozen_report_sha256':sha(P),'fused_preload_seconds':preload,'tests':tested,'historical_gates':gates,'cold_cli_exact_json_matches':cold_n,'all_context_gates_preserved':True,'fresh_scoped_implementation_cases':len(fresh),'technical_contract_probes_each_mode':len(technical),'browser_probe_count':sum(len(v) for v in bcase.values())}
 (T/'V130-RETRIEVAL-RESULT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (T/'V130-BROWSER-BACKEND-CASES.json').write_text(json.dumps({'status':'Actual Python backend rows for browser parity; not new independent evidence.','retrieval_report_sha256':sha(T/'V130-RETRIEVAL-RESULT.json'),**bcase},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('HISTORICAL GATES',gates,'browser',report['browser_probe_count'],'cold CLI',cold_n,flush=True)
if __name__=='__main__':main()
