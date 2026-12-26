"""Verify the frozen chosen field ranker was ported exactly and legacy fused E5 retained.

This is implementation parity on the already opened frozen confirmation and
historical fixtures, not a second independent evaluation or tuning.
"""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'research/retrieval-v120'))
import intent,semantic_intent,rankers
R=ROOT/'research/retrieval-v120'
T=ROOT/'tests'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True)
def extract(r):
 a=r['assessment'];rows=r['results']
 assert a['requires_context_verification'] and not a['normative_correctness_assessed'] and not a['automatic_edit_authorized']
 assert [x['id'] for x in a['evidence']]==[x['id'] for x in rows[:3]]
 if r['method'].startswith('Fielded'):
  assert all(x['confidence']=='possible match' and x['why'][-1]=='fielded lexical evidence' for x in rows)
  assert a['recommended_action']==('clarify_or_verify' if rows else 'abstain_request_context')
 if not rows:assert a['selection']=='no_candidates'
 return {'ranked':[{'id':i['id'],'url':i['url'],'score':i['score'],'confidence':i['confidence'],'why':i['why']} for i in rows],
         'assessment':a,'status':r['status'],'scope_metadata':r.get('scope'),'ranking':r.get('ranking')}
def cold(q,scope,r,pc,pack=None,strategy='fused',ranking=None):
 if pc=='deterministic':cmd=[sys.executable,'-B','scripts/bgref.py','ask']
 else:cmd=[sys.executable,'-B','scripts/semantic_intent.py','--pack',str(pack),'--strategy',strategy]
 if scope:cmd+=['--scope',scope]
 if ranking:cmd+=['--ranking',ranking]
 cmd.append(q)
 out=json.loads(subprocess.check_output(cmd,cwd=ROOT,timeout=120))
 assert canon(out)==canon(r),(pc,q)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pack',required=True,type=Path);a=p.parse_args()
 assert sha(R/'CONFIRM-RESULT.json')=='40fa4044cd077ae1c6d2dd73a5574de9f91a0773ef639cb3d06812a35c5f0651'
 assert sha(ROOT/'data/field-intent.js')=='00fedbae65ed0f26f42151527460d9558aa06eedbe7e368fb5f7039fb989f68e'
 assert sha(a.pack/'passages.npy')=='95a5bf9340678a4004a5d9edc574020a1cb2fa74b32b3f86d04ef2f8be4ca697'
 trial=load(R/'CONFIRM-RESULT.json');assert trial['selection']=={'lexical':'field','semantic':'reciprocal'} and trial['release_gates']['lexical']['release_candidate'] and not trial['release_gates']['semantic']['release_candidate']
 unscoped=[];classic=[];matched=0;fused=0;historic_exact=0;classic_exact=0;classic_baseline=0;cli=0
 for key,v in trial['test_sets'].items():
  lrows=v['lexical']['rows'];sr=v['semantic']['rows']
  prior=None
  if key!='fresh':
   name='V110-HELDOUT-RESULT.json' if key=='v110' else 'V110-'+key.upper()+'-REGRESSION.json'
   prior=load(T/name)['results']
   assert len(prior['fused']['cases'])==len(lrows)
  for n,(x,y) in enumerate(zip(lrows,sr)):
   q=x['query'];assert q==y['query']
   det25=intent.ask(q,25,ranking='fielded');assert [i['id'] for i in det25['results']]==x['ranks']['field'],(key,n,'field mismatch')
   det=intent.ask(q,ranking='fielded');assert [i['id'] for i in det['results']]==x['ranks']['field'][:5]
   info=extract(det)
   unscoped.append({'fixture':key,'query':q,'scope':None,**info});matched+=1
   c25=intent.ask(q,25);assert [i['id'] for i in c25['results']]==x['ranks']['base']
   c0=intent.ask(q);assert c0==intent.legacy_ask(q) and 'ranking' not in c0;classic_baseline+=1
   ce=intent.ask(q,ranking='classic');assert {k:v for k,v in ce.items() if k!='ranking'}==c0
   classic.append({'fixture':key,'query':q,'scope':None,**extract(ce)})
   model25=semantic_intent.ask(q,str(a.pack),limit=25)
   assert [i['id'] for i in model25['results']]==y['ranks']['base'],(key,n,'legacy fused mismatch')
   model=semantic_intent.ask(q,str(a.pack))
   assert model['semantic']['status'] in ('active','abstained')
   assert [i['id'] for i in model['results']]==y['ranks']['base'][:5]
   extract(model);fused+=1
   if prior is not None:
    old=prior['fused']['cases'][n];assert old['query']==q
    now=[{'id':i['id'],'url':i['url'],'score':i['score'],'confidence':i['confidence']} for i in model['results']]
    assert now==old['ranked'] and model['assessment']==old['assessment'] and model['semantic']['status']==old['semantic_status'],(key,n,'legacy fused response changed')
    historic_exact+=1
    oldc=prior['deterministic']['cases'][n];assert oldc['query']==q
    nowc=[{'id':i['id'],'url':i['url'],'score':i['score'],'confidence':i['confidence']} for i in c0['results']]
    assert nowc==oldc['ranked'] and c0['assessment']==oldc['assessment'],(key,n,'legacy classic response changed')
    classic_exact+=1
   if n==0:
    cold(q,None,det,'deterministic',ranking='fielded');cold(q,None,model,'fused',a.pack);cold(q,None,ce,'deterministic',ranking='classic');cli+=3
  print(key,'all',len(lrows),'field implementation and legacy fused ranks',flush=True)
 assert matched==345 and fused==345 and historic_exact==261 and classic_exact==261 and classic_baseline==345
 # Separate explicit-scope implementation parity using frozen field function,
 # without scoring positive target accuracy or inferring the caller's subject.
 scoped=[];scope_groups=set();fresh=load(T/'V120-FRESH-HELDOUT-CASES.json')['cases']
 for i,x in enumerate(fresh):
  q=x['query'];g=x['subject'] if x['subject'] in intent.SCOPE_GROUPS else intent.SCOPE_GROUPS[i%len(intent.SCOPE_GROUPS)]
  # Only the selected frozen field order is inspected, not other ranks.
  with patch.object(rankers.intent,'ask',intent.legacy_ask):ranks,_=rankers.lexical_ranks(q,scope=g)
  r=intent.ask(q,scope=g,ranking='fielded');assert [x['id'] for x in r['results']]==ranks['field'][:5],(g,i,'scope field mismatch')
  assert r['scope']['group']==g and r['assessment']['scope_restricted'];scoped.append({'fixture':'fresh-explicit-scope-implementation','query':q,'scope':g,**extract(r)})
  if g not in scope_groups:
   scope_groups.add(g);cold(q,g,r,'deterministic',ranking='fielded');cli+=1
   s=semantic_intent.ask(q,str(a.pack),strategy='supplement',scope=g);classic_scoped=intent.ask(q,scope=g)
   assert s['results']==classic_scoped['results'] and s['assessment']==classic_scoped['assessment'];cold(q,g,s,'supplement',a.pack,'supplement');cli+=1
   with patch.object(semantic_intent,'_load',side_effect=AssertionError('model must not execute for fielded')):
    f=semantic_intent.ask(q,str(a.pack),scope=g,ranking='fielded')
   assert f['results']==r['results'] and f['assessment']==r['assessment'] and f['ranking']==r['ranking'] and f['semantic']['status']=='not_needed'
   cold(q,g,f,'fused',a.pack,ranking='fielded');cli+=1
 assert len(scoped)==84 and len(scope_groups)==8
 # Earlier exact scoped fused outputs remain unchanged.
 prior_scoped=load(T/'V110-SCOPED-HELDOUT-RESULT.json')['results']['fused']['cases']
 for old in prior_scoped:
  q,g=old['query'],old['intended_scope'];r=semantic_intent.ask(q,str(a.pack),scope=g)
  now=[{'id':i['id'],'url':i['url'],'score':i['score'],'confidence':i['confidence']} for i in r['results']]
  assert now==old['ranked'] and r['assessment']==old['assessment'] and r.get('scope')==old['scope']
 # New technical contract probes, not accuracy or candidate selection.
 special_cases=[
 ('gram-v110-article-direct-address','grammar'),('gram-v110-article-direct-address','formatting'),
 ('https://beron.mon.bg/rechnik/3080',None),('3080','formatting'),
 ('https://beron.mon.bg/rechnik/3080','usage'),('https://beron.mon.bg/rechnik/96','orthography'),
 ('zqxvvzqxvv zzzqxxvzz',None),('How to use upper case in "a name" and „друг“?',None),
 ('Къде се поставя ѝ в изречението?',None),('Съкращение от А3 и ١٢',None),
 ('Пунктуация: 10\u202f000 и ١٢', 'punctuation'),('"word" и “дума” и «текст»',None),
 ('📙 заглавие, знак – и 𝔅', 'formatting'),('С каква кавичка да отделя «име на сцена»?', 'names'),
 ('описание на дума '+('пример '*80),None),('Цитатът използва `термин` и „думата“',None)]
 special=[]
 for q,g in special_cases:
  r=intent.ask(q,scope=g,ranking='fielded');special.append({'fixture':'technical-contract','query':q,'scope':g,**extract(r)})
  if len(q)>512 or r['assessment']['selection']=='exact_reference' or not r['results']:
   assert {k:v for k,v in r.items() if k!='ranking'}==intent.legacy_ask(q,scope=g)
 report={'status':'Actual production implementation parity with frozen selected field rankings; no additional independent accuracy claim or tuning.',
  'inputs_sha256':{f:sha(ROOT/f) for f in ('references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','data/intent.js','data/field-intent.js','scripts/intent.py','scripts/field_intent.py','scripts/semantic_intent.py','scripts/bgref.py','scripts/mcp_server.py')},
  'frozen_confirmation_sha256':sha(R/'CONFIRM-RESULT.json'),'counts':{'unscoped_field_full25_exact_rank_parity':matched,'legacy_fused_full25_exact_rank_parity':fused,'legacy_fused_exact_previous_historical_top5_score_confidence_assessment':historic_exact,'classic_default_full25_rank_and_legacy_response_exact':classic_baseline,'classic_exact_previous_historical_top5_score_confidence_assessment':classic_exact,'legacy_fused_exact_previous_scoped':len(prior_scoped),'new_scope_field_parity':len(scoped),'scoped_supplement_equal_default_group_samples':8,'fielded_model_bypass_group_samples':8,'cold_cli_exact_json_matches':cli,'technical_contract_probes':len(special),'browser_probe_count':len(unscoped)+len(scoped)+len(special)+len(classic)},
  'unscoped_cases':unscoped,'classic_cases':classic,'scoped_cases':scoped,'technical_cases':special}
 (T/'V120-PRODUCTION-PARITY.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(report['counts'],flush=True)
if __name__=='__main__':main()
