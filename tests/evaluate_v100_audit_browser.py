"""Offline v0.10 citation-audit browser acceptance.

Requires Python 3, Playwright Python package and an already-installed local
Chromium (or installed Playwright Chromium). No installation, model execution,
external navigation, or network download is performed. Example:
python -B tests/evaluate_v100_audit_browser.py --browser /path/to/local/chromium
Checks dynamic values against the checkout's actual CLI report, not pinned v0.6
counts. Supply --output to avoid overwriting any earlier acceptance evidence.
"""
from pathlib import Path
import argparse,hashlib,json,re,subprocess,sys
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def cli(*args):
 return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],cwd=ROOT))
def sha(f):return hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',type=Path);p.add_argument('--output',type=Path,default=ROOT/'tests/V100-AUDIT-BROWSER-ACCEPTANCE.json');args=p.parse_args()
 audit=cli('beron-coverage');metrics=audit['metrics'];base=audit.get('previous_metrics',audit['baseline_0_6_0_metrics']);previous=audit.get('previous_edition','0.6.0');items=audit['items'];scale=audit['official_publisher_reported_scale'];official=audit['official_data_offline']
 files=['BERON-COVERAGE.html','START.html','Lexicon.html','references/BERON-COVERAGE.json','scripts/bgref.py']
 report={'method':__doc__,'tested_sha256':{f:sha(f) for f in files},'edition':audit['edition'],'metrics':metrics,'source_snapshot_sha256':audit['source_response_sha256'],'group_rows':[],'checks':[]}
 def check(name,passed,details=None):report['checks'].append({'name':name,'passed':bool(passed),'details':details})
 check('CLI report equals static JSON data',audit==json.loads((ROOT/'references/BERON-COVERAGE.json').read_text(encoding='utf-8')))
 check('Exactly twelve audited broad groups',len(items)==12)
 check('Official rule pages zero; official export/audio/types/exceptions/Q&A absent',official['full_rule_pages']==0 and not any(v for k,v in official.items() if k!='full_rule_pages'))
 remote=[];errors=[];failed=[]
 with sync_playwright() as pw:
  opts={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']}
  if args.browser:opts['executable_path']=str(args.browser)
  br=pw.chromium.launch(**opts);report['browser_version']=br.version
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page()
  pg.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http://','https://')) else None)
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  pg.on('requestfailed',lambda r:failed.append({'scheme':r.url.split(':',1)[0],'failure':r.failure}))
  pg.goto((ROOT/'BERON-COVERAGE.html').as_uri())
  check('Fresh local audit page',pg.url==(ROOT/'BERON-COVERAGE.html').as_uri() and pg.locator('h1').count()==1)
  top=pg.locator('.cards .card strong').all_text_contents()
  expected=[f"{metrics['cited_cards_or_topics_ids']}/{metrics['navigation_nodes']}",f"{metrics['cited_content_ids']}/{metrics['content_nodes']}",f"{metrics['cited_leaf_ids']}/{metrics['leaf_nodes']}",f"{audit['original_card_count']} + {audit['online_pointer_count']}"]
  check('Four aggregate values exactly match CLI',top==expected and top==['246/339','242/321','226/266','494 + 31'],{'expected':expected,'actual':top})
  card_note=pg.locator('.cards .card small').first.inner_text()
  delta=metrics['cited_cards_or_topics_ids']-base['cited_cards_or_topics_ids'];pct=100*metrics['cited_cards_or_topics_ids']/metrics['navigation_nodes']
  check('Dynamic baseline delta and percentage',f'{delta:+d} IDs vs v{previous}' in card_note and f'{pct:.1f}% source-link breadth only' in card_note,card_note)
  check('Dated snapshot and edition displayed',audit['checked_utc'] in pg.locator('main').inner_text() and audit['edition'] in pg.locator('.kicker').inner_text())
  actual_rows=pg.locator('tbody tr').all()
  for row,item in zip(actual_rows,items):
   tds=row.locator('td');actual={'label_bg':row.locator('th a').inner_text(),'label_en':row.locator('th small').inner_text(),'source_url':row.locator('th a').get_attribute('href'),'nav':re.match(r'\d+/\d+',tds.nth(0).inner_text()).group(),'direct':tds.nth(0).locator('small').inner_text(),'content':tds.nth(1).inner_text(),'leaf':tds.nth(2).inner_text()}
   expected={'label_bg':item['label_bg'],'label_en':item['label_en'],'source_url':item['source_url'],'nav':f"{item['cited_cards_or_topics_ids']}/{item['navigation_nodes']}",'direct':f"{item['cited_cards_ids']} direct-card IDs",'content':f"{item['cited_content_ids']}/{item['content_nodes']}",'leaf':f"{item['cited_leaf_ids']}/{item['leaf_nodes']}"}
   report['group_rows'].append({'root_id':item['root_id'],'actual':actual,'expected':expected,'parity':actual==expected})
  check('All twelve browser group rows match CLI values and exact source links',len(actual_rows)==len(items)==12 and all(x['parity'] for x in report['group_rows']))
  body=pg.locator('main').inner_text()
  check('Citation breadth and non-extraction boundary',all(t in body for t in ['not a live check or reproduction of БЕРОН','Citation breadth is not extraction','No individual uncited outline or source body is reproduced here','not official reproductions']))
  check('Separate official 2.4m forms and 746 types, not bundled',f"{scale['approximate_official_word_forms']:,} official word forms" in body and f"{scale['reported_inflection_types']:,} inflection types" in body and 'not equivalent to counts' in body and 'No official complete rule pages, lexicon export, audio archive, full inflection assignments, exception notes, or Q&A are bundled here.' in body)
  check('CLI limitation statements visible in audit page',all(t in body for t in audit['limitations']))
  check('Incremental audit inherits complete v0.9 same-day snapshot and eight checked additional terminal references',delta==8 and audit['previous_edition']=='0.9.0' and all(t in body for t in ['Inherited complete v0.9.0 navigation snapshot','8 newly cited exact terminal rule references verified individually','The full navigation was not re-enumerated for this edition','complete raw navigation was not re-enumerated']))
  external=pg.locator('a[href^="https://"],a[href^="http://"]').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))')
  expected_sources={x['source_url'] for x in items}|{audit['source'],scale['source']}
  external_resources=pg.locator('script[src^="http"],img[src^="http"],iframe[src^="http"],link[href^="http"],video[src^="http"],audio[src^="http"],object[data^="http"]').count()
  check('External official references are explicit hyperlinks only',set(external)==expected_sources and external_resources==0,{'unique_hyperlinks':len(set(external)),'automatic_external_resource_elements':external_resources})
  pg.set_viewport_size({'width':384,'height':800})
  check('384 px audit page stays within viewport; wide table confined to scroll container',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth') and pg.locator('.scroll').evaluate('(e)=>e.scrollWidth>=e.clientWidth && e.getBoundingClientRect().right <= innerWidth+1'))
  # Only local navigation is clicked. External links remain explicit and inert.
  pg.locator('nav a[href="START.html"]').click();expect(pg.locator('#mode')).to_be_visible()
  check('Audit back link reaches local START reader',pg.url==(ROOT/'START.html').as_uri())
  footer=pg.locator('footer a[href="BERON-COVERAGE.html"]')
  check('START footer contains audit navigation',footer.count()==1)
  footer.click();expect(pg.locator('h1')).to_contain_text('Обхват')
  check('START footer link reaches local audit page',pg.url==(ROOT/'BERON-COVERAGE.html').as_uri())
  pg.locator('nav a[href="START.html"]').click()
  pg.set_viewport_size({'width':1000,'height':920})
  check('START reader still defaults to Ask',pg.locator('#mode').input_value()=='ask')
  for q,count in [('3080',73),('3520',9)]:
   choices=cli('section',q);pg.locator('#mode').select_option('rules');pg.locator('#q').fill(q);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   rendered=pg.locator('main article h2').all_text_contents()
   check('Legacy exact formatting section '+q,len(choices)==count and rendered==[r['title'] for r in choices])
  q='punctuation when someone speaks';expect_result=cli('ask',q)['results'];pg.locator('#mode').select_option('ask');pg.locator('#q').fill(q);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
  actual=[r.split(' · ')[-2] for r in pg.locator('main article small').all_text_contents()]
  check('Legacy Ask by idea agrees with CLI',actual==[r['id'] for r in expect_result] and bool(actual))
  check('Existing Lexicon navigation remains present',pg.locator('header a[href="Lexicon.html"],footer a[href="Lexicon.html"]').count()>0)
  pg.goto((ROOT/'Lexicon.html').as_uri());pg.locator('#mode').select_option('valency');pg.locator('#query').fill('говоря');pg.locator('#bvfl-prep').fill('за');pg.locator('#submit').click();expect(pg.locator('#status')).not_to_contain_text('Търсене',timeout=20000)
  old=cli('valency','говоря','--preposition','за')
  actual=pg.locator('article[data-row-id]').evaluate_all('(es)=>es.map(e=>e.getAttribute("data-row-id"))')
  check('Existing v0.6 valency browser still agrees with CLI',len(old['rows'])==7 and actual==[r['row_id'] for r in old['rows']])
  br.close()
 check('Zero external network requests',not remote,remote);check('Zero JavaScript/page errors',not errors,errors);check('Zero failed resource requests',not failed,failed)
 report['functional_passed']=sum(x['passed'] for x in report['checks']);report['functional_total']=len(report['checks'])
 args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'edition':audit['edition'],'passed':report['functional_passed'],'total':report['functional_total'],'failures':[x['name'] for x in report['checks'] if not x['passed']]},ensure_ascii=False))
 if not all(x['passed'] for x in report['checks']):raise SystemExit(1)
if __name__=='__main__':main()
