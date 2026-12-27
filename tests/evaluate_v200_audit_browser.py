"""Offline v0.20 citation-audit browser acceptance.

Requires Python 3, Playwright Python package and an already-installed local
Chromium (or installed Playwright Chromium). No installation, model execution,
external navigation, or network download is performed. Example:
python -B tests/evaluate_v200_audit_browser.py --browser /path/to/local/chromium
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',type=Path);p.add_argument('--output',type=Path,default=ROOT/'tests/V200-AUDIT-BROWSER-ACCEPTANCE.json');args=p.parse_args()
 audit=cli('beron-coverage');metrics=audit['metrics'];base=audit.get('previous_metrics',audit['baseline_0_6_0_metrics']);previous=audit.get('previous_edition','0.6.0');items=audit['items'];scale=audit['official_publisher_reported_scale'];official=audit['official_data_offline']
 files=['BERON-COVERAGE.html','START.html','Lexicon.html','references/BERON-COVERAGE.json','references/BERON-COVERAGE-v090.json','references/BERON-COVERAGE-v100.json','references/BERON-COVERAGE-v110.json','references/BERON-COVERAGE-v120.json','references/BERON-COVERAGE-v130.json','references/BERON-COVERAGE-v140.json','references/BERON-COVERAGE-v150.json','references/BERON-COVERAGE-v160.json','references/BERON-COVERAGE-v170.json','references/BERON-COVERAGE-v180.json','references/BERON-COVERAGE-v190.json','references/FACT-CLOSURE-v200.json','references/CURATED-CASE-APPEND-v180.json','references/CORRECTION-EPOCH-v170.json','references/BERON-TARGETED-OBSERVATION-v170.json','references/BERON-SOURCE-CROSSWALK.json','scripts/bgref.py']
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
  check('Four aggregate values exactly match CLI',top==expected and audit['edition']=='0.20.0' and audit['original_card_count']==637 and audit['online_pointer_count']==31,{'expected':expected,'actual':top})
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
  # Validate archived lineage and separate metadata observation, without adopting a new baseline.
  v11=json.loads((ROOT/'references/BERON-COVERAGE-v110.json').read_text(encoding='utf-8'));v12=json.loads((ROOT/'references/BERON-COVERAGE-v120.json').read_text(encoding='utf-8'));v13=json.loads((ROOT/'references/BERON-COVERAGE-v130.json').read_text(encoding='utf-8'))
  inc=audit['incremental_delta']; lineage=audit['navigation_snapshot_validation']; low=body.lower()
  v14=json.loads((ROOT/'references/BERON-COVERAGE-v140.json').read_text(encoding='utf-8')); v15=json.loads((ROOT/'references/BERON-COVERAGE-v150.json').read_text(encoding='utf-8')); v16=json.loads((ROOT/'references/BERON-COVERAGE-v160.json').read_text(encoding='utf-8')); v17=json.loads((ROOT/'references/BERON-COVERAGE-v170.json').read_text(encoding='utf-8')); v18=json.loads((ROOT/'references/BERON-COVERAGE-v180.json').read_text(encoding='utf-8')); v19=json.loads((ROOT/'references/BERON-COVERAGE-v190.json').read_text(encoding='utf-8')); archives=[full,prev,v11,v12,v13,v14,v15,v16,v17,v18,v19,audit]; editions=['0.9.0','0.10.0','0.11.0','0.12.0','0.13.0','0.14.0','0.15.0','0.16.0','0.17.0','0.18.0','0.19.0','0.20.0'];deltas=[b['metrics']['cited_cards_or_topics_ids']-a['metrics']['cited_cards_or_topics_ids'] for a,b in zip(archives,archives[1:])];
  metadata_ok=([x['edition'] for x in archives]==editions and all(b['previous_edition']==a['edition'] and b['previous_metrics']==a['metrics'] for a,b in zip(archives,archives[1:])) and all(x['source_response_sha256']==full['source_response_sha256'] for x in archives) and audit['source_navigation_snapshot_checked_utc']==full['checked_utc'] and inc['previous_audit_sha256']==sha('references/BERON-COVERAGE-v190.json') and inc['previous_audit_checked_utc']==v18['checked_utc']==v17['checked_utc']==audit['checked_utc'] and v17['checked_utc']>v16['checked_utc']==v15['checked_utc']==v14['checked_utc'] and inc['previous_source_check_edition']=='0.17.0' and inc['previous_audit_was_carry_forward'] and all(x['incremental_delta']['non_beron_append_unchanged'] for x in (v15,v16)) and v12['incremental_delta']['carry_forward_unchanged'] and not lineage['independent_metadata_count_check'] and lineage['inherited_independent_metadata_count_check'] and not lineage['targeted_exact_reference_verification'] and lineage['no_fresh_source_check'] and deltas==[8,11,0,6,3,0,0,1,0,0,0])
  visible_ok=all(t in low for t in ('full v0.9.0 navigation baseline','preserves that prefix and adds 11 ibe source-reviewed case notes','targeted /840 verification in v0.17.0','10 selected local checklist gaps','no new numbered rule-navigation references, pointer promotions or fresh count','the separate v0.14.0 crosswalk is inherited unchanged'))
  check('Full v0.9 baseline via archived v0.19; append-only local gap closure',metadata_ok and visible_ok,{'metadata_ok':metadata_ok,'visible_ok':visible_ok,'incremental_deltas':deltas,'source_checked_utc':audit['checked_utc']})
  new=v14['incremental_delta']['new_reference_ids']; new_ids={x['id'] for x in new}; cards=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'));urls={u for c in cards for u in [c.get('url'),*c.get('supporting_urls',[])]};
  rows_ok=all(a['previous_cited_ids']==b['cited_cards_or_topics_ids'] and a['previous_delta']==a['cited_cards_or_topics_ids']-b['cited_cards_or_topics_ids'] and a['previous_delta']==sum(x['root_id']==a['root_id'] for x in new) for a,b in zip(v14['items'],v13['items']))
  check('Three new terminal content IDs, no promotions and correct per-group increments',new_ids=={1122,1133,1729} and len(new)==3 and all(x['content_node'] and x['leaf_node'] and x['source_url'] in urls for x in new) and not v14['incremental_delta']['promoted_pointer_ids'] and v14['navigation_snapshot_validation']['newly_verified_exact_source_ids']==3 and v14['navigation_snapshot_validation']['promoted_pointer_ids']==0 and rows_ok and v14['incremental_delta']['previous_card_count']==574 and all(v14['metrics'][k]-v13['metrics'][k]==3 for k in ('cited_cards_ids','cited_cards_or_topics_ids','cited_content_ids','cited_leaf_ids')),{'new_ids':sorted(new_ids),'per_group_delta_matches':rows_ok})
  d17=v17['incremental_delta'];d18=v18['incremental_delta'];check('Prior exact correction epoch, twelve prior additions, unchanged original prefix and new IBE appendix and lexical evidence outside numbered audit',d17['corrected_corpus_epoch'] and d17['previous_card_count']==600 and len(cards)==637 and d17['new_reference_ids']==[{'id':840,'root_id':818,'source_url':'https://beron.mon.bg/rechnik/840','content_node':True,'leaf_node':False}] and d18['rule_navigation_append_unchanged'] and d18['appended_case_count']==12 and d18['appended_beron_lexical_primary_count']==1 and [c['id']for c in cards[614:] if c['url'].startswith('https://beron.mon.bg/leksema/')]==['gram-v180-conditional-person-agreement'] and v19['incremental_delta']['technical_review_carry_unchanged'] and v19['incremental_delta']['carry_forward_unchanged'] and inc['ledger_gap_append_unchanged'] and inc['closed_selected_checks']==10 and inc['appended_case_count']==11 and inc['previous_card_count']==626 and v19['input_sha256']==v18['input_sha256'] and hashlib.sha256((json.dumps(cards[:626],ensure_ascii=False,indent=2)+'\n').encode()).hexdigest()==v19['input_sha256']['editorial-cards.json'] and not inc['new_reference_ids'] and not inc['promoted_pointer_ids'] and metrics==v18['metrics']==v17['metrics'] and all(metrics[k]-v16['metrics'][k]==1 for k in ('cited_cards_ids','cited_cards_or_topics_ids','cited_content_ids')) and metrics['cited_leaf_ids']==v16['metrics']['cited_leaf_ids'] and audit['separate_source_crosswalk']==v18['separate_source_crosswalk']==v17['separate_source_crosswalk']==v16['separate_source_crosswalk']==v15['separate_source_crosswalk']==v14['separate_source_crosswalk'])
  cross=audit['separate_source_crosswalk'];cw=json.loads((ROOT/cross['file']).read_text(encoding='utf-8'));cross_ids={x['source_id'] for x in cw['rows']};meta=cross['metadata_observation'];check('Crosswalk separate: 23 reviewed, 3 newly cited, 20 bridge-only excluded',cross['sha256']==sha(cross['file']) and cross['reviewed_previously_uncited_terminal_ids']==len(cross_ids)==23 and new_ids<=cross_ids and cross['now_structured_card_ids']==3 and cross['bridge_only_ids']==20 and not cross['included_in_standard_audit'] and meta==cw['metadata_observation'] and all(meta[k]==metrics[k] for k in ('navigation_nodes','content_nodes','leaf_nodes')) and all(meta[k]==v13['metrics'][j] for k,j in [('v130_cited_navigation_nodes','cited_cards_or_topics_ids'),('v130_cited_content_nodes','cited_content_ids'),('v130_cited_leaf_nodes','cited_leaf_ids')]) and '23 previously uncited terminal references reviewed; 3 are now structured card citations and 20 are bridge-only' in body and 'excluded from all counts above' in body and pg.locator('a[href="SOURCE-CROSSWALK.html"]').count()==1)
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
