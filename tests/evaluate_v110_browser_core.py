"""Offline v0.11 writing-desk/browser parity on the frozen fresh and repeated retrieval reports. Requires local Playwright and Chromium; no model/Internet; historical results untouched."""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def cli(*args):
 return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args]))
def main():
 p=argparse.ArgumentParser();p.add_argument('--browser',required=True);p.add_argument('--output',required=True,type=Path);p.add_argument('--scoped-report',type=Path,default=ROOT/'tests/V110-SCOPED-HELDOUT-RESULT.json');args=p.parse_args()
 reports=[json.loads((ROOT/'tests'/name).read_text()) for name in ('V110-HELDOUT-RESULT.json','V110-V100-REGRESSION.json','V110-V090-REGRESSION.json','V110-V080-REGRESSION.json','V110-V070-REGRESSION.json','V110-V060-REGRESSION.json','V110-V050-REGRESSION.json','V110-DEV-CURRENT-RESULT.json')];baseline={'cases':[r for j in reports for r in j['results']['deterministic']['cases']],'tested_files':reports[0]['tested_files']}
 assert len(baseline['cases'])==297 and all(j['tested_files']==baseline['tested_files'] for j in reports)
 scoped=json.loads(args.scoped_report.read_text(encoding='utf-8'));scoped_cases=scoped['results']['deterministic']['cases'];assert scoped_cases and all(x.get('intended_scope') and isinstance(x.get('scope'),dict) for x in scoped_cases)
 if 'tested_files' in scoped:
  assert all(hashlib.sha256((ROOT/x).read_bytes()).hexdigest()==v for x,v in scoped['tested_files'].items()),'Scoped report source hash mismatch'
 language=json.loads((ROOT/'references/LANGUAGE-COVERAGE.json').read_text(encoding='utf-8'));formatting=json.loads((ROOT/'references/FORMATTING-COVERAGE.json').read_text(encoding='utf-8'));cards=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'));assert len(cards)==530
 report={'checks':[],'scope_results':{},'case_parity':[],'scoped_case_parity':[],'scoped_report_sha256':hashlib.sha256(args.scoped_report.read_bytes()).hexdigest(),'lexicon':[]}
 files=['START.html','Lexicon.html','data/cards.js','data/intent.js','data/language-scope.js','data/formatting-scope.js','references/LANGUAGE-COVERAGE.json','references/FORMATTING-COVERAGE.json','scripts/intent.py','scripts/intent-web.js','scripts/supplement-web.js']
 report['tested_sha256']={x:hashlib.sha256((ROOT/x).read_bytes()).hexdigest() for x in files}
 if any(hashlib.sha256((ROOT/x).read_bytes()).hexdigest()!=v for x,v in baseline['tested_files'].items()):raise RuntimeError('Frozen deterministic corpus and browser build differ')
 def check(name,passed,details=None):report['checks'].append({'name':name,'passed':bool(passed),'details':details})
 remote=[];errors=[];failed=[]
 with sync_playwright() as pw:
  br=pw.chromium.launch(executable_path=args.browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking'])
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page()
  pg.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http://','https://')) else None)
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
  pg.on('requestfailed',lambda r:failed.append({'scheme':r.url.split(':',1)[0],'failure':r.failure}))
  pg.goto((ROOT/'START.html').as_uri());check('Ask by idea default',pg.locator('#mode').input_value()=='ask' and pg.locator('#askScope').input_value()=='')
  check('START connect-src none CSP', "connect-src 'none'" in pg.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content'))
  check('Lexicon navigation present',pg.locator('header a[href="Lexicon.html"]').count()>0)
  for row in baseline['cases']:
   pg.locator('#q').fill(row['query']);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   actual=[r.split(' · ')[-2] for r in pg.locator('main article small').all_text_contents()];exp=[x['id'] for x in row['ranked']]
   assess=pg.evaluate('(q)=>iAssess(q,iAsk(q))',row['query']);e=row['assessment'];status=pg.locator('#status');shown=status.get_attribute('data-assessment-selection');action=status.get_attribute('data-assessment-action')
   meta=pg.locator('main article').evaluate_all('(es)=>es.map(e=>({source_kind:e.getAttribute("data-source-kind"),match_basis:e.getAttribute("data-match-basis")}))');expect_meta=[{'source_kind':x['source_kind'],'match_basis':x['match_basis']} for x in e['evidence']]
   report['case_parity'].append({'query':row['query'],'browser':actual,'deterministic_cli':exp,'parity':actual==exp,'assessment_parity':assess==e and shown==e['selection'] and action==e['recommended_action'] and status.get_attribute('data-scope-group') is None and status.get_attribute('data-exact-outside-scope') is None and meta[:len(expect_meta)]==expect_meta and all(x=={'source_kind':None,'match_basis':None} for x in meta[len(expect_meta):]),'selection':shown,'action':action})
  check('All frozen deterministic queries match browser',all(r['parity'] for r in report['case_parity']))
  check('All frozen advisory assessments match Python and live DOM data attributes',all(r['assessment_parity'] for r in report['case_parity']))
  for row in scoped_cases:
   q=row['query'];g=row['intended_scope'];pg.locator('#askScope').select_option(g);pg.locator('#q').fill(q);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   actual=[r.split(' · ')[-2] for r in pg.locator('main article small').all_text_contents()];exp=[x['id'] for x in row['ranked']];a=pg.evaluate('([q,g])=>({ids:iAsk(q,5,g).map(x=>x.id),assessment:iAssess(q,iAsk(q,5,g),g),scope:iScope(q,g).meta})',[q,g]);e=row['assessment'];expected_scope=row['scope'];status=pg.locator('#status');shown=status.get_attribute('data-assessment-selection');action=status.get_attribute('data-assessment-action')
   meta=pg.locator('main article').evaluate_all('(es)=>es.map(e=>({source_kind:e.getAttribute("data-source-kind"),match_basis:e.getAttribute("data-match-basis")}))');expect_meta=[{'source_kind':x['source_kind'],'match_basis':x['match_basis']} for x in e['evidence']]
   parity=actual==exp==a['ids'];assess_ok=a['assessment']==e and shown==e['selection'] and action==e['recommended_action'] and meta[:len(expect_meta)]==expect_meta and all(x=={'source_kind':None,'match_basis':None} for x in meta[len(expect_meta):]);scope_ok=a['scope']==expected_scope and status.get_attribute('data-scope-group')==g and status.get_attribute('data-exact-outside-scope')==str(expected_scope['exact_reference_outside_scope']).lower()
   report['scoped_case_parity'].append({'query':q,'scope':g,'browser':actual,'deterministic_cli':exp,'parity':parity,'assessment_parity':assess_ok,'scope_parity':scope_ok})
  check('All frozen scoped deterministic queries match browser ranking, advisory and scope metadata',all(r['parity'] and r['assessment_parity'] and r['scope_parity'] for r in report['scoped_case_parity']),{'total':len(report['scoped_case_parity'])})
  pg.locator('#askScope').select_option('')
  # The independently generated static scope registries pin exact counts; dynamic
  # counts avoid accidentally preserving v0.10 expectations after additions.
  groups=language['groups'];fmt=formatting['sections'];specs=[('3080',fmt['3080']['card_ids']),('3520',fmt['3520']['card_ids']),('1936',language['sections']['1936']['card_ids'])];specs += [('https://beron.mon.bg/rechnik/'+key,ids) for key,ids in list(specs)];specs += [(key,groups[key]['card_ids']) for key in ('orthography','grammar','punctuation','capitalization','compounds','names','formatting','usage')]
  for scope,scope_ids in specs:
   count=len(scope_ids)
   rows=cli('section',scope);expected=[r['title'] for r in rows]
   pg.locator('#mode').select_option('rules');pg.locator('#q').fill(scope);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   got=pg.locator('main article h2').all_text_contents()
   report['scope_results'][scope]={'expected_count':count,'cli':len(rows),'browser':len(got),'parity':got==expected and len(rows)==count and set(r['id'] for r in rows)==set(scope_ids)}
  check('All scopes equal CLI and expected count',all(r['parity'] for r in report['scope_results'].values()))
  check('3080 starts with overview',cli('section','3080')[0]['id']=='formatting-map')
  report['coverage_results']={}
  for scope in ('orthography','grammar','punctuation','capitalization','compounds','names','formatting','usage'):
   rows=cli('coverage',scope);pg.locator('#mode').select_option('coverage');pg.locator('#q').fill(scope);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   actual=pg.locator('main article').all();browser=[{'area':a.locator('h2').inner_text(),'ids':a.locator('small').inner_text().removeprefix('Карти / IDs: ').split(', '),'urls':a.locator('details a').all_text_contents()} for a in actual]
   expected=[{'area':x['area'],'ids':x['card_ids'],'urls':x['source_urls']} for x in rows]
   report['coverage_results'][scope]={'areas':len(rows),'cards':sum(x['card_count'] for x in rows),'parity':browser==expected}
  check('All eight coverage group views agree with CLI areas, exact IDs and source URLs',all(r['parity'] for r in report['coverage_results'].values()))
  check('Usage coverage exact alias matches declared areas and aggregate counts',report['coverage_results']['usage']['areas']==len(groups['usage']['areas']) and report['coverage_results']['usage']['cards']==sum(len(x['card_ids']) for x in groups['usage']['areas']) and report['coverage_results']['usage']['parity'])
  cards=json.loads((ROOT/'references/editorial-cards.json').read_text());source_card=next(x for x in cards if x['id']=='gram-article-proper');url=source_card['supporting_urls'][0]
  rows=cli('section',url);expected=[r['title'] for r in rows];pg.locator('#mode').select_option('rules');pg.locator('#q').fill(url);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
  check('Supporting URL exact section and visible reference',source_card['id'] in [r['id'] for r in rows] and pg.locator('main article h2').all_text_contents()==expected and pg.locator('main article a').evaluate_all('(es)=>es.map(e=>e.getAttribute("href"))').count(url)>0)
  rows=cli('ask',url)['results'];pg.locator('#mode').select_option('ask');pg.locator('#q').fill(url);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
  actual=[r.split(' · ')[-2] for r in pg.locator('main article small').all_text_contents()]
  check('Supporting URL exact ask selects linked card and agrees with CLI',source_card['id'] in [r['id'] for r in rows] and actual==[r['id'] for r in rows])
  for mode in ('ask','rules'):
   pg.locator('#mode').select_option(mode);pg.locator('#q').fill('syntax-v060-arguments-adjuncts');pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   first=pg.locator('main article').first
   check('Descriptive research label '+mode,'Descriptive reference' in first.inner_text() and 'Официална справка онлайн' not in first.inner_text())
  pg.locator('#mode').select_option('ask');pg.locator('#q').fill('syntax-v060-share-recipient');pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене');check('Consultation remains distinct','Официална справка онлайн' in pg.locator('main article').first.inner_text())
  pg.set_viewport_size({'width':384,'height':800});check('START narrow layout',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'))
  pg.set_viewport_size({'width':1000,'height':920});pg.goto((ROOT/'Lexicon.html').as_uri())
  check('Lexicon connect-src none CSP',"connect-src 'none'" in pg.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content'))
  samples=[('synonyms','красив','красив','GPL-2.0-only'),('define','остров','остров','CC BY 3.0'),('spelling','книгите','книга','GPL-2.0-only'),('affix','книга','книги','GPL-2.0-only'),('hyphen','литература','–','GPL-2.0-only'),('frequency','книга','rank','CC BY-SA 3.0'),('morphology','КНИ́ГИТЕ','Ncfp-y','CC BY-SA 4.0'),('transliterate','БЪЛГАРИЯ, София; Щъркел!','BULGARIA, Sofia; Shtarkel!','Bulgarian Transliteration Act'),('sense-context','книга','10060130913','BulSemCor • CC BY-SA 4.0'),('terminology','artificial intelligence','изкуствен интелект','EuroVoc 4.24 • EU COM_REUSE'),('iate-terms','artificial intelligence','изкуствен интелект','IATE historical 2019'),('morphology','zzqxv_unattested','',''),('sense-context','zzqxv_unattested','',''),('terminology','zzqxv_unattested','',''),('iate-terms','zzqxv_unattested','','')]
  for mode,q,needle,label in samples:
   pg.locator('#mode').select_option(mode);pg.locator('#query').fill(q);pg.locator('#submit').click();expect(pg.locator('#status')).not_to_contain_text('Търсене',timeout=20000)
   status=pg.locator('#status').inner_text();out=pg.locator('#result').inner_text();count=pg.locator('#result article').count()
   ok=bool(count and needle.casefold() in out.casefold() and label in out) if needle else not count and 'No match' in status
   report['lexicon'].append({'mode':mode,'query':q,'needle':needle,'source_label':label,'count':count,'status':status,'passed':ok and 'Local data error' not in status})
   if mode=='iate-terms' and needle and count:check('IATE separately labeled historical source, not EuroVoc', 'IATE historical 2019' in out and 'EuroVoc' not in out)
   if mode=='terminology' and needle and count:check('EuroVoc separately labeled source, not IATE','EuroVoc' in out and 'IATE historical 2019' not in out)
   if mode=='morphology' and needle and count:check('Morphology browser distinguishes both licenses','CC BY-SA 4.0' in out and 'GPL-3.0' in out)
  check('All eleven modes + four missing-word probes',all(r['passed'] for r in report['lexicon']))
  pg.set_viewport_size({'width':384,'height':800});check('Lexicon narrow layout',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'))
  check('Zero HTTP(S) requests',not remote,remote);check('Zero JS errors',not errors,errors);check('Zero failed resources',not failed,failed)
  report['browser_version']=br.version;br.close()
 report['scoped_rank_parity']=sum(r['parity'] for r in report['scoped_case_parity']);report['scoped_assessment_parity']=sum(r['assessment_parity'] for r in report['scoped_case_parity']);report['scoped_scope_parity']=sum(r['scope_parity'] for r in report['scoped_case_parity']);report['assessment_parity']=sum(r['assessment_parity'] for r in report['case_parity']);report['browser_cli_parity']=sum(r['parity'] for r in report['case_parity']);report['functional_passed']=sum(r['passed'] for r in report['checks'])
 args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'functional_passed':report['functional_passed'],'functional_total':len(report['checks']),'browser_cli_parity':report['browser_cli_parity'],'assessment_parity':report['assessment_parity'],'case_total':len(report['case_parity']),'scoped_case_total':len(report['scoped_case_parity']),'scoped_rank_parity':report['scoped_rank_parity'],'scoped_assessment_parity':report['scoped_assessment_parity'],'scoped_scope_parity':report['scoped_scope_parity'],'failures':[r['name'] for r in report['checks'] if not r['passed']]},ensure_ascii=False))
 if not all(r['passed'] for r in report['checks']):raise SystemExit(1)
if __name__=='__main__':main()
