"""Offline v0.20 finite review: exact authority, closure, themes, links and inventory in Chromium."""
from pathlib import Path
import argparse,json,hashlib,sys
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--desktop-shot',type=Path);p.add_argument('--mobile-shot',type=Path);a=p.parse_args();d=json.loads((ROOT/'references/FACT-COVERAGE.json').read_bytes());checks=[];remote=[];errors=[];failed=[]
 def check(name,value):checks.append({'name':name,'passed':bool(value)});assert value,name
 with sync_playwright()as pw:
  b=pw.chromium.launch(executable_path=a.browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']);cx=b.new_context(offline=True,viewport={'width':1200,'height':900});pg=cx.new_page();pg.on('request',lambda r:remote.append(r.url)if r.url.startswith(('http://','https://'))else None);pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('console',lambda m:errors.append(m.text)if m.type=='error'else None);pg.on('requestfailed',lambda r:failed.append({'scheme':r.url.split(':',1)[0],'failure':r.failure}));pg.goto((ROOT/'START.html').as_uri());link=pg.locator('a[href="FACT-COVERAGE.html"]');check('New stable reader links to local matrix',link.count()==1);link.click();expect(pg.locator('h1')).to_contain_text('Какво знаем');check('Correct local URL',pg.url==(ROOT/'FACT-COVERAGE.html').as_uri());check('Static no script',pg.locator('script').count()==0);check('Visible no official denominator', 'not the total number of Bulgarian language rules' in pg.locator('main').inner_text());check('Exact eight displayed metrics',[x.text_content().strip()for x in pg.locator('.metric b').all()]==['637','634','3','34','102','75','0','27']);check('12 navigation root rows',pg.locator('section table tbody tr').count()==12)
  nr=pg.locator('section table tbody tr').all();forbidden=False
  for row,r in zip(nr,d['navigation_roots']):
   t=row.locator('td');check('Root '+str(r['root_id']),t.nth(0).locator('a').get_attribute('href')==r['source_url'] and t.nth(1).inner_text()==f"{r['structured_navigation']}/{r['observed_navigation']}" and t.nth(2).inner_text()==f"{r['structured_content']}/{r['observed_content']}" and t.nth(3).inner_text()==f"{r['structured_terminal']}+{r['bridge_only_terminal']}/{r['observed_terminal']}" and int(t.nth(4).inner_text())==r['uncited_nonterminal_navigation'])
  check('All themes + inventory + authority + closure',pg.locator('details').count()==51)
  check('Counted scope and caveat are visible','634 notes have thematic scopes; 3 orientation/source notes remain separately indexed' in pg.locator('main').inner_text() and 'No automatic editing, no correctness verdict' in pg.locator('main').inner_text())
  # Match all actual nested fields (keys, field types, scalar values, URL hrefs and list order) to independent exact source records.
  authority=json.loads((ROOT/'references/MORPHOSYNTAX-AUTHORITY-AUDIT.json').read_bytes())['domains'];closure=json.loads((ROOT/'references/FACT-CLOSURE-v200.json').read_bytes())['closed_selected_checks'];check('Matrix authority and closure exact source records',d['authority_domains']==authority and d['closure']==closure)
  def expected(v):
   if isinstance(v,dict):return {'type':'object','value':[[str(k).replace('_',' '),expected(a)] for k,a in v.items()]}
   if isinstance(v,list):return {'type':'array','value':[expected(a) for a in v]}
   if v is None:return {'type':'text','value':'Not verified / unknown'}
   if isinstance(v,str)and v.startswith('https://'):return {'type':'url','value':v,'href':v}
   return {'type':'text','value':str(v)}
  extractor="""el => { const f = e => {const kids=Array.from(e.children); if(kids.length===1 && kids[0].tagName==='DL'){const n=Array.from(kids[0].children);return {type:'object',value:n.filter((_,i)=>i%2===0).map((k,i)=>[k.textContent,f(n[i*2+1])])};} if(kids.length===1&&kids[0].tagName==='UL')return {type:'array',value:Array.from(kids[0].children).map(f)}; if(kids.length===1&&kids[0].tagName==='A')return {type:'url',value:kids[0].textContent,href:kids[0].getAttribute('href')}; return {type:'text',value:e.textContent};}; const wrapper=document.createElement('div');wrapper.appendChild(el.querySelector(':scope > dl').cloneNode(true));return f(wrapper); }"""
  for title,records,label in [('Authority domains',authority,'label_bg'),('Selected check closures',closure,'check_id')]:
   sec=pg.locator('section').filter(has=pg.locator('h2',has_text=title));check(title+' section exists',sec.count()==1);details=sec.locator('details');check(title+' exact row total',details.count()==len(records))
   for r,det in zip(records,details.all()):
    check(title+' exact summary '+r[label],r[label] in det.locator('summary').inner_text());det.locator('summary').click();check(title+' exact nested record '+r[label],det.evaluate(extractor)==expected(r));det.locator('summary').click()
  links=pg.locator('a[href^="references/"]').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))');required=['references/FACT-COVERAGE.json','references/MORPHOSYNTAX-AUTHORITY.md','references/MORPHOSYNTAX-AUTHORITY-AUDIT.json','references/FACT-CLOSURE-v200.json','references/FACT-REVIEW-CHECKS-v190.json'];check('Local authority, closure and matrix links exist',all(x in links and (ROOT/x).is_file() for x in required))
  for t in d['themes']:
   det=pg.locator('details#'+t['id']);check('Theme '+t['id'],det.count()==1 and t['title_bg'] in det.locator('summary').inner_text());det.locator('summary').click();arts=det.locator('article').all();check('Theme check count '+t['id'],len(arts)==len(t['checks']))
   for z,el in zip(t['checks'],arts):
    links=el.locator('a').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))');codes=el.locator('code').all_text_contents();check('Exact check '+z['id'],z['question_bg']in el.inner_text() and z['depth_notice']in el.inner_text() and codes==[z['id'],*z['card_ids']] and links==[ *z['local_note_source_urls'], *z['additional_source_urls']])
   det.locator('summary').click()
  inventory=pg.locator('details').last;inventory.locator('summary').click();rows=inventory.locator('tbody tr');check('Exact all 637 inventory rows',rows.count()==637);ui=rows.evaluate_all('(rs)=>rs.map(r=>({id:r.querySelector("code").textContent, title:r.cells[0].textContent, scopes:r.cells[1].textContent, url:r.cells[2].querySelector("a").getAttribute("href")}))');check('All note IDs, source links, scopes and titles',all(a['id']==z['id'] and z['title_bg'] in a['title'] and a['scopes']==(', '.join(z['scopes'])or'Orientation') and a['url']==z['primary_url']for a,z in zip(ui,d['inventory'])));inventory.locator('summary').click();pg.evaluate('window.scrollTo(0,0)')
  check('Desktop no horizontal overflow',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'))
  if a.desktop_shot:pg.screenshot(path=str(a.desktop_shot),full_page=False)
  pg.set_viewport_size({'width':390,'height':844});pg.reload();pg.locator('details#simple-and-embedded-punctuation summary').click();check('Mobile no horizontal overflow with opened thematic detail',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'));
  for title in ['Authority domains','Selected check closures']:
   det=pg.locator('section').filter(has=pg.locator('h2',has_text=title)).locator('details').first;det.locator('summary').click();check('Mobile no horizontal overflow with open '+title,pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'));det.locator('summary').click()
  pg.evaluate('window.scrollTo(0,0)')
  if a.mobile_shot:pg.screenshot(path=str(a.mobile_shot),full_page=False)
  pg.locator('a[href="START.html"]').click();expect(pg.locator('#mode')).to_be_visible();check('Return to existing reader',pg.url==(ROOT/'START.html').as_uri());b.close()
 check('No network/JS/resource failures',not remote and not errors and not failed)
 report={'edition':'0.20.0','tested_sha256':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()for f in ('FACT-COVERAGE.html','START.html','references/FACT-COVERAGE.json','references/MORPHOSYNTAX-AUTHORITY-AUDIT.json','references/FACT-CLOSURE-v200.json','references/FACT-REVIEW-CHECKS-v190.json','references/MORPHOSYNTAX-AUTHORITY.md')},'checks':checks,'passed':len(checks),'total':len(checks),'themes_verified':34,'review_checks_verified':102,'inventory_note_rows_verified':637,'authority_domain_rows_verified':6,'closure_rows_verified':10,'navigation_root_rows_verified':12,'remote_requests':remote,'errors':errors,'resource_failures':failed}
 a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('finite review browser',len(checks),'checks passed, 102 review rows, 637 inventory, 6 authority, 10 closure and 12 navigation roots')
if __name__=='__main__':main()
