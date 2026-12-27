"""Actual offline browser rendering of both corrected records and technical support source."""
from pathlib import Path
import argparse,json,subprocess,sys
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();cards={c['id']:c for c in json.loads((ROOT/'references/editorial-cards.json').read_bytes())};old={x['id']:x['previous_record'] for x in json.loads((ROOT/'references/CORRECTION-EPOCH-v170.json').read_bytes())['corrections']};probes=[];remote=[];errors=[]
 with sync_playwright()as pw:
  b=pw.chromium.launch(executable_path=a.browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']);c=b.new_context(offline=True);pg=c.new_page();pg.on('request',lambda r:remote.append(r.url)if r.url.startswith(('http://','https://'))else None);pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto((ROOT/'START.html').as_uri());expect(pg.locator('#mode')).to_be_visible()
  for ident in ('tag','gram-v110-article-direct-address','punct-candidate-percent-notation',*[k for k in cards if '-v180-' in k]):
   card=cards[ident]
   for q in [ident,card['url'],*card.get('supporting_urls',[])]:
    pg.locator('#mode').select_option('rules');pg.locator('#q').fill(q);pg.locator('#go').click();article=pg.locator('main article').filter(has=pg.get_by_role('heading',name=card['title'],exact=True));expect(article).to_have_count(1,timeout=10000)
    t=article.inner_text();actual=article.locator('a').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))');assert card['body']in t and card['example']in t and set([card['url'],*card.get('supporting_urls',[])])<=set(actual),(ident,q)
    if ident in old:assert old[ident]['body'] not in article.locator('p').all_text_contents()
    probes.append({'id':ident,'query':q,'correct_body':True,'exact_source_links':True})
  b.close()
 assert not remote and not errors
 a.output.write_text(json.dumps({'actual_browser_body_source_checks':probes,'remote':remote,'errors':errors},ensure_ascii=False,indent=2)+'\n');print('Corrected/source body checks',len(probes),'network',len(remote),'errors',len(errors))
if __name__=='__main__':main()
