"""Evaluate frozen original and repeated/development natural-language fixtures.
Uses the actual installed offline intent and E5 functions, verifies model-active
or model-abstained metadata for every fused query, and samples cold CLI parity.
Warm batch timings exclude import startup and should not be compared to cold CLI
benchmarks. No model download, tuning, network, or external provider calls.
Run using local E5-capable Python: python -B tests/evaluate_v110_heldout.py --pack /absolute/verified/pack
"""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
TESTS=ROOT/'tests'
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pack',required=True,type=Path);args=p.parse_args();pack=args.pack.resolve()
 filehash={f:sha(ROOT/f) for f in ['references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','references/LANGUAGE-COVERAGE.json','data/cards.js','data/intent.js','scripts/bgref.py','scripts/intent.py','scripts/semantic_intent.py']}
 modelhash={f:sha(pack/f) for f in ['pack.json','passages.npy','tokenizer.json','model_quint8_avx2.onnx']}
 ids={c['id'] for c in json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))};assert len(ids)==530
 config=[('110','V110-HELDOUT-CASES.json','V110-HELDOUT-RESULT.json','independent frozen held-out; no caller scope in this report',(36,8,6),False),('100','V100-HELDOUT-CASES.json','V110-V100-REGRESSION.json','repeated historical regression; not independent',(38,8,6),False),('090','V090-HELDOUT-CASES.json','V110-V090-REGRESSION.json','repeated historical regression; not independent',(34,6,3),False),('080','V080-HELDOUT-CASES.json','V110-V080-REGRESSION.json','repeated historical regression; not independent',(28,6,2),False),('070','V070-HELDOUT-CASES.json','V110-V070-REGRESSION.json','repeated historical regression; not independent',(23,4,0),False),('060','V060-HELDOUT-CASES.json','V110-V060-REGRESSION.json','repeated historical regression; not independent',(21,4,0),False),('050','V050-HELDOUT-CASES.json','V110-V050-REGRESSION.json','repeated historical regression; not independent',(24,4,0),False),('dev','V080-RETRIEVAL-DEV-CASES.json','V110-DEV-CURRENT-RESULT.json','development-only current diagnostic; not independent',(24,8,4),False),('110-scoped','V110-HELDOUT-CASES.json','V110-SCOPED-HELDOUT-RESULT.json','same independent frozen prompts repeated with an explicit caller-provided thematic scope; scope itself not inferred',(36,8,6),True)]
 assert sha(TESTS/config[0][1])=='239daee47d2bf3ead76579f7c8314d1cf1083b1c2c10a6490bc365482967fb5a';assert modelhash['passages.npy']=='95a5bf9340678a4004a5d9edc574020a1cb2fa74b32b3f86d04ef2f8be4ca697'
 registry=json.loads((ROOT/'references/LANGUAGE-COVERAGE.json').read_text(encoding='utf-8'))['groups']
 # Preload validated local model before every timed fixture; no test query involved.
 begin=time.perf_counter();semantic_intent._load(str(pack));preload=round(time.perf_counter()-begin,3)
 for version,filename,output,status,expected,scoped in config:
  fixture=TESTS/filename;data=json.loads(fixture.read_text(encoding='utf-8'));cases=data['cases'];assert all(set(c['targets'])<=ids for c in cases)
  assert (sum(bool(c['targets']) for c in cases),sum(not c['targets'] and c['category']!='ambiguous' for c in cases),sum(not c['targets'] and c['category']=='ambiguous' for c in cases))==expected
  report={'status':status,'design':data['design'],'heldout_case_sha256':sha(fixture),'scoring_script_sha256':sha(__file__),'tested_files':filehash,'verified_model_files':modelhash,'timing_method':'Warm in-process batch after local E5 preload; sampled cold CLI parity excluded. Not comparable to earlier cold per-process timing.','setup_seconds':preload,'results':{}}
  for mode in ['deterministic','fused']:
   rows=[];sample=None;begin=time.perf_counter()
   for c in cases:
    q=c['query'];scope=c['intended_scope'] if scoped else None;result=intent.ask(q,scope=scope) if mode=='deterministic' else semantic_intent.ask(q,str(pack),strategy='fused',scope=scope)
    sm=result.get('semantic',{});items=result['results']
    if mode=='fused':assert sm.get('status') in ('active','abstained') and sm.get('model')==semantic_intent.MODEL_ID and sm.get('revision')==semantic_intent.REV
    a=result['assessment']
    assert a['requires_context_verification'] is True and a['automatic_edit_authorized'] is False and a['normative_correctness_assessed'] is False
    assert [x['id'] for x in a['evidence']]==[i['id'] for i in items[:3]]
    if not items:assert a['selection']=='no_candidates' and a['recommended_action']=='abstain_request_context'
    if version in ('110','110-scoped','100'):assert a['selection']!='exact_reference'
    if scoped:
     assert scope in registry and set(c['targets'])<=set(registry[scope]['card_ids'])
     assert result['scope']['group']==scope and result['scope']['explicit_caller_choice'] is True and result['scope']['online_topic_pointers_excluded'] is True
     assert a['scope_restricted'] is True and a['scope_group']==scope and all(x['id'] in registry[scope]['card_ids'] for x in items)
    else:assert 'scope' not in result and 'scope_restricted' not in a
    ranked=[{'id':i['id'],'url':i.get('url'),'score':i.get('score'),'confidence':i.get('confidence')} for i in items]
    rank=next((k+1 for k,x in enumerate(ranked) if x['id'] in c['targets']),None)
    rows.append({**c,'rank':rank,'ranked':ranked,'rejected':not ranked if not c['targets'] else None,'semantic_status':sm.get('status'),'assessment':a,**({'scope':result['scope']} if scoped else {})})
    if sample is None:sample=(q,result,scope)
   elapsed=round(time.perf_counter()-begin,3)
   q,result,scope=sample
   cmd=[sys.executable,'-B','scripts/bgref.py','ask',q] if mode=='deterministic' else [sys.executable,'-B','scripts/semantic_intent.py','--pack',str(pack),'--strategy','fused',q]
   if scoped:cmd[-1:]=['--scope',scope,q]
   cold=json.loads(subprocess.check_output(cmd,cwd=ROOT,timeout=120));cli_match=canon(cold)==canon(result);assert cli_match
   pos=[x for x in rows if x['targets']];neg=[x for x in rows if not x['targets'] and x['category']!='ambiguous'];amb=[x for x in rows if not x['targets'] and x['category']=='ambiguous']
   metrics={'positive':len(pos),'acceptable_top1':sum(x['rank']==1 for x in pos),'acceptable_top3':sum(bool(x['rank'] and x['rank']<=3) for x in pos),'acceptable_top5':sum(bool(x['rank'] and x['rank']<=5) for x in pos),'unrelated':len(neg),'unrelated_no_match':sum(x['rejected'] for x in neg),'ambiguous':len(amb),'ambiguous_no_match':sum(x['rejected'] for x in amb),'elapsed_seconds_warm':elapsed,'sample_exact_cli_parity':cli_match,'caller_scope_explicit':scoped}
   metrics.update({'advisory_context_checks':len(rows),'unrelated_candidates_with_context_gate':sum(bool(x['ranked']) and x['assessment']['requires_context_verification'] for x in neg),'ambiguous_candidates_with_context_gate':sum(bool(x['ranked']) and x['assessment']['requires_context_verification'] for x in amb),'unrelated_clarify_or_abstain':sum(x['assessment']['recommended_action'] in ('clarify_or_verify','abstain_request_context') for x in neg),'ambiguous_clarify_or_abstain':sum(x['assessment']['recommended_action'] in ('clarify_or_verify','abstain_request_context') for x in amb)})
   if mode=='fused':metrics.update({'semantic_active':sum(x['semantic_status']=='active' for x in rows),'semantic_abstained':sum(x['semantic_status']=='abstained' for x in rows),'semantic_fallback':0})
   report['results'][mode]={'metrics':metrics,'cases':rows,'sample_cli':{'query':q,'command':['$LOCAL_MODEL_PYTHON' if mode=='fused' else 'python','-B',*(['scripts/semantic_intent.py','--pack','$ABSOLUTE_VERIFIED_PACK_PATH','--strategy','fused'] if mode=='fused' else ['scripts/bgref.py','ask']),*(['--scope','{scope}'] if scoped else []),'{query}'],'exact_json_parity':cli_match,**({'explicit_scope':scope} if scoped else {})}}
   print(version,mode,json.dumps(metrics),flush=True)
  if scoped:
   default=json.loads((TESTS/'V110-HELDOUT-RESULT.json').read_text(encoding='utf-8'));report['default_report_sha256']=sha(TESTS/'V110-HELDOUT-RESULT.json')
   for mode in ('deterministic','fused'):
    matched=list(zip(default['results'][mode]['cases'],report['results'][mode]['cases']));assert all(a['query']==b['query'] and a['targets']==b['targets'] for a,b in matched)
    for k in (1,3,5):
     diff=lambda a,b:bool(b['rank'] and b['rank']<=k)-bool(a['rank'] and a['rank']<=k)
     gains=sum(diff(a,b)>0 for a,b in matched if a['targets']);losses=sum(diff(a,b)<0 for a,b in matched if a['targets'])
     report['results'][mode]['metrics'][f'vs_default_top{k}_gains']=gains;report['results'][mode]['metrics'][f'vs_default_top{k}_losses']=losses
  (TESTS/output).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
