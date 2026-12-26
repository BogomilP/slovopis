"""Offline v0.11 citation-audit browser acceptance.

Requires Python 3, Playwright Python package and an already-installed local
Chromium (or installed Playwright Chromium). No installation, model execution,
external navigation, or network download is performed. Example:
python -B tests/evaluate_v110_audit_browser.py --browser /path/to/local/chromium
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',type=Path);p.add_argument('--output',type=Path,default=ROOT/'tests/V110-AUDIT-BROWSER-ACCEPTANCE.json');args=p.parse_args()
 audit=cli('beron-coverage');metrics=audit['metrics'];base=audit.get('previous_metrics',audit['baseline_0_6_0_metrics']);previous=audit.get('previous_edition','0.6.0');items=audit['items'];scale=audit['official_publisher_reported_scale'];official=audit['official_data_offline']
 files=['BERON-COVERAGE.html','START.html','Lexicon.html','references/BERON-COVERAGE.json','references/BERON-COVERAGE-v090.json','references/BERON-COVERAGE-v100.json','scripts/bgref.py']
 full=json.loads((ROOT/'references/BERON-COVERAGE-v090.json').read_text(encoding='utf-8'));prev=json.loads((ROOT/'references/BERON-COVERAGE-v100.json').read_text(encoding='utf-8'));format_registry=json.loads((ROOT/'references/FORMATTING-COVERAGE.json').read_text(encoding='utf-8'))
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
  check('Four aggregate values exactly match CLI',top==expected and audit['edition']=='0.11.0' and audit['original_card_count']==530 and audit['online_pointer_count']==31,{'expected':expected,'actual':top})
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
  check('Citation breadth and non-extraction boundary',bool(re.search(r'not a live check or (?:a )?reproduction of БЕРОН',body)) and all(t in body for t in ['Citation breadth is not extraction','No individual uncited outline or source body is reproduced here','not official reproductions']))
  check('Separate official 2.4m forms and 746 types, not bundled',f"{scale['approximate_official_word_forms']:,} official word forms" in body and f"{scale['reported_inflection_types']:,} inflection types" in body and 'not equivalent to counts' in body and 'No official complete rule pages, lexicon export, audio archive, full inflection assignments, exception notes, or Q&A are bundled here.' in body)
  check('CLI limitation statements visible in audit page',all(t in body for t in audit['limitations']))
  # Validate actual lineage from the archived v0.9 full and v0.10 incremental
  # reports, not a fictional fresh v0.10 raw navigation enumeration.
  v10delta=prev['metrics']['cited_cards_or_topics_ids']-full['metrics']['cited_cards_or_topics_ids'];fresh_ids=audit['incremental_delta']['new_reference_ids'];fresh_count=len({x['id'] for x in fresh_ids});cumulative=metrics['cited_cards_or_topics_ids']-full['metrics']['cited_cards_or_topics_ids'];full_label=audit.get('full_navigation_baseline_edition') or audit.get('navigation_snapshot_validation',{}).get('full_navigation_baseline_edition');low=' '+body.lower()+' '
  lineage={'full_edition':full['edition'],'previous_edition':prev['edition'],'full_navigation_date':full['checked_utc'],'previous_audit_date':prev['checked_utc'],'previous_delta':v10delta,'current_delta':delta,'cumulative_delta':cumulative,'new_reference_ids':fresh_count,'source_response_sha256':audit['source_response_sha256']}
  metadata_ok=full['edition']=='0.9.0' and prev['edition']=='0.10.0' and prev['navigation_snapshot_validation']['inherited_full_navigation_snapshot'] and prev['previous_edition']==full['edition'] and prev['previous_metrics']==full['metrics'] and prev['source_navigation_snapshot_checked_utc']==full['checked_utc'] and audit['previous_edition']==prev['edition'] and full_label==full['edition'] and audit['previous_metrics']==prev['metrics'] and audit['source_navigation_snapshot_checked_utc']==full['checked_utc'] and audit['incremental_delta']['previous_audit_sha256']==sha('references/BERON-COVERAGE-v100.json') and audit['incremental_delta']['previous_audit_checked_utc']==prev['checked_utc'] and audit['source_response_sha256']==prev['source_response_sha256']==full['source_response_sha256'] and v10delta==8 and delta==fresh_count and cumulative==v10delta+delta
  visible_ok=bool(re.search(r'v0[.]9(?:[.]0)?',low)) and bool(re.search(r'v0[.]10(?:[.]0)?',low)) and 'cumulative' in low and bool(re.search(r'(?:not|no) (?:fresh |new |a )?(?:full|raw|re-enumerat)',low) or 'not re-enumerated' in low) and bool(re.search(rf'(?<![0-9]){fresh_count}(?![0-9])',body))
  check('Cumulative lineage: full v0.9 baseline, v0.10 incremental, v0.11 incremental; no full re-enumeration',metadata_ok and visible_ok,{'metadata_ok':metadata_ok,'visible_ok':visible_ok,'lineage':lineage})
  promotions=audit['incremental_delta']['promoted_pointer_ids'];promoted={x['id'] for x in promotions};new_ids={x['id'] for x in fresh_ids};direct_delta=metrics['cited_cards_ids']-prev['metrics']['cited_cards_ids'];source96='https://beron.mon.bg/rechnik/96';current_cards=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'));current_topics=json.loads((ROOT/'references/TOPICS.json').read_text(encoding='utf-8'));promoted_now=any(source96 in [x.get('url'),*x.get('supporting_urls',[])] for x in current_cards);has_pointer=any(source96 in [x.get('url'),*x.get('supporting_urls',[])] for x in current_topics)
  check('Pointer /96 promotion adds one direct-card citation but no additional combined ID',promoted=={96} and not promoted.intersection(new_ids) and direct_delta==delta+1 and promoted_now and has_pointer and '1 existing topic pointer promoted to direct-card citations (no additional combined IDs)' in body,{'promotion_ids':sorted(promoted),'direct_delta':direct_delta,'combined_delta':delta,'current_direct_and_pointer':promoted_now and has_pointer})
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
  for q,count in [(q,len(format_registry['sections'][q]['card_ids'])) for q in ('3080','3520')]:
   choices=cli('section',q);pg.locator('#mode').select_option('rules');pg.locator('#q').fill(q);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   # The navigation flow can still be rendering its initial Ask panel. Wait for
   # the actual requested section rows, not just absence of the transient label.
   heading_rows=pg.locator('main article h2');expect(heading_rows).to_have_count(count,timeout=10000)
   rendered=heading_rows.all_text_contents();expected_titles=[r['title'] for r in choices]
   check('Legacy exact formatting section '+q,len(choices)==count and rendered==expected_titles,{'expected_count':count,'cli_count':len(choices),'browser_count':len(rendered),'titles_match':rendered==expected_titles})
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
