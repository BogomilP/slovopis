"""Reproducible offline file:// acceptance for the v0.6 BVFL browser and prior modes.

Requires Python 3, Playwright Python package, and an already installed local
Chromium executable (or Playwright's installed Chromium). No installation,
remote calls, test fixture downloads or model access are performed. Example:
python -B tests/evaluate_v060_browser.py --browser /path/to/local/chromium
The optional --output path defaults to the current edition's report; never
overwrites historical v0.5 evidence. All CLI operations use the checkout root.
"""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
OLD_MODES=[
 ('synonyms','красив','красив','GPL-2.0-only'),
 ('define','остров','остров','CC BY 3.0'),
 ('spelling','книгите','книга','GPL-2.0-only'),
 ('affix','книга','книги','GPL-2.0-only'),
 ('hyphen','литература','–','GPL-2.0-only'),
 ('frequency','книга','rank','CC BY-SA 3.0'),
 ('morphology','КНИ́ГИТЕ','Ncfp-y','CC BY-SA 4.0'),
 ('transliterate','БЪЛГАРИЯ, София; Щъркел!','BULGARIA, Sofia; Shtarkel!','Bulgarian Transliteration Act'),
 ('sense-context','книга','10060130913','BulSemCor • CC BY-SA 4.0'),
 ('terminology','artificial intelligence','изкуствен интелект','EuroVoc 4.24 • EU COM_REUSE'),
 ('iate-terms','artificial intelligence','изкуствен интелект','IATE historical 2019'),
]
CASES=[
 ('говоря',None,None),('говоря','за',None),('говоря',None,'изричам'),
 ('говоря','за','изричам'),('бавя се',None,None),('разчитам',None,None),
 ('lick%2:35:00::',None,None),('LICK%2:35:00::',None,None),
 ('вися','под',None),('върна се',None,None),('говоря','несъществуващ',None),
 ('zzqx__unattested__!?',None,None),('ГОВОРЯ',None,None),
]
def cli(q,p=None,g=None):
 argv=[sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'valency',q,'--limit','100']
 if p:argv+=['--preposition',p]
 if g:argv+=['--definition-contains',g]
 result=json.loads(subprocess.check_output(argv,cwd=ROOT))
 rows=result['rows'][:];offset=result['next_offset']
 while offset is not None:
  page=json.loads(subprocess.check_output(argv+['--offset',str(offset)],cwd=ROOT))
  rows.extend(page['rows']);offset=page['next_offset']
 result['rows']=rows
 return result
