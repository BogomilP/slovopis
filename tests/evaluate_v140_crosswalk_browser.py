"""Offline exact-source crosswalk UI acceptance. Requires an existing Chromium and Playwright Python.
Run from the checkout with --browser /path/to/chromium. No downloads or HTTP navigation.
Compares all 23 canonical rows with actual CLI results in both Modes and locator forms.
"""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def cli(*args):return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],cwd=ROOT,encoding='utf-8'))
def sha(f):return hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',required=True);p.add_argument('--output',type=Path,default=ROOT/'tests/V140-CROSSWALK-BROWSER-ACCEPTANCE.json');a=p.parse_args()
 source=json.loads((ROOT/'references/BERON-SOURCE-CROSSWALK.json').read_text(encoding='utf-8'));rows=source['rows'];assert len(rows)==23
 report={'method':__doc__,'tested_sha256':{f:sha(f) for f in ('START.html','SOURCE-CROSSWALK.html','data/language-scope.js','data/cards.js','references/BERON-SOURCE-CROSSWALK.json','scripts/source_crosswalk.py','scripts/bgref.py')},'exact_cases':[],'checks':[]};network=[];errors=[];failed=[]
 def check(name,passed,details=None):report['checks'].append({'name':name,'passed':bool(passed),'details':details})
 with sync_playwright() as pw:
  br=pw.chromium.launch(executable_path=a.browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']);report['browser_version']=br.version
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page();pg.on('request',lambda r:network.append(r.url) if r.url.startswith(('http://','https://')) else None);pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None);pg.on('requestfailed',lambda r:failed.append({'scheme':r.url.split(':',1)[0],'failure':r.failure}))
  pg.goto((ROOT/'START.html').as_uri());check('Fresh file reader defaults to classic Ask',pg.locator('#mode').input_value()=='ask' and pg.locator('#askRanking').input_value()=='classic');check('Offline CSP intact',"connect-src 'none'" in pg.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content'))
  check('Local crosswalk footer link',pg.locator('footer a[href="SOURCE-CROSSWALK.html"]').count()==1)
  def query(mode,q):
   pg.locator('#mode').select_option(mode);pg.locator('#q').fill(q);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
  for row in rows:
   for form,q in [('id',str(row['source_id'])),('url',' '+row['source_url']+'/ ')]:
    for mode,cmd in [('rules','section'),('coverage','coverage')]:
     expected=cli(cmd,q);cli_ok=(bool(expected) and all(x['source_crosswalk']==row for x in expected) and ([x['id'] for x in expected]==row['card_ids'] if mode=='rules' else len(expected)==1 and expected[0]['card_ids']==row['card_ids'] and row['source_url'] in expected[0]['source_urls']))
     query(mode,q);el=pg.locator('.source-crosswalk');article_ids=pg.locator('main article').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("data-crosswalk-card-id"))');actual_ids=article_ids if mode=='rules' else json.loads(el.get_attribute('data-crosswalk-card-ids') or '[]')
     metadata_ok=(el.count()==1 and el.get_attribute('data-source-id')==str(row['source_id']) and el.get_attribute('data-crosswalk-status')==row['status'] and el.get_attribute('data-crosswalk-group')==row['group'] and el.locator('h2').inner_text()==row['topic_bg'] and el.locator('.crosswalk-scope').inner_text()==row['scope_note_bg'] and row['checked_date'] in el.inner_text() and row['authority'] in el.inner_text() and el.locator('a').get_attribute('href')==row['source_url'] and json.loads(el.get_attribute('data-crosswalk-card-ids'))==row['card_ids'] and row['status'].replace('_',' ').lower() in el.locator('.crosswalk-kind').inner_text().lower() and 'не е официалният текст' in el.inner_text())
     count_ok=pg.locator('#status').inner_text().startswith(f'Резултати: {len(row["card_ids"]) if mode=="rules" else 1} ·') and (len(article_ids)==len(row['card_ids']) if mode=='rules' else not article_ids)
     report['exact_cases'].append({'source_id':row['source_id'],'form':form,'mode':mode,'status':row['status'],'source_url':row['source_url'],'expected_ids':row['card_ids'],'actual_ids':actual_ids,'cli_parity':cli_ok,'metadata_parity':metadata_ok,'count_parity':count_ok,'passed':cli_ok and metadata_ok and count_ok and actual_ids==row['card_ids']})
  check('All 92 combinations: 23 exact IDs and URLs in Rules and Coverage',len(report['exact_cases'])==92 and all(x['passed'] for x in report['exact_cases']))
  for q,count in [('3080',73),('3520',9)]:
   expected=cli('section',q);query('rules',q);check('Legacy exact Rules '+q,len(expected)==count and pg.locator('.source-crosswalk').count()==0 and pg.locator('main article h2').all_text_contents()==[c['title'] for c in expected])
  expected=cli('coverage','grammar');query('coverage','grammar');check('Legacy coverage alias',bool(expected) and pg.locator('.source-crosswalk').count()==0 and pg.locator('main article h2').all_text_contents()==[x['area'] for x in expected])
  query('ask','punctuation when someone speaks');expected=cli('ask','punctuation when someone speaks')['results'];actual=[x.split(' · ')[-2] for x in pg.locator('main article small').all_text_contents()];check('Legacy natural Ask',actual==[x['id'] for x in expected] and pg.locator('.source-crosswalk').count()==0)
  query('ask','93');check('Crosswalk ID does not intercept Ask',pg.locator('.source-crosswalk').count()==0 and pg.locator('#status').get_attribute('data-ranking')=='classic')
  invalid=['https://example.org/rechnik/93','93 and 479','https://beron.mon.bg/rechnik/93?x=1','https://BERON.mon.bg/rechnik/93','99999999','https://beron.mon.bg/rechnik/x/93','093'];invalid_results=[]
  for q in invalid:
   for mode,cmd in [('rules','section'),('coverage','coverage')]:
    query(mode,q);expected=cli(cmd,q);ok=pg.locator('.source-crosswalk').count()==0 and not any('source_crosswalk' in x for x in expected);invalid_results.append({'query':q,'mode':mode,'passed':ok})
  check('Invalid or non-exact locators never trigger crosswalk',all(x['passed'] for x in invalid_results),invalid_results)
  # In-memory negative test only; never modify local data files.
  for name,change in [('missing_card','{...old,card_ids:["missing-test-card"]}'),('duplicate_card','{...old,card_ids:[old.card_ids[0],old.card_ids[0]]}'),('bad_url','{...old,source_url:"https://example.org/93"}')]:
   pg.evaluate('(change)=>{const map=db["language-scope"].source_crosswalk;window.__qaOldCrosswalk=map["93"];const old=window.__qaOldCrosswalk;map["93"]=change==="missing_card"?{...old,card_ids:["missing-test-card"]}:change==="duplicate_card"?{...old,card_ids:[old.card_ids[0],old.card_ids[0]]}:{...old,source_url:"https://example.org/93"}}',name)
   try:query('rules','93');check('Malformed crosswalk fails closed: '+name,pg.locator('.source-crosswalk').count()==0 and pg.locator('main article').count()==0 and bool(pg.locator('#status').inner_text()))
   finally:pg.evaluate('()=>{db["language-scope"].source_crosswalk["93"]=window.__qaOldCrosswalk;delete window.__qaOldCrosswalk}')
  query('rules','93');pg.set_viewport_size({'width':384,'height':800});check('Rules crosswalk stays inside 384px viewport',pg.evaluate('document.documentElement.scrollWidth <= innerWidth') and pg.locator('.source-crosswalk').evaluate('(e)=>e.getBoundingClientRect().right<=innerWidth+1'))
  query('coverage','93');check('Coverage crosswalk stays inside 384px viewport',pg.evaluate('document.documentElement.scrollWidth <= innerWidth') and pg.locator('.source-crosswalk').evaluate('(e)=>e.getBoundingClientRect().right<=innerWidth+1'))
  pg.locator('footer a[href="SOURCE-CROSSWALK.html"]').click();check('Local footer navigation reaches generated crosswalk page',pg.url==(ROOT/'SOURCE-CROSSWALK.html').as_uri());check('Standalone crosswalk fits 384px viewport',pg.evaluate('document.documentElement.scrollWidth <= innerWidth'));check('Standalone exact mapping rows and links',pg.locator('main article').count()==23 and {x for x in pg.locator('main article a[href^="https://beron.mon.bg/rechnik/"]').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))')}=={r['source_url'] for r in rows})
  br.close()
 check('No HTTP(S) requests',not network,network);check('No JS errors',not errors,errors);check('No failed resources',not failed,failed)
 report['functional_passed']=sum(c['passed'] for c in report['checks']);report['functional_total']=len(report['checks']);report['exact_passed']=sum(c['passed'] for c in report['exact_cases']);a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'functional_passed':report['functional_passed'],'functional_total':report['functional_total'],'exact_passed':report['exact_passed'],'exact_total':len(report['exact_cases']),'failures':[c['name'] for c in report['checks'] if not c['passed']]},ensure_ascii=False));
 if not all(c['passed'] for c in report['checks']):raise SystemExit(1)
if __name__=='__main__':main()
