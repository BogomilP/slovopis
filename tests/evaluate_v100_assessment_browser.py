"""Offline DOM checks for the advisory assessment contract, local Chromium only."""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--browser',required=True);p.add_argument('--output',type=Path);a=p.parse_args()
 queries=['gram-article-soft','3080','https://beron.mon.bg/rechnik/3520','how do I put punctuation when people speak in a novel','zqxvzzqvv zqxvzzqvv','syntax-v060-arguments-adjuncts','syntax-v060-share-recipient','Кога да избера друга форма?']
 rows=[];remote=[];errors=[]
 with sync_playwright() as pw:
  br=pw.chromium.launch(executable_path=a.browser,headless=True,args=['--no-sandbox','--disable-background-networking'])
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page()
  pg.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http://','https://')) else None);pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((ROOT/'START.html').as_uri())
  for q in queries:
   expected=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'ask',q]))['assessment']
   pg.locator('#q').fill(q);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   actual=pg.evaluate('(q)=>iAssess(q,iAsk(q))',q)
   status=pg.locator('#status');shown=status.get_attribute('data-assessment-selection');action=status.get_attribute('data-assessment-action')
   assert actual==expected and shown==expected['selection'] and action==expected['recommended_action'],q
   ev=expected['evidence']
   for index,x in enumerate(ev):
    row=pg.locator('main article').nth(index)
    assert row.get_attribute('data-source-kind')==x['source_kind'] and row.get_attribute('data-match-basis')==x['match_basis'],(q,index)
   assert 'контекст' in status.inner_text().lower() or 'пример' in status.inner_text().lower(),q
   rows.append({'query':q,'assessment':actual,'rendered_status':status.inner_text(),'passed':True})
  pg.set_viewport_size({'width':384,'height':800});assert pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
  br.close()
 assert not remote and not errors
 r={'cases':rows,'network_requests':len(remote),'javascript_errors':len(errors),'narrow_px':384,'tested_sha256':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ('START.html','scripts/intent.py','scripts/intent-web.js','data/intent.js')}}
 if a.output:a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print('Assessment DOM parity',len(rows),'/',len(queries),'no external requests/errors')
if __name__=='__main__':main()
