"""Frozen, manually authored broad retrieval evaluation; no query tuning.
Run on the completed index with --browser /path/to/chromium and optional --out.
These questions were written from card IDs/titles, not routes, aliases, prior rankings,
or generated training queries. Targeting known topics is a purposeful coverage sample,
not a representative benchmark of real user traffic.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CASES=[
 ('Why do I hear a hard vowel at the end of the verb although the written form seems to use the other letter?', 'orth-letter-a-ending'),
 ('Дали се променя буквата, когато гласната преди съгласните р и л си сменя мястото?', 'orth-r-schwa'),
 ('Ако думата е „стра̀нен“ какво става с броя на буквите при описание на жена?', 'orth-double-n-adjective'),
 ('I am wrapping a word across two lines but it has a soft sign near the end. Is splitting it just like other letters?', 'orth-break-soft-sign'),
 ('При писане на няколко страници числа след думите за тегло трябва ли да слагам точка?', 'orth-abbrev-units'),
 ('I am counting programmers at the office, are their job nouns written in that special counting form?', 'gram-count-person-object'),
 ('Момчето чете книгата на баща си, но изречението има и друг подлог. Как да реша чий е предметът?', 'gram-owner-nested'),
 ('I wrote a polite message to a single woman. Do the words describing her have to be plural simply because I use the polite you?', 'gram-polite-one-many'),
 ('Отделната дума за професия до името на Мария граматически остава от мъжки род. А сказуемното определение?', 'gram-agree-title'),
 ('If the subject is not doing the action because the sentence is passive, does the noun still get its long ending?', 'gram-article-passive'),
 ('If the name of a research institution has five words, should every word start like an English headline?', 'cap-title-multiword'),
 ('Винаги ли трябва да започвам думите януари и петък с голяма буква в дата?', 'cap-calendar-dates'),
 ('I mean the planet we live on rather than the dirt in a flowerpot, how should I write the word?', 'cap-earth-or-ground'),
 ('Слагаме ли малка черта в думата за дете, което току-що е навършило 9?', 'compound-adj-numeral'),
 ('The term has a first piece that is an independent English loan used before a Bulgarian noun, like парти. Is it always joined?', 'compound-foreign-independent'),
 ('Искам да пиша, че ще присъстват не точно осем, а осем или девет човека, с две непосредствено съседни думи.', 'compound-hyphen-numbers'),
 ('Which alphabet system should I apply if Bulgarian street names have to appear in Latin letters?', 'names-latin-law'),
 ('Двете съседни изречения нямат глагол във второто, защото той се подразбира от първото. Как го отбелязвам?', 'punct-dash-ellipsis'),
 ('Does a short introductory phrase like perhaps always need commas on both sides?', 'punct-comma-particles-no'),
 ('Има думи в последния ред след въпросителна дума, но после основната мисъл продължава. Къде е краят на зависимото питане?', 'punct-comma-interrogative-middle'),
 ('A fraction of a euro in Bulgarian prose: should I use the same dot as English decimals?', 'punct-numeric-decimal'),
 ('Гледам два варианта в един кратък надпис, искам знак като черта, наклонена настрани, между тях.', 'punct-slash-pairs'),
 ('How many protein grams are in a boiled chicken breast?', None),
 ('Кой е най-добър сорт краставици за оранжерията?', None),
]

def cli(*args):
 return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args]))
def digest(path):
 return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--browser',required=True);parser.add_argument('--out',type=Path);args=parser.parse_args()
 from playwright.sync_api import sync_playwright,expect
 report={'design':__doc__,'checks':[],'cases':[],'scope_results':{},'lexicon':[]}
 check=lambda name,passed,details=None:report['checks'].append({'name':name,'passed':bool(passed),'details':details})
 files=['START.html','Lexicon.html','data/cards.js','data/intent.js','scripts/intent.py','scripts/intent-web.js','scripts/supplement-web.js','scripts/advanced_morphology.py','scripts/transliteration.py','Guide-BG.pdf']
 report['tested_sha256']={x:digest(ROOT/x) for x in files}
 for q,target in CASES:
  r=cli('ask',q);ranked=[x['id'] for x in r['results']]
  report['cases'].append(dict(query=q,target=target,ranked=ranked,rank=ranked.index(target)+1 if target in ranked else None,rejected=not ranked if target is None else None))
 remote=[];errors=[];failed=[]
 with sync_playwright() as pw:
  br=pw.chromium.launch(executable_path=args.browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking'])
  cx=br.new_context(offline=True,viewport={'width':1000,'height':920});pg=cx.new_page()
  pg.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http://','https://')) else None)
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
  pg.on('requestfailed',lambda r:failed.append({'url':r.url,'failure':r.failure}))
  pg.goto((ROOT/'START.html').as_uri());check('Ask by idea default',pg.locator('#mode').input_value()=='ask')
  check('Lexicon navigation present',pg.locator('header a[href="Lexicon.html"]').count()>0)
  for row in report['cases']:
   pg.locator('#q').fill(row['query']);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   actual=[r.split(' · ')[-2] for r in pg.locator('main article small').all_text_contents()];row['browser_ranked']=actual;row['parity']=actual==row['ranked']
  check('Browser/CLI ranking parity',all(r['parity'] for r in report['cases']))
  for scope in ('3080','https://beron.mon.bg/rechnik/3080','orthography','grammar','punctuation','capitalization','compounds','names','formatting'):
   rows=cli('section',scope);expected=[r['title'] for r in rows]
   pg.locator('#mode').select_option('rules');pg.locator('#q').fill(scope);pg.locator('#go').click();expect(pg.locator('#status')).not_to_contain_text('Търсене')
   got=pg.locator('main article h2').all_text_contents()
   report['scope_results'][scope]={'cli':len(rows),'browser':len(got),'parity':got==expected}
  check('All scope lists equal CLI',all(r['cli'] and r['parity'] for r in report['scope_results'].values()))
  check('3080 count and first card',len(cli('section','3080'))==73 and cli('section','3080')[0]['id']=='formatting-map')
  pg.set_viewport_size({'width':384,'height':800});check('START narrow layout',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'))
  pg.set_viewport_size({'width':1000,'height':920});pg.goto((ROOT/'Lexicon.html').as_uri())
  for mode,q,needle in [('synonyms','красив','красив'),('define','остров','остров'),('spelling','книгите','книга'),('affix','книга','книги'),('hyphen','литература','–'),('frequency','книга','rank'),('morphology','КНИ́ГИТЕ','Ncfp-y'),('transliterate','БЪЛГАРИЯ, София; Щъркел!','BULGARIA, Sofia; Shtarkel!'),('morphology','zzqxv_unattested','')]:
   pg.locator('#mode').select_option(mode);pg.locator('#query').fill(q);pg.locator('#submit').click();expect(pg.locator('#status')).not_to_contain_text('Търсене',timeout=20000)
   status=pg.locator('#status').inner_text();out=pg.locator('#result').inner_text();count=pg.locator('#result article').count()
   ok=bool(count and needle.casefold() in out.casefold()) if needle else not count and 'No match' in status
   report['lexicon'].append({'mode':mode,'query':q,'needle':needle,'count':count,'status':status,'passed':ok and 'Local data error' not in status})
   if mode=='morphology' and needle and count:
    check('Morphology browser distinguishes both licenses','CC BY-SA 4.0' in out and 'GPL-3.0' in out)
  check('Eight modes + missing word',all(r['passed'] for r in report['lexicon']))
  pg.set_viewport_size({'width':384,'height':800});check('Lexicon narrow layout',pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'))
  check('Zero HTTP(S) requests',not remote,remote);check('Zero JS errors',not errors,errors);check('Zero failed resources',not failed,failed)
  report['browser_version']=br.version;br.close()
 pos=[r for r in report['cases'] if r['target']];neg=[r for r in report['cases'] if not r['target']]
 report['metrics']={'in_scope':len(pos),'target_top1':sum(r['rank']==1 for r in pos),'target_top3':sum(bool(r['rank'] and r['rank']<=3) for r in pos),'out_of_scope':len(neg),'unrelated_no_match':sum(r['rejected'] for r in neg),'browser_cli_parity':sum(r['parity'] for r in report['cases'])}
 if args.out:args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