def sha(f):return hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',type=Path);p.add_argument('--output',type=Path,default=ROOT/'tests/V060-BROWSER-ACCEPTANCE.json');args=p.parse_args()
 files=['Lexicon.html','scripts/supplement-web.js','scripts/bvfl-web.js','scripts/bgref.py','scripts/valency.py','data/supplements/bvfl/browser.js','data/supplements/bvfl/frames.json.gz']
 report={'method':__doc__,'tested_sha256':{f:sha(f) for f in files},'checks':[],'old_modes':[],'valency_cases':[],'offline_browser':True}
 def check(name,passed,details=None):report['checks'].append({'name':name,'passed':bool(passed),'details':details})
 remote=[];errors=[];failed=[]
 with sync_playwright() as pw:
  options={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']}
  if args.browser:options['executable_path']=str(args.browser)
  br=pw.chromium.launch(**options);report['browser_version']=br.version
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page()
  pg.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http://','https://')) else None)
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  pg.on('requestfailed',lambda r:failed.append({'scheme':r.url.split(':',1)[0],'failure':r.failure}))
  pg.goto((ROOT/'Lexicon.html').as_uri())
  for mode,q,needle,label in OLD_MODES:
   pg.locator('#mode').select_option(mode);pg.locator('#query').fill(q);pg.locator('#submit').click()
   expect(pg.locator('#status')).not_to_contain_text('Търсене',timeout=20000)
   out=pg.locator('#result').inner_text();count=pg.locator('#result article').count()
   found=needle.casefold() in out.casefold();source=label in out;hidden=pg.locator('#bvfl-filters').is_hidden()
   details={'mode':mode,'query':q,'expected_substring':needle,'source_label':label,'rows':count,'content_found':found,'source_found':source,'valency_filters_hidden':hidden,'passed':found and source and hidden and count>0}
   report['old_modes'].append(details);check('Legacy mode '+mode,details['passed'])
  for q,p,g in CASES:
   expected=cli(q,p,g)
   pg.locator('#mode').select_option('valency');pg.locator('#query').fill(q);pg.locator('#bvfl-prep').fill(p or '');pg.locator('#bvfl-gloss').fill(g or '');pg.locator('#submit').click()
   expect(pg.locator('#status')).not_to_contain_text('Търсене',timeout=20000)
   actual=[];raw=[];page_counts=[]
   while True:
    cards=pg.locator('article[data-row-id]').all();page_counts.append(len(cards))
    for card in cards:
     rid=card.get_attribute('data-row-id');match=card.get_attribute('data-match')
     actual.append((rid,match));pre=card.locator('details pre').all_text_contents()
     raw.append((rid,[json.loads(x) for x in pre]))
    if pg.locator('#bvfl-pager').is_hidden() or pg.locator('#bvfl-next').is_disabled():break
    pg.locator('#bvfl-next').click()
   ex=[(x['row_id'],x['match']) for x in expected['rows']]
   expected_raw=[(x['row_id'],[x['frame_tree']]+([x['definition_tree']] if x['definition_tree'] is not None else [])+([x['definition_attributes']] if x['definition_attributes'] else [])) for x in expected['rows']]
   status=pg.locator('#status').inner_text();ids_match=actual==ex;raw_match=raw==expected_raw
   counts_match=str(expected['candidate_rows'])+' изходни' in status and str(expected['matched_rows'])+' съвпадащи' in status
   outcome_match=(('No exact lemma/key' in status)==(expected['status']=='not_found')) and (('Source rows exist, none match filters' in status)==(expected['status']=='no_matching_frames'))
   detail={'query':q,'preposition':p,'gloss_contains':g,'cli_status':expected['status'],'candidate_rows':expected['candidate_rows'],'matched_rows':expected['matched_rows'],'cli_row_ids_and_match_types':ex,'browser_row_ids_and_match_types':actual,'page_counts':page_counts,'raw_tree_attributes_match':raw_match,'row_id_and_match_types_match':ids_match,'status_counts_match':counts_match,'status_outcome_match':outcome_match,'passed':ids_match and raw_match and counts_match and outcome_match}
   report['valency_cases'].append(detail);check('BVFL '+q+' '+str(p)+' '+str(g),detail['passed'])
   if q=='говоря' and p is None and g is None:check('Three pages expose all 35 rows',page_counts==[12,12,11] and pg.locator('#bvfl-prev').is_enabled())
  pg.locator('#query').fill('върна се');pg.locator('#bvfl-prep').fill('');pg.locator('#bvfl-gloss').fill('');pg.locator('#submit').click()
  expect(pg.locator('#status')).not_to_contain_text('Търсене',timeout=20000)
  pg.locator('article details summary').first.click()
  check('Raw tree expands',pg.locator('article details[open]').count()>0)
  pg.set_viewport_size({'width':384,'height':800})
  check('384 px narrow layout with expanded raw tree',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),{'width':384,'height':800})
  check('CSP connect-src none',"connect-src 'none'" in pg.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content'))
  check('Source attribution, catalogue and license links',pg.locator('a[href="https://clada-bg.eu/dictionaries-and-lexical-bases/"]').count()>0 and pg.locator('a[href="https://creativecommons.org/licenses/by/3.0/"]').count()>0 and 'BulTreeBank Group' in pg.locator('#result').inner_text())
  br.close()
 check('Zero HTTP(S) requests',not remote,remote);check('Zero JS errors',not errors,errors);check('Zero failed resource requests',not failed,failed)
 report['functional_passed']=sum(r['passed'] for r in report['checks']);report['functional_total']=len(report['checks'])
 report['old_modes_passed']=sum(r['passed'] for r in report['old_modes']);report['valency_cases_passed']=sum(r['passed'] for r in report['valency_cases'])
 args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:report[k] for k in ('functional_passed','functional_total','old_modes_passed','valency_cases_passed','browser_version')},ensure_ascii=False))
 if not all(r['passed'] for r in report['checks']):raise SystemExit(1)
if __name__=='__main__':main()
