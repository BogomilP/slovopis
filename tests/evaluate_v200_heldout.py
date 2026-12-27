"""Frozen v0.20 source-scope closure retrieval, comparing exact stable v0.19."""
from pathlib import Path
import argparse,sys,subprocess,time,json
from evaluate_v160_heldout import ROOT,T,MODES,sha,load,actual,display,cold,summarize
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent,fact_coverage
F=T/'V200-HELDOUT-CASES.json';P=T/'V200-EVAL-PROTOCOL.md'
FS='486c12530fab8f9e4075e354450c60ed50bac70cb3f727783c7a109ab92fd276';PS='7aaae86fbf510bdb6431c89a959e5d166afbd43165ce463f268253c27501513e'
NEW='c2657809d9dd0094ced11a956a252d87fb835506c7e9f4a2ef544d45e1d6f760';OLD='4e9b7bfef2aa06ed0d6841d9a7095c5055e49c123eb3d07239eb4e682b16a807';OLDV='4838be39bf96b8f00f74aa39d5716a22f27b36e5e8665f20c984cc997c8e6427'
OLDREV='d281a3916c9f259736f65a976ba0795421bdde6c'
KEYS=('top1','top3','top5','unrelated_rejected','ambiguous_rejected')
RANK_FILES=('scripts/intent.py','scripts/field_intent.py','scripts/semantic_intent.py','scripts/intent-web.js','scripts/field-intent-web.js','references/core-intent-routes.json','references/formatting-intent-routes.json')
INPUTS=('VERSION','references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','references/LANGUAGE-COVERAGE.json','references/AUTHORITY-SOURCES.json','references/BERON-COVERAGE.json','references/FACT-REVIEW-CHECKS.json','references/FACT-COVERAGE.json','references/FACT-CLOSURE-v200.json','references/MORPHOSYNTAX-AUTHORITY-AUDIT.json','references/V200-EDITORIAL-REVIEW.json','references/BERON-SOURCE-CROSSWALK.json','data/intent.js','data/field-intent.js','scripts/fact_coverage.py','scripts/bgref.py','scripts/mcp_server.py','scripts/source_authority.py','scripts/beron_coverage.py','data/language-scope.js','data/cards.js','START.html','FACT-COVERAGE.html','tests/V200-FRESH-AUTHOR.json','tests/V200-REPLACEMENT-BATCH.json','tests/V200-BRANCH-PROBES.json','tests/V200-HELDOUT-CASES.json','tests/V200-EVAL-PROTOCOL.md','tests/V180-RETRIEVAL-RESULT.json','tests/V190-STABLE-PARITY.json',*RANK_FILES)
def prior_fresh(root,pack):
 code="""import sys,json,pathlib
root=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(root/'scripts'));import intent,semantic_intent
out={}
for x in json.load(open(sys.argv[3]))['cases']:
 if x['category']=='new_positive':continue
 q=x['query'];out[x['id']]={}
 for mode in ('classic','fielded','fused'):
  r=semantic_intent.ask(q,sys.argv[2]) if mode=='fused' else intent.ask(q,ranking='fielded' if mode=='fielded' else None);a=r['assessment'];items=r['results']
  assert a['requires_context_verification'] and not a['normative_correctness_assessed'] and not a['automatic_edit_authorized']
  out[x['id']][mode]={'query':q,'targets':x['expect'],'category':x['category'],'rank':next((i+1 for i,c in enumerate(items)if c['id']in x['expect']),None),'rejected':not items if not x['expect'] else None,'ranked':[dict(id=i['id'],url=i['url'],score=i['score'],confidence=i['confidence'])for i in items],'assessment':a}
print(json.dumps(out,ensure_ascii=False))"""
 return json.loads(subprocess.check_output([sys.executable,'-B','-c',code,str(root),str(pack),str(F)],cwd=root,timeout=240))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pack',required=True,type=Path);p.add_argument('--baseline-root',required=True,type=Path);p.add_argument('--baseline-pack',required=True,type=Path);p.add_argument('--freeze',required=True,type=Path);p.add_argument('--output-dir',required=True,type=Path);a=p.parse_args()
 pack=a.pack.resolve();prior=a.baseline_root.resolve();old_pack=a.baseline_pack.resolve();freeze=load(a.freeze);out=a.output_dir.resolve()
 assert sha(F)==FS and sha(P)==PS and sha(ROOT/'references/editorial-cards.json')==NEW and sha(prior/'references/editorial-cards.json')==OLD and sha(old_pack/'passages.npy')==OLDV
 assert subprocess.check_output(['git','-C',str(prior),'rev-parse','HEAD'],text=True).strip()==OLDREV
 assert all(sha(ROOT/f)==sha(prior/f)for f in RANK_FILES)
 assert freeze['fixture_sha256']==FS and freeze['protocol_sha256']==PS and freeze['evaluator_sha256']==sha(__file__) and all(sha(ROOT/f)==h for f,h in freeze['tested_inputs'].items()) and all(sha(pack/f)==h for f,h in freeze['pack_sha256'].items())
 assert (ROOT/'VERSION').read_text().strip()=='0.20.0'
 cards=load(ROOT/'references/editorial-cards.json');byid={c['id']:c for c in cards};ids=set(byid);assert len(ids)==637
 fresh=load(F);cases=fresh['cases'];branches=fresh['technical_probes'];assert len(cases)==26 and len(branches)==4
 assert [sum(x['category']==k and x['novelty_headline_eligible'] for x in cases)for k in ('new_positive','old_positive','unrelated','ambiguous')]==[10,7,4,4]
 assert {x['id']for x in cases if not x['novelty_headline_eligible']}=={'v200-17'}
 prior_rows=prior_fresh(prior,old_pack);hist=load(T/'V180-RETRIEVAL-RESULT.json')['tests'];old190=load(T/'V190-STABLE-PARITY.json');hist190=old190['fresh_rows']
 browser={k:[] for k in ('classic_cases','unscoped_cases','scoped_cases','scoped_classic_cases','technical_cases')};cold_n=0
 start=time.perf_counter();semantic_intent._load(str(pack));preload=round(time.perf_counter()-start,3)
 def rankrow(x,mode,ver,scope=None):
  nonlocal cold_n
  q=x['query'];targets=x['targets'];r=actual(mode,q,pack,scope);shown=display(r,mode,q,scope,ver);ranked=shown['ranked']
  if mode=='classic':
   ex=intent.ask(q,scope=scope,ranking='classic');assert {k:v for k,v in ex.items()if k!='ranking'}==r
  row={'id':x.get('id'),'query':q,'targets':targets,'category':x['category'],'rank':next((i+1 for i,c in enumerate(ranked)if c['id'] in targets),None),'rejected':not ranked if not targets else None,'novelty_headline_eligible':x.get('novelty_headline_eligible',True),**{k:v for k,v in shown.items()if k not in ('fixture','query','scope')},'semantic_status':r.get('semantic',{}).get('status')}
  return row,shown,r
 reports={}
 for v in ('200',*hist.keys(),'190'):
  if v=='200':rows=[dict(x,targets=x['expect'])for x in cases]
  elif v=='190':rows=[dict(x,novelty_headline_eligible=True)for x in hist190]
  else:rows=hist[v]['results']['classic']['rows']
  assert all(set(r['targets'])<=ids for r in rows)
  results={}
  for mode in MODES:
   got=[];begin=time.perf_counter()
   for idx,x in enumerate(rows):
    row,shown,r=rankrow(x,mode,v);got.append(row)
    if mode!='fused':browser['classic_cases'if mode=='classic'else'unscoped_cases'].append(shown)
    if idx==0:cold(mode,x['query'],pack,r);cold_n+=1
   m=summarize([x for x in got if x['novelty_headline_eligible']]);m['elapsed_warm_seconds']=round(time.perf_counter()-begin,3)
   sub={'metrics':m,'rows':got}
   if v=='200':
    for k in ('new_positive','old_positive','unrelated','ambiguous'):sub[k]=summarize([x for x in got if x['category']==k and x['novelty_headline_eligible']])
    p0=[prior_rows[x['id']][mode]for x in cases if x['category']!='new_positive' and x['novelty_headline_eligible']]
    sub['v190_fresh_prior_metrics']={k:summarize([x for x in p0 if x['category']==k])for k in ('old_positive','unrelated','ambiguous')}
    sub['v190_fresh_prior_rows']=p0
   else:
    if v=='190':
     oldm=dict(old190['fresh_metrics'][mode]);oldm.update(unrelated_rejected=oldm['unrelated_raw_rejected'],ambiguous_rejected=oldm['ambiguous_raw_rejected'])
    else:oldm=hist[v]['results'][mode]['metrics']
    sub['v190_delta']={k:m[k]-oldm[k]for k in KEYS}
   results[mode]=sub;print(v,mode,{k:m[k]for k in KEYS},sub.get('v190_delta'),flush=True)
  reports[v]={'results':results,'status':'independent frozen source-targeted prompts'if v=='200'else'historical repeated regression'}
 # Scoped exact routes and extra branches are implementation checks, not novel generalization.
 groups=load(ROOT/'references/LANGUAGE-COVERAGE.json')['groups']
 for x in cases+branches:
  if x['group'] is None:continue
  assert set(x['expect'])<=set(groups[x['group']]['card_ids'])
  for mode in ('classic','fielded'):
   _,shown,r=rankrow(dict(x,targets=x['expect']),mode,'200-explicit-scope',x['group']);browser['scoped_classic_cases'if mode=='classic'else'scoped_cases'].append(shown)
 exact_checks=[]
 for c in cards[626:]:
  g=next(k for k,v in groups.items()if c['id']in v['card_ids'])
  for q in [c['id'],c['url'],*c.get('supporting_urls',[])]:
   ledger=fact_coverage.lookup(q)['results'];exact_ok=any(z.get('id')==c['id']for z in ledger)
   for mode in ('classic','fielded'):
    r=actual(mode,q,pack,g);s=display(r,mode,q,g,'200-exact-source-contract');browser['technical_cases'].append(s)
    exact_checks.append({'card_id':c['id'],'query':q,'mode':mode,'rank_ids':[z['id']for z in r['results']],'passed':exact_ok and any(z['id']==c['id']for z in r['results'])})
 diagnostics={}
 for mode in MODES:
  diagnostics[mode]=[rankrow(dict(x,targets=x['expect']),mode,'200-technical-branch')[0]for x in branches]
 bymode={m:{r['id']:r for r in reports['200']['results'][m]['rows']}for m in MODES};new=[x for x in cases if x['category']=='new_positive']
 newhits={x['id']:any(bymode[m][x['id']]['rank'] is not None and bymode[m][x['id']]['rank']<=5 for m in MODES)for x in new}
 freshg={'union_new_top5_at_least_9':sum(newhits.values())>=9,'classic_new_at_least_5':reports['200']['results']['classic']['new_positive']['top5']>=5,'alternative_new_at_least_7':max(reports['200']['results'][m]['new_positive']['top5']for m in ('fielded','fused'))>=7,'exact_cards_and_sources':all(r['passed']for r in exact_checks)}
 gates={}
 for mode in MODES:
  ds=reports['200']['results'][mode];prev=ds['v190_fresh_prior_metrics'];delta={v:reports[v]['results'][mode]['v190_delta']for v in [*hist.keys(),'190']}
  g={'unrelated_floor_and_prior':ds['unrelated']['unrelated_rejected']>=max(2,prev['unrelated']['unrelated_rejected']),'ambiguous_within_one':ds['ambiguous']['ambiguous_rejected']>=prev['ambiguous']['ambiguous_rejected']-1,'old_top3_within_two':ds['old_positive']['top3']>=prev['old_positive']['top3']-2,'old_top5_within_two':ds['old_positive']['top5']>=prev['old_positive']['top5']-2,'historical_net_top5_within_three':sum(z['top5']for z in delta.values())>=-3,'each_historical_top5_within_two':all(z['top5']>=-2 for z in delta.values()),'historical_negative_within_one':all(z['unrelated_rejected']>=-1 and z['ambiguous_rejected']>=-1 for z in delta.values()),'v190_top3_top5_within_two':delta['190']['top3']>=-2 and delta['190']['top5']>=-2}
  gates[mode]={'criteria':g,'passed':all(g.values()),'historical_net_top5_delta':sum(z['top5']for z in delta.values())}
 passed=all(freshg.values()) and all(g['passed']for g in gates.values())
 report={'version':'0.20.0','status':'Pre-output frozen source-targeted retrieval and repeated regression; not correctness or automatic edit validation. No post-output tuning.','freeze_sha256':sha(a.freeze),'fixture_sha256':FS,'protocol_sha256':PS,'evaluator_sha256':sha(__file__),'tested_files':freeze['tested_inputs'],'model_files_sha256':freeze['pack_sha256'],'fused_preload_seconds':preload,'tests':reports,'fresh_gate':freshg,'new_target_union_top5':sum(newhits.values()),'new_queries_top5_union_hits':newhits,'historical_gates':gates,'exact_card_source_checks':exact_checks,'technical_branch_natural_query_diagnostics':diagnostics,'all_context_gates_preserved':True,'cold_cli_exact_json_matches':cold_n,'all_retrieval_gates_passed':passed,'browser_probe_count':sum(len(v)for v in browser.values())}
 out.mkdir(exist_ok=True,parents=True);rp=out/'V200-RETRIEVAL-RESULT.json';rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');(out/'V200-BROWSER-BACKEND-CASES.json').write_text(json.dumps({'status':'Actual Python backend comparison, not separate generalization evidence.','inputs_sha256':freeze['tested_inputs'],'retrieval_report_sha256':sha(rp),**browser},ensure_ascii=False,indent=2)+'\n')
 print('FINAL GATE',passed,freshg,gates,'browser',report['browser_probe_count'],flush=True)
 if not passed:raise SystemExit(2)
if __name__=='__main__':main()
