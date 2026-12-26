"""Offline DOM acceptance for optional explicit thematic intent restriction."""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--browser',required=True);p.add_argument('--output',type=Path);a=p.parse_args()
 cases=[('When should I use a hyphen or dash in Bulgarian?','compounds'),('When should I use a hyphen or dash in Bulgarian?','punctuation'),('gram-article-soft','grammar'),('gram-article-soft','names'),('3080','formatting'),('3080','grammar'),('map-01','names'),('безконтекстен въпрос за дума','usage'),('zqxvzzqvv zqxvzzqvv','orthography'),('punctuation when someone speaks','')]
 out=[];remote=[];errors=[]
 with sync_playwright() as pw:
  br=pw.chromium.launch(executable_path=a.browser,headless=True,args=['--no-sandbox','--disable-background-networking'])
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page()
  pg.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http://','https://')) else None);pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto((ROOT/'START.html').as_uri())
  expect(pg.locator('#askScope')).to_be_visible(timeout=2000)
  assert pg.locator('#askScope').input_value()==''
  for q,g in cases:
   cmd=[sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'ask']+(['--scope',g] if g else [])+[q]
   expected=json.loads(subprocess.check_output(cmd))
   pg.locator('#askScope').select_option(g);pg.locator('#q').fill(q);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   actual=pg.evaluate('([q,g])=>({ids:iAsk(q,5,g||null).map(x=>x.id),assessment:iAssess(q,iAsk(q,5,g||null),g||null),scope:iScope(q,g||null).meta})',[q,g])
   assert actual['ids']==[x['id'] for x in expected['results']] and actual['assessment']==expected['assessment'] and actual['scope']==expected.get('scope'),(q,g)
   status=pg.locator('#status')
   assert status.get_attribute('data-scope-group')==(g or None)
   assert status.get_attribute('data-exact-outside-scope')==(str(expected['scope']['exact_reference_outside_scope']).lower() if g else None)
   assert status.get_attribute('data-assessment-selection')==expected['assessment']['selection']
   assert status.get_attribute('data-assessment-action')==expected['assessment']['recommended_action']
   assert pg.locator('main article').count()==len(actual['ids'])
   if g and expected['scope']['exact_reference_outside_scope']:assert 'извън' in status.inner_text().lower()
   out.append({'query':q,'scope':g or None,'ids':actual['ids'],'assessment':actual['assessment'],'scope_metadata':actual['scope'],'passed':True})
  pg.locator('#mode').select_option('rules');expect(pg.locator('#askScope')).not_to_be_visible()
  pg.locator('#mode').select_option('ask');expect(pg.locator('#askScope')).to_be_visible()
  pg.set_viewport_size({'width':384,'height':800});assert pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
  br.close()
 assert not remote and not errors
 r={'cases':out,'network_requests':len(remote),'javascript_errors':len(errors),'narrow_px':384,'tested_sha256':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ('START.html','scripts/intent.py','scripts/intent-web.js','data/intent.js','data/language-scope.js')}}
 if a.output:a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print('Scope browser parity',len(out),'/',len(cases),'no external requests/errors')
if __name__=='__main__':main()
