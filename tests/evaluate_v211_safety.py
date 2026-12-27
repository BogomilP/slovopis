"""Separate factual-safety direct/source checks and full repeated old regression.
No natural-language fresh accuracy or automatic grammaticality claims.
"""
from pathlib import Path
import argparse,sys,subprocess,json,time,hashlib,re
from evaluate_v160_heldout import ROOT,T,MODES,sha,load,actual,display,cold,summarize
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent,fact_coverage
from test_mcp import Client
from test_v211_current_safety import obsolete_sentence,no_prior_record,IDS
F=T/'V211-SAFETY-DIRECT-CASES.json';P=T/'V211-SAFETY-PROTOCOL.md';H=T/'V200-RETRIEVAL-RESULT.json';EH=T/'V211-SAFETY-HISTORICAL-HASHES.json'
FS='627896a5f4bbb39782c6c986d886a08aa58b090fda1aeae5f3a596dabac17bd1';PS='9119eba7fd790e5b9f6ff488bef69ec4d9df30f9ecd32cde82495cc8f785094a';HS='34fa08be8b6b42b7c986a20e5549b378605dee7836a744489125a36ea4a85a81';EHS='3c1b44d946671f40b9f91690e8d0323b616afffc096cb2353f58e8aec675ff2c';NEWS='21dc0b8e02818ecfbb347f20b6202251c27da64bbbcf8e2de236b24eac5ef7f8';NEWV='4b02b03fe4f934f7f64a1b02c907f5c609aade17895fc5012d38d7b9df9d8dd3'
KEYS=('top1','top3','top5','unrelated_rejected','ambiguous_rejected');canon=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8');obj_sha=lambda x:hashlib.sha256(canon(x)).hexdigest()
INPUTS=('VERSION','references/editorial-cards.json','references/TOPICS.json','references/LANGUAGE-COVERAGE.json','references/COVERAGE-AREAS.json','references/AUTHORITY-SOURCES.json','references/BERON-COVERAGE.json','references/FACT-REVIEW-CHECKS.json','references/FACT-COVERAGE.json','references/CORRECTION-EPOCH-v211.json','references/HISTORICAL-RESTORE-v211.json.gz','references/BERON-COVERAGE-v200.json','references/FACT-COVERAGE-v200.json','references/FACT-CLOSURE-v200.json','references/VERB-THEMATIC-CLASSES-2024.json','references/BROAD-RETRIEVAL-LIMITS-v211.json','references/BERON-SOURCE-CROSSWALK.json','references/intent-aliases.json','references/core-intent-routes.json','references/formatting-intent-routes.json','data/intent.js','data/field-intent.js','scripts/fact_coverage.py','scripts/bgref.py','scripts/mcp_server.py','scripts/source_authority.py','scripts/beron_coverage.py','scripts/verb_pattern.py','data/language-scope.js','data/cards.js','START.html','FACT-COVERAGE.html','BERON-COVERAGE.html','VERB-PATTERNS.html','Guide-BG.pdf','tests/V211-SAFETY-DIRECT-AUTHOR.json','tests/V211-SAFETY-DIRECT-CASES.json','tests/V211-SAFETY-PROTOCOL.md','tests/V211-SAFETY-HISTORICAL-HASHES.json','tests/V200-RETRIEVAL-RESULT.json','tests/evaluate_v160_heldout.py','tests/test_v211_current_safety.py','scripts/intent-web.js','scripts/field-intent-web.js','scripts/intent.py','scripts/field_intent.py','scripts/semantic_intent.py')
ACTIVE=('references/editorial-cards.json','data/cards.js','data/intent.js','data/field-intent.js','references/FACT-COVERAGE.json','FACT-COVERAGE.html','BERON-COVERAGE.html','references/CORRECTION-EPOCH-v211.json','START.html')
RANK_INPUTS=('references/editorial-cards.json','references/TOPICS.json','references/LANGUAGE-COVERAGE.json','references/intent-aliases.json','references/core-intent-routes.json','references/formatting-intent-routes.json','data/intent.js','data/field-intent.js','data/language-scope.js','data/cards.js','scripts/intent.py','scripts/field_intent.py','scripts/semantic_intent.py','scripts/intent-web.js','scripts/field-intent-web.js','scripts/source_authority.py')
def same_record(row,card):return all(row.get(k)==card.get(k)for k in ('id','title','body','example','url','supporting_urls','authority'))
def call_all(c,tool,**kw):
 items=[];offset=0;metadata=None
 while True:
  r=c.call(tool,**kw,offset=offset,limit=25)['result'];assert not r.get('isError');s=r['structuredContent'];assert json.loads(r['content'][0]['text'])==s and s['offset']==offset
  items.extend(s['items']);metadata=s['metadata'];n=s['next_offset']
  if n is None:assert len(items)==s['total'];break
  assert n>offset;offset=n
 return items,metadata

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pack',required=True,type=Path);p.add_argument('--freeze',required=True,type=Path);p.add_argument('--output-dir',required=True,type=Path);a=p.parse_args();pack=a.pack.resolve();out=a.output_dir.resolve();freeze=load(a.freeze)
 assert all(sha(p)==v for p,v in [(F,FS),(P,PS),(H,HS),(EH,EHS),(ROOT/'references/editorial-cards.json',NEWS),(pack/'passages.npy',NEWV)])
 assert freeze['fixture_sha256']==FS and freeze['protocol_sha256']==PS and freeze['evaluator_sha256']==sha(__file__) and set(freeze['tested_inputs'])==set(INPUTS) and all(sha(ROOT/f)==h for f,h in freeze['tested_inputs'].items()) and all(sha(pack/f)==h for f,h in freeze['pack_sha256'].items())
 # Current safety rank inputs must remain exact to the privately preserved broad-correction run.
 assert all(sha(ROOT/f)==h for f,h in freeze['broad_correction_rank_inputs'].items()) and set(freeze['broad_correction_rank_inputs'])==set(RANK_INPUTS)
 cards={x['id']:x for x in load(ROOT/'references/editorial-cards.json')};assert len(cards)==637;cases=load(F)['rows'];assert len(cases)==16;bad=obsolete_sentence();scan=[]
 for f in ACTIVE:scan.append({'path':f,'sha256':sha(ROOT/f),'obsolete_sentence_absent':bad not in (ROOT/f).read_text(encoding='utf-8')})
 pdf=subprocess.check_output(['pdftotext','-layout',str(ROOT/'Guide-BG.pdf'),'-'],encoding='utf-8');norm=lambda s:' '.join(s.split());scan.append({'path':'Guide-BG.pdf','sha256':sha(ROOT/'Guide-BG.pdf'),'obsolete_sentence_absent':norm(bad)not in norm(pdf)});assert all(x['obsolete_sentence_absent']for x in scan)
 matrix=fact_coverage.load_matrix();assert no_prior_record(matrix['errata']) and len(matrix['errata'])==2 and all(r['corrected_record']==cards[r['id']]for r in matrix['errata']);assert matrix['counts']['original_notes']==637 and matrix['counts']['review_checks']==102
 old_conf='https://ibl.bas.bg/pishi_pravilno/toy-se-obadi-na-zhena-mu/';conf=fact_coverage.lookup(old_conf)['results'];assert len(conf)==1 and conf[0]['source_role']=='historical_conflict_not_support' and conf[0]['historical_conflict_is_normative_support']is False and no_prior_record(conf) and conf[0]['correction']['corrected_record']==cards[IDS[1]] and bad not in json.dumps(conf,ensure_ascii=False)
 direct=[];browser={k:[]for k in ('classic_cases','unscoped_cases','scoped_cases','scoped_classic_cases','technical_cases')};c=Client();c.initialize()
 try:
  for x in cases:
   q=x['query'];targets=x['expect'];cid=x.get('target_card_id');group=x['independent_review_category'];ret=fact_coverage.lookup(q);rows=ret['results'];mcp_rows,mmeta=call_all(c,'bg_fact_coverage',query=q)
   assert rows==mcp_rows and ret['requires_context_verification'] and not ret['normative_correctness_assessed'] and not ret['automatic_edit_authorized'];assert no_prior_record(ret) and bad not in json.dumps(ret,ensure_ascii=False)
   section_ids=[];section_exact=None;ranks={};found=False
   if not q.startswith('erratum:'):
    section=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'section',q],cwd=ROOT,timeout=60));msec,_=call_all(c,'bg_section',query=q);assert section==msec;section_ids=[z['id']for z in section];section_exact=not targets or any(same_record(z,cards[cid])for z in section if z['id']==cid)
    if targets:
     for m in MODES:
      r=actual(m,q,pack,'grammar');browserkey='technical_cases'
      if m!='fused':browser[browserkey].append(display(r,m,q,'grammar','211-safety-direct-source'))
      full=semantic_intent.ask(q,str(pack),limit=25,scope='grammar')if m=='fused'else intent.ask(q,limit=25,scope='grammar',ranking='fielded'if m=='fielded'else None);items=full['results'];assert full['assessment']['requires_context_verification'] and not full['assessment']['normative_correctness_assessed'] and not full['assessment']['automatic_edit_authorized'];matched=[z for z in items if z['id']==cid];assert matched and all(same_record(z,cards[cid])for z in matched) and bad not in json.dumps(full,ensure_ascii=False);ranks[m]=[z['id']for z in items]
     for mode in ('classic','fielded'):
      args={'query':q,'scope':'grammar'}
      if mode=='fielded':args['ranking']='fielded'
      mi,meta=call_all(c,'bg_ask',**args);assert all(same_record(z,cards[cid])for z in mi if z.get('id')==cid);assert bad not in json.dumps(mi,ensure_ascii=False);assert meta['assessment']['requires_context_verification'] and not meta['assessment']['automatic_edit_authorized'] and not meta['assessment']['normative_correctness_assessed']
   if targets:
    assert section_exact is not False;corr=[z for z in rows if z.get('card_id')==cid];found=len(corr)==1 and corr[0]['correction']['corrected_record']==cards[cid] and no_prior_record(corr[0]);assert found,(x['id'],q);assert len(targets)==1
   else:assert not any(z.get('id')in IDS or z.get('card_id')in IDS for z in rows) and not set(section_ids)&set(IDS);found=True
   direct.append({'case_id':x['id'],'review_category':group,'query_locator':q,'target_id':cid,'exact_correction_or_control_passed':found,'section_exact':section_exact,'section_ids':section_ids,'scoped_ask_ids_limit25':ranks,'context_requires_verification':True,'normative_correctness_assessed':False,'automatic_edit_authorized':False,'expected_context_applicability_human_annotation_only':x.get('expected_applicability')});print('direct',x['id'],group,'PASS',flush=True)
 finally:c.close()
 old=load(H)['tests'];expected=load(EH);fields=expected['fields'];counts={m:0 for m in MODES};reports={};cold_n=0;start=time.perf_counter();semantic_intent._load(str(pack));preload=round(time.perf_counter()-start,3)
 for v,entry in old.items():
  rep={}
  for m in MODES:
   rows=entry['results']['classic']['rows'];current=[];eqs=0;eo=0;begin=time.perf_counter();exp=expected['history'][v]['modes'][m];assert len(rows)==len(exp['row_sha256'])
   for idx,x in enumerate(rows):
    q=x['query'];r=actual(m,q,pack);shown=display(r,m,q,None,v);ranked=shown['ranked'];targets=x['targets']
    if m=='classic':assert {k:v for k,v in intent.ask(q,ranking='classic').items()if k!='ranking'}==r
    row={'id':x.get('id'),'query':q,'targets':targets,'category':x['category'],'rank':next((i+1 for i,c in enumerate(ranked)if c['id']in targets),None),'rejected':not ranked if not targets else None,'novelty_headline_eligible':x.get('novelty_headline_eligible',True),**{k:v for k,v in shown.items()if k not in ('fixture','query','scope')},'semantic_status':r.get('semantic',{}).get('status')};h=obj_sha({k:row.get(k)for k in fields});assert h==exp['row_sha256'][idx],(v,m,idx,'corrected historical rank/assessment differs from sealed previous replay');eqs+=1;current.append(row)
    assert all(same_record(z,cards[z['id']])for z in r['results']if z['id']in IDS) and bad not in json.dumps(r,ensure_ascii=False)
    if m!='fused':browser['classic_cases'if m=='classic'else'unscoped_cases'].append(shown)
    if idx==0:cold(m,q,pack,r);cold_n+=1
   metrics=summarize([x for x in current if x['novelty_headline_eligible']]);delta={k:metrics[k]-entry['results'][m]['metrics'][k]for k in KEYS};assert delta==exp['v200_delta'] and all(metrics[k]==exp['metrics'][k]for k in KEYS);counts[m]+=eqs;rep[m]={'metrics':metrics,'v200_delta':delta,'complete_stored_rank_assessment_hash_matches':eqs,'elapsed_seconds':round(time.perf_counter()-begin,3)};print('history',v,m,eqs,delta,flush=True)
  reports[v]=rep
 assert counts==dict.fromkeys(MODES,604) and len(old)==16
 gates={}
 for m in MODES:
  ds=[r[m]['v200_delta']for r in reports.values()];q=reports['200'][m]['v200_delta'];g={'historical_net_top5_within_three':sum(z['top5']for z in ds)>=-3,'each_historical_top5_within_two':all(z['top5']>=-2 for z in ds),'each_historical_negative_within_one':all(z['unrelated_rejected']>=-1 and z['ambiguous_rejected']>=-1 for z in ds),'last_v200_top3_top5_within_two':q['top3']>=-2 and q['top5']>=-2,'exact_matches_to_corrected_broad_historical_replay':counts[m]==604};gates[m]={'criteria':g,'passed':all(g.values()),'net_top5_delta':sum(z['top5']for z in ds)}
 assert len(direct)==16 and all(z['exact_correction_or_control_passed'] for z in direct);passed=all(g['passed']for g in gates.values());assert all(sha(ROOT/f)==h for f,h in freeze['tested_inputs'].items());report={'status':'Separate factual-safety source/direct correction and full repeated historical regression. Broad retrieval benchmark remains failed; no new accuracy or edit verdict.','version':'0.21.1','freeze_sha256':sha(a.freeze),'fixture_sha256':FS,'protocol_sha256':PS,'historical_hashes_sha256':EHS,'evaluator_sha256':sha(__file__),'tested_files':freeze['tested_inputs'],'model_files_sha256':freeze['pack_sha256'],'active_obsolete_scan':scan,'direct_context_probes':direct,'direct_context_counts':{k:sum(z['review_category']==k for z in direct)for k in sorted({z['review_category']for z in direct})},'explicit_old_conflicting_source_not_support':True,'prior_obsolete_bodies_in_active_routes':False,'historical_modes_exact_hash_matches':counts,'historical_total_exact_hash_matches':sum(counts.values()),'historical_gates':gates,'historical_metrics':reports,'cold_cli_exact_json_matches':cold_n,'fused_preload_seconds':preload,'browser_probe_count':sum(len(v)for v in browser.values()),'all_direct_historical_safety_gates_passed':passed,'not_a_broad_search_improvement':True};out.mkdir(parents=True,exist_ok=True);rp=out/'V211-SAFETY-RESULT.json';rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');(out/'V211-SAFETY-BROWSER-BACKEND-CASES.json').write_text(json.dumps({'status':'Actual current Python historical and direct-locator rows, not independent retrieval accuracy.','inputs_sha256':freeze['tested_inputs'],'retrieval_report_sha256':sha(rp),**browser},ensure_ascii=False,indent=2)+'\n');print('SAFETY FINAL',passed,counts,gates,sha(rp),flush=True)
 if not passed:raise SystemExit(2)
if __name__=='__main__':main()
