"""Frozen v0.18 factual source-led additions. No ranking changes, no test-guided tuning."""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess,time
from evaluate_v160_heldout import (ROOT,T,MODES,INPUTS,CONFIG,sha,load,canon,cat,actual,display,cold,summarize)
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent
F=T/'V180-HELDOUT-CASES.json';PROTOCOL=T/'V180-EVAL-PROTOCOL.md';P=T/'V170-RETRIEVAL-RESULT.json'
FRESH_SHA='25085ce2ff9a0d39b77383cc771c42e806f60772ee7e6ce39dfc065f97a079a7'
PROTOCOL_SHA='1a6aacb8166dce86aa6566e8cd4189d5a086f7e241ac84050306aac9465b0204'
OLD_REPORT_SHA='e5b5433cecbce3e7284c5ca7359a8abdebf2902ee21ed231987fd6f9bb5dea2e'
OLD_SHA='48614ed11835f14fa7d323abbdde1da7845a54b3a17ff209c4de158d5c741883'
NEW_SHA='4e9b7bfef2aa06ed0d6841d9a7095c5055e49c123eb3d07239eb4e682b16a807'
OLD_VECTOR='f6426803c7beb7378cc1f4bee8b96251168ab3d04707539c72400fbce42c8abf'
NEW_VECTOR='4838be39bf96b8f00f74aa39d5716a22f27b36e5e8665f20c984cc997c8e6427'
INPUTS=INPUTS+('references/BERON-COVERAGE.json','references/CORRECTION-EPOCH-v170.json','references/BERON-TARGETED-OBSERVATION-v170.json','references/AUTHORITY-SOURCES.json','references/COVERAGE-AREAS.json','references/core-intent-routes.json','references/formatting-intent-routes.json','scripts/field-intent-web.js','data/language-scope.js','data/cards.js','START.html','references/CURATED-CASE-APPEND-v180.json','references/V180-EDITORIAL-REVIEW.json','references/BERON-COVERAGE-v170.json','references/AUTHORITY-SOURCES-v170.json','tests/V180-ORIGINAL-AUTHOR.json','tests/V180-REPLACEMENTS.json')
CONFIG=[('170','V170-HELDOUT-CASES.json',(24,4,4)),*CONFIG]
METRICS=('top1','top3','top5','unrelated_rejected','ambiguous_rejected')
def prior_baseline(root,pack):
 code='''import sys,json,pathlib
root=pathlib.Path(sys.argv[1]);pack=sys.argv[2];cases=json.load(open(sys.argv[3]))['cases'];sys.path.insert(0,str(root/'scripts'))
import intent,semantic_intent
out={}
for mode in ('classic','fielded','fused'):
 rows=[]
 for x in cases:
  if x['category'] not in ('old_positive','unrelated','ambiguous'):continue
  q=x['query'];r=semantic_intent.ask(q,pack) if mode=='fused' else intent.ask(q,ranking='fielded' if mode=='fielded' else None);a=r['assessment'];items=r['results']
  assert a['requires_context_verification'] and not a['normative_correctness_assessed'] and not a['automatic_edit_authorized']
  rows.append(dict(id=x['id'],query=q,targets=x['expect'],category=x['category'],rank=next((i+1 for i,c in enumerate(items) if c['id'] in x['expect']),None),rejected=not items if not x['expect'] else None,ranked=[dict(id=i['id'],url=i['url'],score=i['score'],confidence=i['confidence']) for i in items],assessment=a,semantic_status=r.get('semantic',{}).get('status')))
 out[mode]=rows
print(json.dumps(out,ensure_ascii=False))'''
 return json.loads(subprocess.check_output([sys.executable,'-B','-c',code,str(root),str(pack),str(F)],cwd=root,timeout=180))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pack',required=True,type=Path);p.add_argument('--baseline-root',required=True,type=Path);p.add_argument('--baseline-pack',required=True,type=Path);p.add_argument('--freeze',required=True,type=Path);p.add_argument('--output-dir',required=True,type=Path);a=p.parse_args()
 pack=a.pack.resolve();prior=a.baseline_root.resolve();old_pack=a.baseline_pack.resolve();out=a.output_dir.resolve()
 freeze=load(a.freeze);assert sha(F)==FRESH_SHA and sha(PROTOCOL)==PROTOCOL_SHA and sha(P)==OLD_REPORT_SHA
 assert sha(ROOT/'references/editorial-cards.json')==NEW_SHA and sha(prior/'references/editorial-cards.json')==OLD_SHA
 assert sha(pack/'passages.npy')==NEW_VECTOR and sha(old_pack/'passages.npy')==OLD_VECTOR
 assert (prior/'VERSION').read_text().strip()=='0.17.0' and (ROOT/'VERSION').read_text().strip()=='0.18.0'
 assert subprocess.check_output(['git','-C',str(prior),'rev-parse','HEAD'],text=True).strip()=='d6ccdd09bb1f054d9e7ed1db86974aab487e84c4'
 assert all(sha(ROOT/f)==v for f,v in freeze['tested_inputs'].items()) and freeze['evaluator_sha256']==sha(__file__) and freeze['fixture_sha256']==FRESH_SHA
 assert all(sha(pack/f)==h for f,h in freeze['pack_sha256'].items())
 ids={x['id']for x in load(ROOT/'references/editorial-cards.json')};assert len(ids)==626
 fresh_cases=load(F)['cases'];groups=load(ROOT/'references/LANGUAGE-COVERAGE.json')['groups'];assert len(fresh_cases)==28
 assert [sum(x['category']==k for x in fresh_cases)for k in ('candidate_positive','candidate_targeted_diagnostic','old_positive','unrelated','ambiguous')]==[11,1,8,4,4]
 assert all(set(x['expect'])<=ids for x in fresh_cases);assert {x['id']for x in fresh_cases if not x['novelty_headline_eligible']}=={'v180-10'}
 fhash={f:sha(ROOT/f)for f in INPUTS};old=load(P)['tests'];baseline=prior_baseline(prior,old_pack)
 bcase={'classic_cases':[],'unscoped_cases':[],'scoped_cases':[],'scoped_classic_cases':[],'technical_cases':[]};tested={};cold_n=0
 start=time.perf_counter();semantic_intent._load(str(pack));preload=round(time.perf_counter()-start,3)
 for ver,filename,expected in [('180',F.name,None),*CONFIG]:
  cases=load(T/filename)['cases'];fresh=ver=='180';typed=ver in ('180','170');rows_f=lambda x:x['expect'] if typed else x['targets']
  assert all(set(rows_f(x))<=ids for x in cases)
  if not fresh:assert tuple(sum((('positive' if r['expect'] else r['category']) if typed else cat(r))==c for r in cases)for c in ('positive','unrelated','ambiguous'))==expected
  ds={'status':'Previously frozen original source-targeted fixture; one source-close diagnostic excluded from novelty headlines' if fresh else 'Historical repeated regression (not independent)','fixture_sha256':sha(T/filename),'results':{}}
  for mode in MODES:
   rows=[];begin=time.perf_counter()
   for idx,x in enumerate(cases):
    q=x['query'];targets=rows_f(x);r=actual(mode,q,pack);shown=display(r,mode,q,None,ver);ranked=shown['ranked'];category=x['category'] if typed else cat(x)
    row={'query':q,'targets':targets,'category':category,'rank':next((i+1 for i,c in enumerate(ranked) if c['id'] in targets),None),'rejected':not ranked if not targets else None,**{k:v for k,v in shown.items() if k not in ('fixture','query','scope')},'semantic_status':r.get('semantic',{}).get('status')}
    if typed:row['id']=x['id'];row['novelty_headline_eligible']=x['novelty_headline_eligible']
    rows.append(row)
    if mode=='classic':
     explicit=intent.ask(q,ranking='classic');assert {k:v for k,v in explicit.items() if k!='ranking'}==r;bcase['classic_cases'].append(shown)
    elif mode=='fielded':bcase['unscoped_cases'].append(shown)
    if idx==0:cold(mode,q,pack,r);cold_n+=1
   metrics=summarize([r for r in rows if not typed or r['novelty_headline_eligible']]);metrics['elapsed_warm_seconds']=round(time.perf_counter()-begin,3)
   result={'metrics':metrics,'rows':rows}
   if fresh:
    for key in ('candidate_positive','candidate_targeted_diagnostic','old_positive','unrelated','ambiguous'):
     result[key]=summarize([r for r in rows if r['category']==key])
    prior_rows=baseline[mode];applicable=[r for r in rows if r['category'] in ('old_positive','unrelated','ambiguous')];assert all(x['id']==y['id'] and x['query']==y['query'] and x['targets']==y['targets']for x,y in zip(applicable,prior_rows)) and len(applicable)==len(prior_rows)==16
    result['v170_fresh_applicable_rows']=prior_rows;result['v170_old_positive_metrics']=summarize([x for x in prior_rows if x['category']=='old_positive'])
   else:
    earlier=old[ver]['results'][mode];assert len(earlier['rows'])==len(rows) and all(x['query']==y['query'] and x['targets']==y['targets']for x,y in zip(earlier['rows'],rows));result['v170_baseline_metrics']={k:earlier['metrics'][k] for k in METRICS};result['v170_delta']={k:metrics[k]-earlier['metrics'][k]for k in METRICS}
   ds['results'][mode]=result;print(ver,mode,metrics,result.get('v170_delta'),flush=True)
  tested[ver]=ds
 # Exact/explicit scope implementation probes, never additional generalization evidence.
 for n,x in enumerate(fresh_cases):
  q=x['query'];g=x['group'];assert g is None or g in groups
  if x['expect'] and g:assert set(x['expect'])<=set(groups[g]['card_ids'])
  for mode,key in [('classic','scoped_classic_cases'),('fielded','scoped_cases')]:
   r=actual(mode,q,pack,g);bcase[key].append(display(r,mode,q,g,'180-explicit-context-scope'))
   if n==0:cold(mode,q,pack,r,g);cold_n+=1
 cards=load(ROOT/'references/editorial-cards.json');byid={x['id']:x for x in cards};technical=[]
 for card in [byid['tag'],byid['gram-v110-article-direct-address'],*cards[614:]]:
  ident=card['id'];g=next(k for k,v in groups.items() if ident in v['card_ids']);technical.append((ident,g))
  for url in [card['url'],*card.get('supporting_urls',[])]:technical.append((url,g))
 technical.extend([('tag','formatting'),('tag','grammar'),('https://beron.mon.bg/rechnik/840','formatting'),('cap-v140-standalone-heading-table','formatting'),('3080','formatting'),('https://beron.mon.bg/rechnik/3520','usage'),('https://beron.mon.bg/rechnik/1729','usage'),('https://beron.mon.bg/rechnik/1133','capitalization'),('when I omit part of a quotation',None),('Съкращение от А3 и ١٢',None),('Пунктуация: 10\u202f000 и ١٢','punctuation'),('📙 знак – и 𝔅','formatting'),('zqxvvzqxvv zzzqxxvzz',None),('описание на дума '+('пример '*80),None)])
 technical=list(dict.fromkeys(technical))
 for q,g in technical:
  for mode in ('classic','fielded'):
   r=actual(mode,q,pack,g);bcase['technical_cases'].append(display(r,mode,q,g,'technical-contract'))
 # Gate as frozen; include diagnostic separately and no retuning/replacements.
 newrows=[x for x in fresh_cases if x['category']=='candidate_positive'];by_mode={m:{r['id']:r for r in tested['180']['results'][m]['rows']} for m in MODES};new_hits={x['id']:any(by_mode[m][x['id']]['rank'] is not None and by_mode[m][x['id']]['rank']<=5 for m in MODES) for x in newrows};corr_hits={x['id']:any(by_mode[m][x['id']]['rank'] is not None and by_mode[m][x['id']]['rank']<=5 for m in MODES) for x in fresh_cases if x['category']=='candidate_targeted_diagnostic'}
 missed=[{'id':x['id'],'targets':x['expect'],'query':x['query'],'ranks':{m:by_mode[m][x['id']]['rank'] for m in MODES}} for x in newrows if not new_hits[x['id']]];union=sum(new_hits.values())
 fresh_gate={'new_queries_union_top5_at_least_10':union>=10,'classic_new_top5_at_least_6':tested['180']['results']['classic']['candidate_positive']['top5']>=6,'alternative_new_top5_at_least_8':max(tested['180']['results'][m]['candidate_positive']['top5']for m in ('fielded','fused'))>=8,'source_close_diagnostic_seen_top5':all(corr_hits.values()),'all_modes_unrelated_rejected_at_least_3_of_4':all(tested['180']['results'][m]['unrelated']['unrelated_rejected']>=3 for m in MODES)}
 historical={}
 for mode in MODES:
  deltas={v:tested[v]['results'][mode]['v170_delta']for v,_,_ in CONFIG};current=tested['180']['results'][mode]['old_positive'];previous=tested['180']['results'][mode]['v170_old_positive_metrics'];criteria={'v170_top3_within_two':deltas['170']['top3']>=-2,'v170_top5_within_two':deltas['170']['top5']>=-2,'historical_net_top5_within_five':sum(d['top5']for d in deltas.values())>=-5,'individual_top5_within_three':min(d['top5']for d in deltas.values())>=-3,'negative_abstention_within_one_per_fixture':all(d['unrelated_rejected']>=-1 and d['ambiguous_rejected']>=-1 for d in deltas.values()),'eight_untouched_old_top3_within_two':current['top3']>=previous['top3']-2,'eight_untouched_old_top5_within_two':current['top5']>=previous['top5']-2}
  historical[mode]={'passed':all(criteria.values()),'criteria':criteria,'net_top5_delta':sum(d['top5']for d in deltas.values())}
 passed=all(fresh_gate.values()) and all(x['passed']for x in historical.values());report={'status':'Frozen source-targeted validation; not random-population accuracy nor editing correctness. Source-close diagnostic not independent.','version':'0.18.0','fixture_sha256':FRESH_SHA,'protocol_sha256':PROTOCOL_SHA,'freeze_sha256':sha(a.freeze),'evaluator_sha256':sha(__file__),'tested_files':fhash,'model_files_sha256':freeze['pack_sha256'],'old_v170_frozen_report_sha256':OLD_REPORT_SHA,'fused_preload_seconds':preload,'tests':tested,'fresh_release_gate':fresh_gate,'diagnostic_query_gate':corr_hits,'new_note_retrieval_gate':new_hits,'new_queries_union_top5':union,'new_queries_never_retrieved':missed,'historical_gates':historical,'all_retrieval_gates_passed':passed,'cold_cli_exact_json_matches':cold_n,'all_context_gates_preserved':True,'fresh_scoped_implementation_cases':len(fresh_cases),'technical_contract_probes_each_mode':len(technical),'browser_probe_count':sum(len(v)for v in bcase.values())}
 out.mkdir(exist_ok=True,parents=True);rp=out/'V180-RETRIEVAL-RESULT.json';rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(out/'V180-BROWSER-BACKEND-CASES.json').write_text(json.dumps({'status':'Actual Python backend rows for browser parity; not new independent evidence.','inputs_sha256':fhash,'retrieval_report_sha256':sha(rp),**bcase},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('HISTORICAL GATES',historical,'FRESH GATES',fresh_gate,'union',union,'browser',report['browser_probe_count'],'cold CLI',cold_n,flush=True)
 if not passed:raise SystemExit(2)
if __name__=='__main__':main()
