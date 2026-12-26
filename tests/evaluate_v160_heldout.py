"""Frozen v0.16 authority-extension milestone evaluation; no scoring/routes/alias tuning."""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'tests'
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent
P=T/'V150-RETRIEVAL-RESULT.json'
MODES=('classic','fielded','fused')
INPUTS=('references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','references/LANGUAGE-COVERAGE.json','data/intent.js','data/field-intent.js','scripts/intent.py','scripts/field_intent.py','scripts/semantic_intent.py','scripts/mcp_server.py','scripts/bgref.py','scripts/source_crosswalk.py','references/BERON-SOURCE-CROSSWALK.json','scripts/source_authority.py','scripts/intent-web.js')
CONFIG=[('160','V160-HELDOUT-CASES.json',(26,4,4)),('150','V150-HELDOUT-CASES.json',(20,4,4)),('140','V140-HELDOUT-CASES.json',(16,6,4)),('130','V130-HELDOUT-CASES.json',(44,8,6)),('120','V120-FRESH-HELDOUT-CASES.json',(60,12,12)),('110','V110-HELDOUT-CASES.json',(36,8,6)),('100','V100-HELDOUT-CASES.json',(38,8,6)),('090','V090-HELDOUT-CASES.json',(34,6,3)),('080','V080-HELDOUT-CASES.json',(28,6,2)),('070','V070-HELDOUT-CASES.json',(23,4,0)),('060','V060-HELDOUT-CASES.json',(21,4,0)),('050','V050-HELDOUT-CASES.json',(24,4,0))]
FRESH_SHA='a39218240d851af922e8d59a073724e81e3676990ce8b8653c6710cb11cab1bd'
PROTOCOL_SHA='111f151e7d14c580269cf41ecd48c85d56a765af67d5a46c54dd2190fc4b495f'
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
 assert all(e.get('source_family') for e in a['evidence'])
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
def prior_fresh(root,pack,fixture):
 # Separate interpreter and prior immutable release/corpus; no current modules in this import path.
 code="""import sys,json,pathlib
root=pathlib.Path(sys.argv[1]);pack=sys.argv[2];cases=json.load(open(sys.argv[3]))['cases'];sys.path.insert(0,str(root/'scripts'))
import intent,semantic_intent
out={}
for mode in ('classic','fielded','fused'):
 rows=[]
 for x in cases:
  if x['targets'] and not x.get('baseline_applicable'):continue
  q=x['query'];r=semantic_intent.ask(q,pack) if mode=='fused' else intent.ask(q,ranking='fielded' if mode=='fielded' else None);a=r['assessment'];items=r['results']
  assert a['requires_context_verification'] and not a['normative_correctness_assessed'] and not a['automatic_edit_authorized']
  if mode=='fused':assert r['semantic']['status'] in ('active','abstained','not_needed')
  rows.append(dict(query=q,targets=x['targets'],category=x['category'],rank=next((i+1 for i,c in enumerate(items) if c['id'] in x['targets']),None),rejected=not items if not x['targets'] else None,ranked=[dict(id=i['id'],url=i['url'],score=i['score'],confidence=i['confidence']) for i in items],assessment=a,semantic_status=r.get('semantic',{}).get('status')))
 out[mode]=rows
print(json.dumps(out,ensure_ascii=False))"""
 return json.loads(subprocess.check_output([sys.executable,'-B','-c',code,str(root),str(pack),str(fixture)],cwd=root,timeout=180))

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--pack',required=True,type=Path);a.add_argument('--baseline-root',required=True,type=Path);a.add_argument('--baseline-pack',required=True,type=Path);a.add_argument('--intent-sha',required=True);a.add_argument('--field-sha',required=True);a.add_argument('--vector-sha',required=True);args=a.parse_args();pack=args.pack.resolve();baseline_root=args.baseline_root.resolve();baseline_pack=args.baseline_pack.resolve()
 assert sha(T/'V160-HELDOUT-CASES.json')==FRESH_SHA and sha(T/'V160-EVAL-PROTOCOL.md')==PROTOCOL_SHA and sha(P)=='f5df6d5a4f1f9bc98b152b839f31005a0d094d64f3271206449dfda36297d4fc'
 assert sha(ROOT/'references/BERON-SOURCE-CROSSWALK.json')=='31baa03cd00172fc9875c1b060a36f79b49849f02509029232d2fde039436f05'
 assert (baseline_root/'VERSION').read_text().strip()=='0.15.0' and sha(baseline_root/'references/editorial-cards.json')=='cd4e1a605e44fdd0f498e069804b797f1d36e8752bb3d0fd6c9d7b1998f598e8' and sha(baseline_pack/'passages.npy')=='877df72d2dd18c0e9b4fe3fd13bc4276d19331a2778261e7a0ff658190c81d4b'
 assert sha(ROOT/'references/editorial-cards.json')=='337245af6173e44b29510dcd8f7d28f1f20c67389846c2639a719b4cadbae27f'
 assert sha(ROOT/'data/intent.js')==args.intent_sha
 assert sha(ROOT/'data/field-intent.js')==args.field_sha
 assert sha(pack/'passages.npy')==args.vector_sha
 old=load(P)['tests'];ids={x['id'] for x in load(ROOT/'references/editorial-cards.json')};assert len(ids)==600
 baseline=prior_fresh(baseline_root,baseline_pack,T/'V160-HELDOUT-CASES.json')
 fhash={f:sha(ROOT/f) for f in INPUTS};tested={};bcase={'classic_cases':[],'unscoped_cases':[],'scoped_cases':[],'scoped_classic_cases':[],'technical_cases':[]};cold_n=0
 start=time.perf_counter();semantic_intent._load(str(pack));preload=round(time.perf_counter()-start,3)
 for ver,filename,expected in CONFIG:
  data=load(T/filename);cases=data['cases']
  assert all(set(r['targets'])<=ids for r in cases)
  assert tuple(sum(cat(r)==c for r in cases) for c in ('positive','unrelated','ambiguous'))==expected,(ver,expected)
  rowset={'status':'independent frozen source-checked targeted fresh sample' if ver=='160' else 'historical repeated regression; not independent','fixture_sha256':sha(T/filename),'results':{}}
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
   if ver!='160':
    prior=old[ver]['results'][mode]
    om=prior['metrics'];assert len(prior['rows'])==len(rows)
    assert all(x['query']==y['query'] and x['targets']==y['targets'] for x,y in zip(prior['rows'],rows))
    sub['v150_baseline_metrics']={k:om[k] for k in ('top1','top3','top5','unrelated_rejected','ambiguous_rejected')}
    sub['v150_delta']={k:metrics[k]-om[k] for k in sub['v150_baseline_metrics']}
   if ver=='160':
    applicable=[r for r,x in zip(rows,cases) if not x['targets'] or x.get('baseline_applicable') is True]
    new_only=[r for r,x in zip(rows,cases) if x['targets'] and x.get('baseline_applicable') is False]
    prior=baseline[mode];assert len(applicable)==len(prior) and all(x['query']==y['query'] and x['targets']==y['targets'] for x,y in zip(applicable,prior))
    sub['fresh_applicable_current']=summarize(applicable);sub['fresh_applicable_v150_baseline']=summarize(prior);sub['fresh_applicable_v150_rows']=prior;sub['fresh_new_fact_only']=summarize(new_only)
   rowset['results'][mode]=sub
   print(ver,mode,metrics,{k:v for k,v in sub.get('v150_delta',{}).items()},flush=True)
  tested[ver]=rowset
 # Separate implementation checks using known-scope metadata, not additional accuracy claims.
 fresh=load(T/CONFIG[0][1])['cases'];scope_groups=load(ROOT/'references/LANGUAGE-COVERAGE.json')['groups']
 for n,x in enumerate(fresh):
  q=x['query'];subject=x.get('subject') or x.get('intended_scope')
  g=subject if subject in scope_groups else (next((k for k,entry in scope_groups.items() if x['targets'] and set(x['targets'])<=set(entry['card_ids'])),None) or intent.SCOPE_GROUPS[n%len(intent.SCOPE_GROUPS)])
  if x['targets'] and not set(x['targets'])<=set(scope_groups[g]['card_ids']):g=None
  for mode,array in [('classic','scoped_classic_cases'),('fielded','scoped_cases')]:
   r=actual(mode,q,pack,g);bcase[array].append(display(r,mode,q,g,'160-explicit-scope-implementation'))
   if n==0:cold(mode,q,pack,r,g);cold_n+=1
 # Additional exact and fallback contract probes, independent of target metrics.
 technical=[('syntax-v150-numbered-referents','grammar'),('gram-v150-moga-mozhe','grammar'),('syntax-v150-modal-necessary','grammar'),('gram-v150-negative-future','grammar'),('usage-v150-zaimstvam','usage'),('punct-v150-letter-signature','punctuation'),('cap-v140-standalone-heading-table','capitalization'),('cap-v140-standalone-heading-table','formatting'),('https://beron.mon.bg/rechnik/1133','capitalization'),('1729','compounds'),('https://beron.mon.bg/rechnik/1729','usage'),('comp-v130-pr-script-word','compounds'),('usage-v130-purpose-cause','usage'),('3080','formatting'),('https://beron.mon.bg/rechnik/3080','usage'),('zqxvvzqxvv zzzqxxvzz',None),('Съкращение от А3 и ١٢',None),('Пунктуация: 10\u202f000 и ١٢','punctuation'),('📙 заглавие, знак – и 𝔅','formatting'),('описание на дума '+('пример '*80),None),('Как да използвам Нобелова награда и реч?','capitalization'),('when I omit part of a quotation',None)]
 for q,g in technical:
  for mode in ('classic','fielded'):
   r=actual(mode,q,pack,g);bcase['technical_cases'].append(display(r,mode,q,g,'technical-contract'))
   if q=='cap-v140-standalone-heading-table' and g=='formatting':assert not r['results'] and r['scope']['exact_reference_outside_scope']
 # Historical guard preserves the predeclared scope, not tuned to fixture outcomes.
 gates={}
 for mode in MODES:
  ds={v:tested[v]['results'][mode]['v150_delta'] for v,_,_ in CONFIG if v!='160'}
  criteria={'v150_top3_within_two':ds['150']['top3']>=-2,'v150_top5_within_two':ds['150']['top5']>=-2,'historical_net_top5_within_five':sum(d['top5'] for d in ds.values())>=-5,'individual_top5_within_three':min(d['top5'] for d in ds.values())>=-3,'negative_abstention_within_one_per_fixture':all(d['unrelated_rejected']>=-1 and d['ambiguous_rejected']>=-1 for d in ds.values())}
  fresh_mode=tested['160']['results'][mode];criteria['applicable_fresh_top3_within_two']=fresh_mode['fresh_applicable_current']['top3']>=fresh_mode['fresh_applicable_v150_baseline']['top3']-2;criteria['applicable_fresh_top5_within_two']=fresh_mode['fresh_applicable_current']['top5']>=fresh_mode['fresh_applicable_v150_baseline']['top5']-2
  gates[mode]={'passed':all(criteria.values()),'criteria':criteria,'net_top5_delta':sum(d['top5'] for d in ds.values())}
 new_sample=[x for x in fresh if x['targets'] and x.get('baseline_applicable') is False]
 assert len(new_sample)==18 and len({x['targets'][0] for x in new_sample})==18
 newnote_hits={x['targets'][0]:any(next(r for r in tested['160']['results'][m]['rows'] if r['query']==x['query'])['rank'] for m in MODES) for x in new_sample}
 union_top5=sum(newnote_hits.values())
 import math
 n=len(new_sample)
 misses=[{'target':x['targets'][0],'query':x['query'],'ranks':{m:next(r for r in tested['160']['results'][m]['rows'] if r['query']==x['query'])['rank'] for m in MODES}} for x in new_sample if not newnote_hits[x['targets'][0]]]
 fresh_gate={'new_queries_union_top5_at_least_ceil_5N_over_6':union_top5>=math.ceil(5*n/6),'classic_new_top5_at_least_ceil_N_over_2':tested['160']['results']['classic']['fresh_new_fact_only']['top5']>=math.ceil(n/2),'alternate_or_fused_new_top5_at_least_ceil_2N_over_3':max(tested['160']['results'][m]['fresh_new_fact_only']['top5'] for m in ('fielded','fused'))>=math.ceil(2*n/3),'all_modes_unrelated_abstain_at_least_3_of_4':all(tested['160']['results'][m]['metrics']['unrelated_rejected']>=3 for m in MODES)}
 report={'new_note_retrieval_gate':newnote_hits,'fresh_release_gate':fresh_gate,'new_queries_union_top5':union_top5,'new_queries_never_retrieved':misses,'all_retrieval_gates_passed':all(fresh_gate.values()) and all(g['passed'] for g in gates.values()),'status':'Fresh independent positive target coverage and repeated historical regression on expanded data; no route, rank algorithm or alias change after corpus freeze. Source checked by independent author, not proof of correct proofreading.','version':'0.16.0','protocol_sha256':sha(T/'V160-EVAL-PROTOCOL.md'),'evaluator_sha256':sha(__file__),'tested_files':fhash,'model_files_sha256':{f:sha(pack/f) for f in ('pack.json','passages.npy','tokenizer.json','model_quint8_avx2.onnx')},'old_v150_frozen_report_sha256':sha(P),'fused_preload_seconds':preload,'tests':tested,'historical_gates':gates,'cold_cli_exact_json_matches':cold_n,'all_context_gates_preserved':True,'fresh_scoped_implementation_cases':len(fresh),'technical_contract_probes_each_mode':len(technical),'browser_probe_count':sum(len(v) for v in bcase.values())}
 (T/'V160-RETRIEVAL-RESULT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (T/'V160-BROWSER-BACKEND-CASES.json').write_text(json.dumps({'status':'Actual Python backend rows for browser parity; not new independent evidence.','inputs_sha256':fhash,'retrieval_report_sha256':sha(T/'V160-RETRIEVAL-RESULT.json'),**bcase},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('HISTORICAL GATES',gates,'FRESH GATES',fresh_gate,'union',union_top5,'browser',report['browser_probe_count'],'cold CLI',cold_n,flush=True)
if __name__=='__main__':main()
