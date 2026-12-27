"""Offline browser parity for classic default and explicit fielded ranking.

Uses actual frozen Python backend rows, not query targets, to verify rank, score,
confidence, why, advisory and scope parity. Browser runs locally over file://;
no model, downloads, provider calls or network. Requires Python Playwright and
an existing local Chromium. Test-only missing/corrupt index simulation changes
in-memory registry references and restores them immediately.
"""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from source_authority import source_family
TESTS=ROOT/'tests'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',required=True);p.add_argument('--input-report',type=Path,default=TESTS/'V170-BROWSER-BACKEND-CASES.json');p.add_argument('--output',type=Path,default=TESTS/'V170-BROWSER-RANKING-ACCEPTANCE.json');a=p.parse_args()
 backend=load(a.input_report);expected_fields=('id','url','score','confidence','why')
 for f,h in backend.get('inputs_sha256',{}).items():assert sha(ROOT/f)==h,(f,'frozen backend source mismatch')
 field=backend['unscoped_cases'];classic=backend['classic_cases'];scoped=backend['scoped_cases'];special=backend['technical_cases'];scoped_classic=backend['scoped_classic_cases'];assert len(field)==len(classic)>0 and len(scoped)==len(scoped_classic)>0 and len(special)>0
 assert [x['query'] for x in field]==[x['query'] for x in classic]
 report={'method':__doc__,'input_report_sha256':sha(a.input_report),'tested_sha256':{f:sha(ROOT/f) for f in ('START.html','Lexicon.html','scripts/intent-web.js','scripts/field-intent-web.js','data/intent.js','data/field-intent.js','scripts/intent.py','scripts/field_intent.py','data/language-scope.js','scripts/source_authority.py')},'checks':[],'ranking_cases':{},'dom_cases':[],'lexicon':[]}
 def check(name,passed,details=None):report['checks'].append({'name':name,'passed':bool(passed),'details':details})
 remote=[];errors=[];failed=[]
 with sync_playwright() as pw:
  br=pw.chromium.launch(executable_path=a.browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']);report['browser_version']=br.version
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page();pg.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http://','https://')) else None);pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None);pg.on('requestfailed',lambda r:failed.append({'scheme':r.url.split(':',1)[0],'failure':r.failure}))
  pg.goto((ROOT/'START.html').as_uri());expect(pg.locator('#askRanking')).to_be_visible();check('Classic is the visible default',pg.locator('#mode').input_value()=='ask' and pg.locator('#askScope').input_value()=='' and pg.locator('#askRanking').input_value()=='classic' and pg.locator('label[for="askRanking"]').count()==1)
  check('START disallows network connections via CSP',"connect-src 'none'" in pg.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content'))
  # Execute actual browser implementation in one page, keeping the browser's
  # candidates and evidence only. Do not recalculate retrieval in the tester.
  engine='''([q,g,ranking])=>{const r=iRank(q,5,g,ranking);return {ranked:r.rows.map(x=>({id:x.id,url:x.url,score:x.score,confidence:x.confidence,why:x.why})),assessment:iAssess(q,r.rows,g),scope_metadata:iScope(q,g).meta,ranking:{requested:r.ranking,used:r.effective_ranking,reason:r.reason},status:r.status}}'''
  def expected_rank(row,mode):return row.get('ranking') or ({'requested':'classic','used':'classic','reason':'explicit_classic'} if mode=='classic' else None)
  def compare(row,actual,mode):
   expected=[{k:x[k] for k in expected_fields} for x in row['ranked']];return {'fixture':row.get('fixture'),'query':row['query'],'scope':row.get('scope'),'ranking':mode,'rank_ids_match':[x['id'] for x in actual['ranked']]==[x['id'] for x in expected],'rank_score_confidence_why_url_match':actual['ranked']==expected,'assessment_match':actual['assessment']==row['assessment'],'scope_match':actual['scope_metadata']==row.get('scope_metadata'),'ranking_contract_match':actual['ranking']==expected_rank(row,mode),'used':actual['ranking']['used'],'reason':actual['ranking']['reason']}
  for name,rows,mode in [('classic_unscoped',classic,'classic'),('fielded_unscoped',field,'fielded'),('fielded_scoped',scoped,'fielded'),('classic_scoped',scoped_classic,'classic'),('technical',special,None)]:
   got=[]
   for row in rows:
    q=row['query'];g=row.get('scope');selected=mode or row['ranking']['requested'];actual=pg.evaluate(engine,[q,g,selected]);got.append(compare(row,actual,selected))
   report['ranking_cases'][name]=got;check(name+' exact browser/Python parity',all(all(x[k] for k in ('rank_ids_match','rank_score_confidence_why_url_match','assessment_match','scope_match','ranking_contract_match')) for x in got),{'total':len(got),'failures':sum(not all(x[k] for k in ('rank_ids_match','rank_score_confidence_why_url_match','assessment_match','scope_match','ranking_contract_match')) for x in got)})
  source_labels={'beron_codified_reference':'БЕРОН · кодифицирана справка','beron_preface':'БЕРОН · предговор','beron_lexical_reference':'БЕРОН · словникова справка','beron_project_reference':'БЕРОН · информация за проекта','ibe_consultation':'ИБЕ–БАН · Езикови справки','ibe_explainer':'ИБЕ–БАН · Пиши правилно!','ibe_lexical_reference':'ИБЕ–БАН · академичен речник','ibe_research_or_other':'ИБЕ–БАН · научен или друг източник','state_transliteration_act':'ДВ · Закон за транслитерацията','bipm_si_quantity_standard':'BIPM · SI — технически запис на величини','unclassified':'Друг източник / Unclassified'}
  # All contract cases exercise real controls and DOM, plus one actual data row
  # from each main mode. The modern selector must not affect old reader modes.
  for mode,row in [('classic',classic[0]),('fielded',field[0]),('fielded',scoped[0]),('classic',scoped_classic[0])]+[(x['ranking']['requested'],x) for x in special]:
   q=row['query'];g=row.get('scope');pg.locator('#q').fill(q);pg.locator('#askScope').select_option(g or '');pg.locator('#askRanking').select_option(mode);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   r=pg.evaluate(engine,[q,g,mode]);e=row['assessment'];expected=expected_rank(row,mode);expected_ids=[x['id'] for x in row['ranked']];status=pg.locator('#status');actual_ids=[x.split(' · ')[-2] for x in pg.locator('main article small').all_text_contents()]
   meta=pg.locator('main article').evaluate_all('(es)=>es.map(e=>({source_kind:e.getAttribute("data-source-kind"),match_basis:e.getAttribute("data-match-basis")}))');ev=[{'source_kind':x['source_kind'],'match_basis':x['match_basis']} for x in e['evidence']];scope=row.get('scope_metadata');scope_ok=status.get_attribute('data-scope-group')==g and status.get_attribute('data-exact-outside-scope')==(str(scope['exact_reference_outside_scope']).lower() if scope else None)
   ok=actual_ids==expected_ids and status.get_attribute('data-ranking')==mode and status.get_attribute('data-effective-ranking')==expected['used'] and status.get_attribute('data-ranking-reason')==expected['reason'] and status.get_attribute('data-assessment-selection')==e['selection'] and status.get_attribute('data-assessment-action')==e['recommended_action'] and meta[:len(ev)]==ev and all(x=={'source_kind':None,'match_basis':None} for x in meta[len(ev):]) and scope_ok and r['ranking']==expected
   families=[source_family(x['url']) for x in row['ranked']]
   authority_dom=pg.locator('main article').evaluate_all('(es)=>es.map(e=>({family:e.dataset.sourceFamily,label:[...e.querySelectorAll("p.hint")].find(p=>p.textContent.startsWith("Източник: "))?.textContent||null}))')
   authority_expected=[{'family':f,'label':'Източник: '+source_labels[f]+' (не е автоматична присъда).'} for f in families]
   family_ok=authority_dom==authority_expected and all(x['source_family']==source_family(x['source_url']) for x in e['evidence'])
   ok=ok and family_ok
   text=status.inner_text();
   if mode=='fielded':ok=ok and ('алтернативно' in text.lower() if expected['used']=='fielded' else 'без пренареждане' in text.lower() or 'класическото търсене' in text.lower())
   else:ok=ok and 'подреждане по полета' not in text.lower()
   report['dom_cases'].append({'query':q,'scope':g,'ranking':mode,'actual_ids':actual_ids,'expected_ids':expected_ids,'used':status.get_attribute('data-effective-ranking'),'reason':status.get_attribute('data-ranking-reason'),'source_family_visible_parity':family_ok,'source_families':families,'passed':ok})
  check('Live ranking selector and DOM contract parity',all(x['passed'] for x in report['dom_cases']),{'total':len(report['dom_cases'])})
  check('Visible source authority labels and exact family metadata parity',all(x['source_family_visible_parity'] for x in report['dom_cases']),{'cases':len(report['dom_cases']),'families':sorted(set(f for x in report['dom_cases'] for f in x['source_families']))})
  # Test that old default call and invalid modes are not silently reinterpreted.
  probe=next(x for x in field if x.get('ranking',{}).get('used')=='fielded')['query'];q=probe
  default_equal=pg.evaluate('(q)=>JSON.stringify(iAsk(q))===JSON.stringify(iAskLegacy(q))',q);invalid_reject=pg.evaluate('(q)=>{try{iAsk(q,5,null,"unknown");return false}catch(_){return true}}',q)
  check('Omitted ranking retains identical legacy results and invalid choice rejects',default_equal and invalid_reject)
  # Missing/invalid local index fallback, simulated without removing disk files.
  for kind in ('missing','corrupt'):
   data=pg.evaluate('([q,kind])=>{const saved=db["field-intent"];try{if(kind==="missing")delete db["field-intent"];else db["field-intent"]={...saved,means:{...saved.means,title:-1}};const r=iRank(q,5,null,"fielded");return {equal:JSON.stringify(r.rows)===JSON.stringify(iAskLegacy(q)),used:r.effective_ranking,reason:r.reason,status:r.status}}finally{db["field-intent"]=saved}}',[q,kind]);check('Fielded '+kind+' local index fallback',data=={'equal':True,'used':'classic','reason':'index_unavailable','status':'fallback'},data)
  # Actual live fallback message using a temporary registry removal; always restore.
  pg.locator('#askScope').select_option('');pg.locator('#askRanking').select_option('fielded');pg.locator('#q').fill(q);pg.evaluate('()=>{window.__qaFieldSaved=db["field-intent"];delete db["field-intent"]}');
  try:
   pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене');st=pg.locator('#status');check('Fielded unavailable message accurately displays classic fallback',st.get_attribute('data-ranking')=='fielded' and st.get_attribute('data-effective-ranking')=='classic' and st.get_attribute('data-ranking-reason')=='index_unavailable' and 'класическото търсене' in st.inner_text().lower())
  finally:pg.evaluate('()=>{db["field-intent"]=window.__qaFieldSaved;delete window.__qaFieldSaved}')
  pg.locator('#mode').select_option('rules');expect(pg.locator('#askRanking')).not_to_be_visible();expect(pg.locator('#askScope')).not_to_be_visible();check('Non-Ask mode has no stale ranking flags',pg.locator('#status').get_attribute('data-ranking') is None)
  pg.locator('#mode').select_option('ask');expect(pg.locator('#askRanking')).to_be_visible();pg.locator('#askRanking').select_option('fielded');pg.locator('#askScope').select_option('grammar');pg.get_by_role('button',name='punctuation when someone speaks',exact=True).click();check('Sample resets both ranking and scope',pg.locator('#askRanking').input_value()=='classic' and pg.locator('#askScope').input_value()=='')
  pg.set_viewport_size({'width':384,'height':800});check('START narrow layout with accessible rank and scope selectors',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth') and pg.locator('#askRanking').is_visible() and pg.locator('#askScope').is_visible())
  pg.set_viewport_size({'width':1000,'height':920});pg.goto((ROOT/'Lexicon.html').as_uri());check('Lexicon CSP retains offline connections restriction',"connect-src 'none'" in pg.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content'))
  samples=[('synonyms','красив','красив','GPL-2.0-only'),('define','остров','остров','CC BY 3.0'),('spelling','книгите','книга','GPL-2.0-only'),('affix','книга','книги','GPL-2.0-only'),('hyphen','литература','–','GPL-2.0-only'),('frequency','книга','rank','CC BY-SA 3.0'),('morphology','КНИ́ГИТЕ','Ncfp-y','CC BY-SA 4.0'),('transliterate','БЪЛГАРИЯ, София; Щъркел!','BULGARIA, Sofia; Shtarkel!','Bulgarian Transliteration Act'),('sense-context','книга','10060130913','BulSemCor • CC BY-SA 4.0'),('terminology','artificial intelligence','изкуствен интелект','EuroVoc 4.24 • EU COM_REUSE'),('iate-terms','artificial intelligence','изкуствен интелект','IATE historical 2019')]
  for mode,q,needle,label in samples:
   pg.locator('#mode').select_option(mode);pg.locator('#query').fill(q);pg.locator('#submit').click();expect(pg.locator('#status')).not_to_contain_text('Търсене',timeout=20000);status=pg.locator('#status').inner_text();out=pg.locator('#result').inner_text();count=pg.locator('#result article').count();ok=bool(count and needle.casefold() in out.casefold() and label in out and 'Local data error' not in status);report['lexicon'].append({'mode':mode,'count':count,'passed':ok})
  check('All 11 previous Lexicon modes',all(x['passed'] for x in report['lexicon']));pg.set_viewport_size({'width':384,'height':800});check('Lexicon narrow layout',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'))
  check('No HTTP(S) requests',not remote,remote);check('No JS errors',not errors,errors);check('No failed resources',not failed,failed);br.close()
 report['functional_passed']=sum(x['passed'] for x in report['checks']);report['functional_total']=len(report['checks']);a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'functional_passed':report['functional_passed'],'functional_total':report['functional_total'],'ranking_case_totals':{k:len(v) for k,v in report['ranking_cases'].items()},'dom_cases':len(report['dom_cases']),'failures':[x['name'] for x in report['checks'] if not x['passed']]},ensure_ascii=False))
 if not all(x['passed'] for x in report['checks']):raise SystemExit(1)
if __name__=='__main__':main()
