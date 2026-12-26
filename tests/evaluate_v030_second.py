"""Frozen, manually authored broad retrieval evaluation; no query tuning.
Run on the completed index with --browser /path/to/chromium and optional --out.
These questions were written from card IDs/titles, not routes, aliases, prior rankings,
or generated training queries. Targeting known topics is a purposeful coverage sample,
not a representative benchmark of real user traffic.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CASES=[('Като кажа „прагове“, чувам г ясно, а в единствено число често звучи като к. Коя буква трябва да остане?', 'orth-principle-sound-check'), ('Can the same family of adjectives change a vowel when the stress moves onto a different syllable?', 'orth-yat-unstressed'), ('На български при фамилии от други езици има две еднакви съседни букви. Дали задължително ги запазваме?', 'orth-foreign-double'), ('I am addressing someone named a profession in masculine gender, how would I form the direct call as opposed to just mentioning them?', 'gram-vocative-masc'), ('Как се пише множественото число на съществително което завършва на -ий, и има ли два пъти и накрая?', 'gram-plural-double-i'), ('My sentence says the woman and her colleagues completed the task, with one noun phrase introduced by “with”. Which number should the verb use?', 'gram-agree-with'), ('Отваряйки вратата, токът изгасна. Какво е проблемно в построението, ако отварянето е действие на човек?', 'gram-gerund-subject'), ('I am writing the names of the unit watt and of a scientist, but the unit came from the name of a person. Same capital letter?', 'cap-measure-currency'), ('Пиша за художници с типично импресионистично течение и за музикалните жанрове. Започват ли с големи букви?', 'cap-art-religion'), ('A local government committee is mentioned by its full name first and by a single shortened reference later in the same document. How to capitalize that later reference?', 'cap-short-institution'), ('Имам дума за машина, която измерва количество вода. Защо две основи образуват една дума, а не се разделят?', 'compound-sub-noun'), ('When I describe a thing in the superlative, how do I join the particle to the word?', 'compound-degree-emphasis'), ('При отрицание на термина искам изрично да противопоставя друго качество: не красив, а функционален. Оставям ли разстояние между думите?', 'compound-not-adjective'), ('There is a phrase meaning as a consequence, but a very similar phrase is about that object. When is a space necessary?', 'compound-conjunction-sense'), ('Как се предава чужда фамилия, ако произношението на буквите по английски не е същото като в оригиналния език?', 'names-translation-or-script'), ('Suppose I cite an actual company officer’s official signature, and I also use a Cyrillic adaptation of the same name elsewhere. What should the official document preserve?', 'names-original-identity'), ('Пиша „като лекар“ и след това пояснявам роля, а не допълнителна черта в изречението. Трябва ли знак пред като?', 'punct-comma-kato'), ('Where does the mark go in a two-word conjunction which introduces the intended purpose of an action – in front of both words, or inside?', 'punct-comma-complex-conjunction'), ('При изброяване на два дълги свързани откъса, които вече съдържат по няколко запетаи, има ли друг подходящ междинен знак?', 'punct-semicolon-clause'), ('A resident appears in a report with a name in quotes because it is a metaphorical description, not his actual name. How do you signal deliberate irony?', 'punct-quotes-figurative'), ('What is the proper storage temperature for raw pork in a refrigerator?', None), ('Кога трябва да пресадя лимон в по-голяма саксия?', None)]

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
  for scope in ('3080','https://beron.mon.bg/rechnik/3080','3520','https://beron.mon.bg/rechnik/3520','orthography','grammar','punctuation','capitalization','compounds','names','formatting'):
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
