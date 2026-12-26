"""Offline v0.4 file-browser acceptance. No model or internet access required."""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def cli(*args):
 return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args]))
def main():
 p=argparse.ArgumentParser();p.add_argument('--browser',required=True);p.add_argument('--output',required=True,type=Path);args=p.parse_args()
 baseline=json.loads((ROOT/'tests/V040-HELDOUT-BASELINE.json').read_text())
 report={'checks':[],'scope_results':{},'case_parity':[],'lexicon':[]}
 files=['START.html','Lexicon.html','data/cards.js','data/intent.js','scripts/intent.py','scripts/intent-web.js','scripts/supplement-web.js']
 report['tested_sha256']={x:hashlib.sha256((ROOT/x).read_bytes()).hexdigest() for x in files}
 if any(report['tested_sha256'][x]!=v for x,v in baseline['tested_files'].items()):raise RuntimeError('Baseline and browser build differ')
 def check(name,passed,details=None):report['checks'].append({'name':name,'passed':bool(passed),'details':details})
 remote=[];errors=[];failed=[]
 with sync_playwright() as pw:
  br=pw.chromium.launch(executable_path=args.browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking'])
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page()
  pg.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http://','https://')) else None)
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
  pg.on('requestfailed',lambda r:failed.append({'url':r.url,'failure':r.failure}))
  pg.goto((ROOT/'START.html').as_uri());check('Ask by idea default',pg.locator('#mode').input_value()=='ask')
  check('START connect-src none CSP', "connect-src 'none'" in pg.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content'))
  check('Lexicon navigation present',pg.locator('header a[href="Lexicon.html"]').count()>0)
  for row in baseline['cases']:
   pg.locator('#q').fill(row['query']);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   actual=[r.split(' · ')[-2] for r in pg.locator('main article small').all_text_contents()];exp=[x['id'] for x in row['ranked']]
   report['case_parity'].append({'query':row['query'],'browser':actual,'deterministic_cli':exp,'parity':actual==exp})
  check('All frozen deterministic queries match browser',all(r['parity'] for r in report['case_parity']))
  for scope,count in [('3080',73),('https://beron.mon.bg/rechnik/3080',73),('3520',9),('https://beron.mon.bg/rechnik/3520',9),('1936',82),('https://beron.mon.bg/rechnik/1936',82),('orthography',52),('grammar',50),('punctuation',82),('capitalization',24),('compounds',27),('names',13),('formatting',73)]:
   rows=cli('section',scope);expected=[r['title'] for r in rows]
   pg.locator('#mode').select_option('rules');pg.locator('#q').fill(scope);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   got=pg.locator('main article h2').all_text_contents()
   report['scope_results'][scope]={'expected_count':count,'cli':len(rows),'browser':len(got),'parity':got==expected and len(rows)==count}
  check('All scopes equal CLI and expected count',all(r['parity'] for r in report['scope_results'].values()))
  check('3080 starts with overview',cli('section','3080')[0]['id']=='formatting-map')
  pg.set_viewport_size({'width':384,'height':800});check('START narrow layout',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'))
  pg.set_viewport_size({'width':1000,'height':920});pg.goto((ROOT/'Lexicon.html').as_uri())
  check('Lexicon connect-src none CSP',"connect-src 'none'" in pg.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content'))
  samples=[('synonyms','красив','красив','GPL-2.0-only'),('define','остров','остров','CC BY 3.0'),('spelling','книгите','книга','GPL-2.0-only'),('affix','книга','книги','GPL-2.0-only'),('hyphen','литература','–','GPL-2.0-only'),('frequency','книга','rank','CC BY-SA 3.0'),('morphology','КНИ́ГИТЕ','Ncfp-y','CC BY-SA 4.0'),('transliterate','БЪЛГАРИЯ, София; Щъркел!','BULGARIA, Sofia; Shtarkel!','Bulgarian Transliteration Act'),('sense-context','книга','10060130913','BulSemCor • CC BY-SA 4.0'),('terminology','artificial intelligence','изкуствен интелект','EuroVoc 4.24 • EU COM_REUSE'),('morphology','zzqxv_unattested','',''),('sense-context','zzqxv_unattested','',''),('terminology','zzqxv_unattested','','')]
  for mode,q,needle,label in samples:
   pg.locator('#mode').select_option(mode);pg.locator('#query').fill(q);pg.locator('#submit').click();expect(pg.locator('#status')).not_to_contain_text('Търсене',timeout=20000)
   status=pg.locator('#status').inner_text();out=pg.locator('#result').inner_text();count=pg.locator('#result article').count()
   ok=bool(count and needle.casefold() in out.casefold() and label in out) if needle else not count and 'No match' in status
   report['lexicon'].append({'mode':mode,'query':q,'needle':needle,'source_label':label,'count':count,'status':status,'passed':ok and 'Local data error' not in status})
   if mode=='morphology' and needle and count:check('Morphology browser distinguishes both licenses','CC BY-SA 4.0' in out and 'GPL-3.0' in out)
  check('All ten modes + three missing-word probes',all(r['passed'] for r in report['lexicon']))
  pg.set_viewport_size({'width':384,'height':800});check('Lexicon narrow layout',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'))
  check('Zero HTTP(S) requests',not remote,remote);check('Zero JS errors',not errors,errors);check('Zero failed resources',not failed,failed)
  report['browser_version']=br.version;br.close()
 report['browser_cli_parity']=sum(r['parity'] for r in report['case_parity']);report['functional_passed']=sum(r['passed'] for r in report['checks'])
 args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='case_parity'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
