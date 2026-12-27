"""Matrix-only v0.19 stable: exact rank parity with v0.18, frozen diagnostic replay."""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess
from evaluate_v160_heldout import ROOT,T,sha,load,actual,display,cold
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent
F=T/'V190-HELDOUT-CASES.json';PREV=T/'V180-RETRIEVAL-RESULT.json';PB=T/'V180-BROWSER-BACKEND-CASES.json'
OLD_COMMIT='1110bb8c89487e07bbab3f12816ec9a256650bbf';MODES=('classic','fielded','fused')
INPUTS=('VERSION','references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','references/LANGUAGE-COVERAGE.json','references/AUTHORITY-SOURCES.json','references/BERON-COVERAGE.json','references/BERON-COVERAGE-v180.json','references/BERON-SOURCE-CROSSWALK.json','references/FACT-REVIEW-CHECKS.json','references/FACT-COVERAGE.json','data/intent.js','data/field-intent.js','scripts/intent.py','scripts/field_intent.py','scripts/semantic_intent.py','scripts/fact_coverage.py','scripts/bgref.py','scripts/mcp_server.py','scripts/source_authority.py','scripts/intent-web.js','scripts/field-intent-web.js','data/language-scope.js','data/cards.js','START.html','FACT-COVERAGE.html','tests/V190-ORIGINAL-AUTHOR.json','tests/V190-REPLACEMENTS.json','tests/V190-HELDOUT-CASES.json','tests/V190-STABLE-PROTOCOL.md','tests/V180-RETRIEVAL-RESULT.json','tests/V180-BROWSER-BACKEND-CASES.json')
def rec_ids(x):return [z['id']for z in x['results']]
def find_rank(ids,targets):return next((i+1 for i,t in enumerate(ids)if t in targets),None)
def prior_fresh(root,fixture,pack):
 code='''import sys,json,pathlib
root=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(root/'scripts'));import intent,semantic_intent
rows=json.load(open(sys.argv[2]))['cases'];out={}
for x in rows:
 if x['category']=='excluded_label':continue
 q=x['query'];out[x['id']]={'classic':intent.ask(q,ranking='classic'),'fielded':intent.ask(q,ranking='fielded'),'fused':semantic_intent.ask(q,sys.argv[3])}
print(json.dumps(out,ensure_ascii=False))'''
 return json.loads(subprocess.check_output([sys.executable,'-B','-c',code,str(root),str(fixture),str(pack)],cwd=root,timeout=180))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pack',required=True,type=Path);p.add_argument('--baseline-root',required=True,type=Path);p.add_argument('--freeze',required=True,type=Path);p.add_argument('--output-dir',required=True,type=Path);a=p.parse_args();pack=a.pack.resolve();prior=a.baseline_root.resolve();freeze=load(a.freeze);out=a.output_dir.resolve()
 assert freeze['evaluator_sha256']==sha(__file__) and freeze['fixture_sha256']==sha(F) and all(sha(ROOT/f)==digest for f,digest in freeze['tested_inputs'].items()) and all(sha(pack/f)==h for f,h in freeze['pack_sha256'].items())
 assert subprocess.check_output(['git','-C',str(prior),'rev-parse','HEAD'],text=True).strip()==OLD_COMMIT
 for n in ('references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','data/intent.js','data/field-intent.js','scripts/intent.py','scripts/field_intent.py','scripts/semantic_intent.py','scripts/intent-web.js','scripts/field-intent-web.js'):
  assert sha(prior/n)==sha(ROOT/n),(n,'production rank file changed')
 assert not hasattr(intent,'compare_ask')
 history=load(PREV);pb=load(PB);bkeys=('classic_cases','unscoped_cases','scoped_cases','scoped_classic_cases','technical_cases');browser={k:[] for k in bkeys};historical_det={k:0 for k in bkeys};cold_n=0
 for key in bkeys:
  for i,old in enumerate(pb[key]):
   mode=old['ranking']['requested'];q=old['query'];scope=old['scope'];r=actual(mode,q,pack,scope);new=display(r,mode,q,scope,old['fixture']);assert new==old,(key,i,q,mode,'legacy deterministic parity');browser[key].append(new);historical_det[key]+=1
   if i==0:cold(mode,q,pack,r,scope);cold_n+=1
 print('old exact deterministic backend parity',historical_det,flush=True)
 fused_n=0;semantic_intent._load(str(pack))
 for version,ds in history['tests'].items():
  for i,old in enumerate(ds['results']['fused']['rows']):
   q=old['query'];r=actual('fused',q,pack);shown=display(r,'fused',q,None,version);assert all(shown[k]==old[k]for k in ('ranked','assessment','status','scope_metadata','ranking')) and r.get('semantic',{}).get('status')==old.get('semantic_status'),(version,i,q,'E5 parity');fused_n+=1
   if i==0:cold('fused',q,pack,r);cold_n+=1
 print('old exact E5 parity',fused_n,flush=True)
 cases=load(F)['cases'];oldfresh=prior_fresh(prior,F,pack);fresh=[];fresh_cold=0
 for idx,c in enumerate(cases):
  if c['category']=='excluded_label':continue
  q=c['query'];targets=c['expect'];mode_rows={}
  for m in MODES:
   r=intent.ask(q,ranking=m) if m!='fused' else semantic_intent.ask(q,str(pack));assert r==oldfresh[c['id']][m],(c['id'],m,'fresh prior parity');ids=rec_ids(r);a0=r['assessment'];assert a0['requires_context_verification'] and not a0['automatic_edit_authorized'] and not a0['normative_correctness_assessed'];mode_rows[m]={'rank':find_rank(ids,targets),'ids':ids,'assessment':a0}
   if m!='fused':browser['classic_cases'if m=='classic' else 'unscoped_cases'].append(display(r,m,q,None,'190-reviewed-fixture-replay'))
  for m in ('classic','fielded'):
   if c['group']:
    rr=actual(m,q,pack,c['group']);browser['scoped_classic_cases'if m=='classic' else 'scoped_cases'].append(display(rr,m,q,c['group'],'190-explicit-scope-implementation'))
  fresh.append({'id':c['id'],'category':c['category'],'query':q,'targets':targets,'results':mode_rows})
 pos=[r for r in fresh if r['category']=='positive'];neg=[r for r in fresh if r['category']=='unrelated'];amb=[r for r in fresh if r['category']=='ambiguous'];assert len(pos)==18 and len(neg)==len(amb)==4 and len(fresh)==27
 metrics={m:{'top1':sum(r['results'][m]['rank']==1 for r in pos),'top3':sum(bool(r['results'][m]['rank'] and r['results'][m]['rank']<=3)for r in pos),'top5':sum(bool(r['results'][m]['rank'] and r['results'][m]['rank']<=5)for r in pos),'unrelated_raw_rejected':sum(not r['results'][m]['ids']for r in neg),'ambiguous_raw_rejected':sum(not r['results'][m]['ids']for r in amb)}for m in MODES}
 assert sum(historical_det.values())==1270 and fused_n==551 and len(oldfresh)==27
 report={'edition':'0.19.0','status':'Matrix-only stable; all old rank formulas/files exact. Replay of the pre-output v0.19 diagnostic fixture, not a new independent confirmation or retrieval improvement. Failed comparison experiment is not included in production.','freeze_sha256':sha(a.freeze),'fixture_sha256':sha(F),'prior_report_sha256':sha(PREV),'prior_browser_backend_sha256':sha(PB),'prior_exact_deterministic':historical_det,'prior_exact_fused':fused_n,'prior_exact_fresh_by_mode':{m:len(oldfresh)for m in MODES},'cold_json_checks':cold_n,'all_parity_passed':True,'fresh_metrics':metrics,'fresh_rows':fresh,'excluded_before_execution':['v190-16'],'positive_headline_denominator':18,'all_no_edit_no_verdict_context_gates_preserved':True,'tested_inputs':freeze['tested_inputs'],'pack_sha256':freeze['pack_sha256']}
 out.mkdir(exist_ok=True,parents=True);rp=out/'V190-STABLE-PARITY.json';rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');(out/'V190-STABLE-BROWSER-BACKEND-CASES.json').write_text(json.dumps({'status':'Actual stable Python backend comparison with historical parity and reviewed fixture replay.','inputs_sha256':freeze['tested_inputs'],'retrieval_report_sha256':sha(rp),**browser},ensure_ascii=False,indent=2)+'\n');print('STABLE PARITY PASS',metrics,'browser cases',sum(len(v)for v in browser.values()),'cold',cold_n,flush=True)
if __name__=='__main__':main()
