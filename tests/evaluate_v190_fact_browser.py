"""Offline current finite review page: all themes/checks/source links and inventory; mobile/desktop."""
from pathlib import Path
import argparse,json,hashlib,sys
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--desktop-shot',type=Path);p.add_argument('--mobile-shot',type=Path);a=p.parse_args();d=json.loads((ROOT/'references/FACT-COVERAGE.json').read_bytes());checks=[];remote=[];errors=[];failed=[]
 def check(name,value):checks.append({'name':name,'passed':bool(value)});assert value,name
 with sync_playwright()as pw:
  b=pw.chromium.launch(executable_path=a.browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']);cx=b.new_context(offline=True,viewport={'width':1200,'height':900});pg=cx.new_page();pg.on('request',lambda r:remote.append(r.url)if r.url.startswith(('http://','https://'))else None);pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('console',lambda m:errors.append(m.text)if m.type=='error'else None);pg.on('requestfailed',lambda r:failed.append({'scheme':r.url.split(':',1)[0],'failure':r.failure}));pg.goto((ROOT/'START.html').as_uri());link=pg.locator('a[href="FACT-COVERAGE.html"]');check('New stable reader links to local matrix',link.count()==1);link.click();expect(pg.locator('h1')).to_contain_text('Какво знаем');check('Correct local URL',pg.url==(ROOT/'FACT-COVERAGE.html').as_uri());check('Static no script',pg.locator('script').count()==0);check('Visible no official denominator', 'not the total number of Bulgarian language rules' in pg.locator('main').inner_text());check('Exact six displayed metrics',[x.text_content().strip()for x in pg.locator('.metric b').all()]==['626','34','102','65','10','27']);check('12 navigation root rows',pg.locator('section table tbody tr').count()==12)
  nr=pg.locator('section table tbody tr').all();forbidden=False
  for row,r in zip(nr,d['navigation_roots']):
   t=row.locator('td');check('Root '+str(r['root_id']),t.nth(0).locator('a').get_attribute('href')==r['source_url'] and t.nth(1).inner_text()==f"{r['structured_navigation']}/{r['observed_navigation']}" and t.nth(2).inner_text()==f"{r['structured_content']}/{r['observed_content']}" and t.nth(3).inner_text()==f"{r['structured_terminal']}+{r['bridge_only_terminal']}/{r['observed_terminal']}" and int(t.nth(4).inner_text())==r['uncited_nonterminal_navigation'])
  check('All themes + inventory',pg.locator('details').count()==35)
  for t in d['themes']:
   det=pg.locator('details#'+t['id']);check('Theme '+t['id'],det.count()==1 and t['title_bg'] in det.locator('summary').inner_text());det.locator('summary').click();arts=det.locator('article').all();check('Theme check count '+t['id'],len(arts)==len(t['checks']))
   for z,el in zip(t['checks'],arts):
    links=el.locator('a').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))');codes=el.locator('code').all_text_contents();check('Exact check '+z['id'],z['question_bg']in el.inner_text() and z['depth_notice']in el.inner_text() and codes==[z['id'],*z['card_ids']] and links==[ *z['local_note_source_urls'], *z['additional_source_urls']])
   det.locator('summary').click()
  inventory=pg.locator('details').last;inventory.locator('summary').click();rows=inventory.locator('tbody tr');check('Exact all 626 inventory rows',rows.count()==626);ui=rows.evaluate_all('(rs)=>rs.map(r=>({id:r.querySelector("code").textContent, title:r.cells[0].textContent, scopes:r.cells[1].textContent, url:r.cells[2].querySelector("a").getAttribute("href")}))');check('All note IDs, source links, scopes and titles',all(a['id']==z['id'] and z['title_bg'] in a['title'] and a['scopes']==(', '.join(z['scopes'])or'Orientation') and a['url']==z['primary_url']for a,z in zip(ui,d['inventory'])));inventory.locator('summary').click();pg.evaluate('window.scrollTo(0,0)')
  check('Desktop no horizontal overflow',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'))
  if a.desktop_shot:pg.screenshot(path=str(a.desktop_shot),full_page=False)
  pg.set_viewport_size({'width':390,'height':844});pg.reload();pg.locator('details#simple-and-embedded-punctuation summary').click();check('Mobile no horizontal overflow with opened thematic detail',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'));pg.evaluate('window.scrollTo(0,0)')
  if a.mobile_shot:pg.screenshot(path=str(a.mobile_shot),full_page=False)
  pg.locator('a[href="START.html"]').click();expect(pg.locator('#mode')).to_be_visible();check('Return to existing reader',pg.url==(ROOT/'START.html').as_uri());b.close()
 check('No network/JS/resource failures',not remote and not errors and not failed)
 report={'edition':'0.19.0','tested_sha256':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()for f in ('FACT-COVERAGE.html','START.html','references/FACT-COVERAGE.json')},'checks':checks,'passed':len(checks),'total':len(checks),'themes_verified':34,'review_checks_verified':102,'inventory_note_rows_verified':626,'navigation_root_rows_verified':12,'remote_requests':remote,'errors':errors,'resource_failures':failed}
 a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('finite review browser',len(checks),'checks passed, 102 review rows, 626 inventory and 12 navigation roots')
if __name__=='__main__':main()
