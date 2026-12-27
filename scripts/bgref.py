#!/usr/bin/env python3
"""Offline Bulgarian usage and word lookup. Python 3.8+. No network, server or packages."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, unicodedata
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import quote
from intent import ask,SCOPE_GROUPS,RANKING_MODES
from supplement import OPERATIONS
from source_crosswalk import lookup as source_crosswalk_lookup
BASE=Path(__file__).resolve().parents[1]
DATA=BASE/'data'
def norm(s):return unicodedata.normalize('NFC',''.join(c for c in unicodedata.normalize('NFD',s.lower().strip()) if c!='\u0301'))
def bucket(s):return sum((i+1)*ord(c) for i,c in enumerate(s))%128
def load_file(p,key):
 if key=='private' and (p.parent/'private.local.js').is_file():p=p.parent/'private.local.js'
 s=p.read_text(encoding='utf-8').strip()
 prefix='BGLOAD('+json.dumps(key)+','
 if not (s.startswith(prefix) and s.endswith(');')):raise ValueError('Malformed local data: '+str(p.name))
 return json.loads(s[len(prefix):-2])
def shard(typ,q):
 name=typ+str(bucket(q))
 return load_file(DATA/'shards'/(name+'.js'),name).get(q,[])
def meta(rec):
 if rec['source']=='wiktionary':
  u='https://en.wiktionary.org/wiki/'+quote(rec['headword'].replace(' ','_'),safe='')+'#Bulgarian'
  return {'source':'English Wiktionary contributors via Kaikki/Wiktextract','license':'CC BY-SA 4.0','url':u,'official_beron':False}
 return {'source':'UniMorph Bulgarian; upstream credits Wikipedia','license':'CC BY-SA 3.0','url':'https://github.com/unimorph/bul/tree/b60b78dbf1d65867419a260e91ca213dc355c2f3','official_beron':False}
def search(rows,q):
 tokens=norm(q).split()
 return [c for c in rows if all(t in norm(' '.join(str(v) for v in c.values())) for t in tokens)]
def lookup(q,full=False):
 k=norm(q); entries=shard('e',k);heads=shard('r',k)
 out=[]
 for x in entries:
  cx=dict(x);cx['provenance']=meta(x)
  if not full:cx['forms_available']=len(cx.pop('forms',[]))
  out.append(cx)
 matches=[]
 for head in heads:
  for x in shard('e',head):
   forms=[f for f in x.get('forms',[]) if norm(f[0])==k]
   if forms:matches.append({'headword':x['headword'],'source':x['source'],'provenance':meta(x),'forms':forms})
 return {'query':q,'normalized':k,'headword_entries':out,'surface_matches':matches,'caution':'Community lexical evidence, not official verification. Historical/dialectal entries or tables may occur. No match is not a spelling judgement.'}
class Extract(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.stack=[];self.parts=[]
 def handle_starttag(self,t,a):
  if t in ('script','style','template','noscript'):self.stack.append(t)
  if not self.stack and t in ('div','p','li','br','article','section','tr','h1','h2','h3','h4'):self.parts.append('\n')
 def handle_endtag(self,t):
  if self.stack and self.stack[-1]==t:self.stack.pop()
  elif not self.stack and t in ('p','li','div','tr','h1','h2','h3','h4'):self.parts.append('\n')
 def handle_data(self,d):
  if not self.stack:self.parts.append(d)
def import_file(a):
 p=Path(a.path)
 if not p.is_file():raise ValueError('Use a regular local file, not a URL or directory.')
 if p.stat().st_size>64*1024*1024:raise ValueError('Split input into files under 64 MiB.')
 b=p.read_bytes();sha=hashlib.sha256(b).hexdigest();ext=p.suffix.lower();rows=[]
 if ext=='.pdf':
  exe=shutil.which('pdftotext')
  if not exe:raise ValueError('PDF text extraction needs existing pdftotext; alternatively supply a local UTF-8 text export.')
  pr=subprocess.run([exe,'-enc','UTF-8',str(p.resolve()),'-'],check=True,capture_output=True,timeout=90)
  rows=[{'title':p.stem,'text':pr.stdout.decode('utf-8')}]
 elif ext in ('.md','.txt','.html','.htm','.jsonl'):
  s=b.decode('utf-8-sig')
  if ext=='.jsonl':
   for i,line in enumerate(s.splitlines(),1):
    if not line.strip():continue
    x=json.loads(line)
    if not isinstance(x,dict) or not all(isinstance(x.get(k),str) and x[k].strip() for k in ('title','text')):raise ValueError('Expected non-empty title/text strings at line '+str(i))
    rows.append({'title':x['title'],'text':x['text'],'locator':str(x.get('locator',''))})
  elif ext in ('.html','.htm'):
   e=Extract();e.feed(s);e.close();rows=[{'title':p.stem,'text':'\n'.join(x.strip() for x in ''.join(e.parts).splitlines() if x.strip())}]
  else:rows=[{'title':p.stem,'text':s}]
 else:raise ValueError('Supported: TXT, MD, JSONL, static HTML, text PDF (optional pdftotext).')
 if not rows or any(not r['text'].strip() for r in rows):raise ValueError('No usable text. Scans require prior OCR; script-only HTML needs an authorized export.')
 if not a.source.strip() or not a.rights.strip():raise ValueError('Provide a source and your actual rights basis.')
 dest=DATA/'private.js'; prior=load_file(dest,'private');dest=DATA/'private.local.js'
 old={r['id'] for r in prior}
 added=0
 for i,r in enumerate(rows):
  rid=sha+':'+str(i+1)
  if rid in old:continue
  r.update(id=rid,file_sha256=sha,source=a.source,rights=a.rights,source_filename=p.name,authority='user-supplied; rights and provenance described by importer, not independently verified')
  prior.append(r);added+=1
 if added:
  with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=dest.parent,delete=False) as out:
   out.write('BGLOAD("private",'+json.dumps(prior,ensure_ascii=False,separators=(',',':')).replace('\u2028','\\u2028').replace('\u2029','\\u2029')+');\n');tmp=out.name
  os.replace(tmp,dest)
 return {'added':added,'already_present':len(rows)-added,'source_file_unchanged':True,'file_sha256':sha,'private_total':len(prior)}
def coverage(query=''):
    """Return the authored coverage matrix as independently browsable areas."""
    registry=json.loads((BASE/'references'/'LANGUAGE-COVERAGE.json').read_text(encoding='utf-8'))
    q=query.strip().rstrip('/');k=q.casefold()
    mapped=source_crosswalk_lookup(registry,q)
    if mapped is not None:
        group=mapped['group'];g=registry['groups'][group]
        return [dict(group=group,group_label=g['label'],area=mapped['topic_bg'],card_count=len(mapped['card_ids']),card_ids=mapped['card_ids'],source_urls=[mapped['source_url']],gaps=[mapped['scope_note_bg']],authority=mapped['authority'],source_crosswalk=mapped)]
    alias=q.rsplit('/',1)[-1] if q.startswith('https://beron.mon.bg/rechnik/') else k
    selected=registry['sections'].get(alias,{}).get('group')
    rows=[]
    for group,g in registry['groups'].items():
        for area in g['areas']:
            refs=area['verified_reference_urls'];ids=area['card_ids']
            exact=q in refs or (q.isdigit() and any(u=='https://beron.mon.bg/rechnik/'+q for u in refs)) or k in ids
            searchable=norm(group+' '+g['label']+' '+area['label']+' '+' '.join(area['gaps']))
            if not q or (selected==group if selected else (exact or k in searchable)):
                rows.append(dict(group=group,group_label=g['label'],area=area['label'],card_count=area['count'],card_ids=ids,source_urls=refs,gaps=area['gaps'],authority='Independent practical scope; no original official rulebook or complete normative coverage claimed.'))
    return rows

def main():
 if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--semantic-pack',help='Optional explicit absolute local pack; only used for ask');p.add_argument('--semantic-strategy',choices=['supplement','fused'],default='fused');sub=p.add_subparsers(dest='cmd',required=True)
 for m in ['word','forms','rules','docs','section','topics','coverage','fact-coverage','ask','meaning',*OPERATIONS]:
  sp=sub.add_parser(m);sp.add_argument('query',nargs='?' if m in ('rules','docs','topics','coverage','fact-coverage') else None,default='')
  if m=='ask':
   sp.add_argument('--scope',choices=SCOPE_GROUPS,help='Optional explicit local card group; omit to search all cards and online topic pointers.')
   sp.add_argument('--ranking',choices=RANKING_MODES,help='Explicit alternate fielded deterministic lookup; classic/default keeps existing ranking and configured model.')
 sp=sub.add_parser('valency');sp.add_argument('query');sp.add_argument('--preposition');sp.add_argument('--definition-contains');sp.add_argument('--offset',type=int,default=0);sp.add_argument('--limit',type=int,default=12)
 from verb_pattern import TYPED_VALUES,DESCRIPTIONS
 sp=sub.add_parser('verb-pattern',help='Source-scoped historical thematic-class combinations from explicit analyzed features, not a morphology parser.')
 for f,values in TYPED_VALUES.items():sp.add_argument('--'+f,choices=values,help=DESCRIPTIONS[f])
 sp=sub.add_parser('dump');sp.add_argument('kind',choices=['words','rules','docs','topics'])
 sub.add_parser('stats')
 sub.add_parser('beron-coverage', help='Read the dated citation audit, not the official source content')
 sp=sub.add_parser('import-file');sp.add_argument('path');sp.add_argument('--source',required=True);sp.add_argument('--rights',required=True)
 a=p.parse_args()
 if a.cmd in ('word','forms'):ret=lookup(a.query,a.cmd=='forms')
 elif a.cmd=='ask':
  if a.semantic_pack:
   from semantic_intent import ask as semantic_ask
   ret=semantic_ask(a.query,a.semantic_pack,strategy=a.semantic_strategy,scope=a.scope,ranking=a.ranking)
  else:ret=ask(a.query,scope=a.scope,ranking=a.ranking)
 elif a.cmd in OPERATIONS:ret=OPERATIONS[a.cmd](a.query)
 elif a.cmd=='meaning':
  from lexmean import meaning as meaning_search
  ret=meaning_search(a.query)
 elif a.cmd=='valency':
  from valency import lookup as valency_lookup
  ret=valency_lookup(a.query,preposition=a.preposition,definition_contains=a.definition_contains,offset=a.offset,limit=a.limit)
 elif a.cmd=='verb-pattern':
  from verb_pattern import lookup as verb_pattern_lookup,FIELDS as verb_fields
  ret=verb_pattern_lookup(**{f:getattr(a,f) for f in verb_fields})
 elif a.cmd=='coverage':ret=coverage(a.query)
 elif a.cmd=='fact-coverage':
  from fact_coverage import lookup as fact_lookup
  ret=fact_lookup(a.query)
 elif a.cmd=='beron-coverage':
  from beron_coverage import load_audit
  ret=load_audit()
 elif a.cmd=='stats':
  ret=json.loads((DATA/'manifest.json').read_text(encoding='utf-8'));ret['private_records']=len(load_file(DATA/'private.js','private'))
  manifest=json.loads((DATA/'supplements'/'manifest.json').read_text(encoding='utf-8'));ret['supplement_source_rights']=[{k:s[k] for k in ('id','upstream','license','license_reference') if k in s} for s in manifest['sources']]
 elif a.cmd=='import-file':ret=import_file(a)
 elif a.cmd=='dump':
  if a.kind=='words':
   for i in range(128):
    name='e'+str(i)
    for v in load_file(DATA/'shards'/(name+'.js'),name).values():
     for x in v: print(json.dumps({**x,'provenance':meta(x)},ensure_ascii=False))
  else:
   n={'rules':'cards','docs':'private','topics':'topics'}[a.kind]
   for x in load_file(DATA/(n+'.js'),n):print(json.dumps(x,ensure_ascii=False))
  return
 elif a.cmd=='section':
  c=load_file(DATA/'cards.js','cards');q=a.query.strip().rstrip('/')
  registry=json.loads((BASE/'references'/'LANGUAGE-COVERAGE.json').read_text(encoding='utf-8')); mapped=source_crosswalk_lookup(registry,q)
  if mapped is not None:
   by_id={x['id']:x for x in c}
   if any(i not in by_id for i in mapped['card_ids']):raise ValueError('Source crosswalk and canonical notes differ.')
   ret=[{**by_id[i],'source_crosswalk':mapped} for i in mapped['card_ids']]
  else:
   scope=dict(registry['sections']); scope.update(json.loads((BASE/'references'/'FORMATTING-COVERAGE.json').read_text(encoding='utf-8'))['sections']); key=q.rsplit('/',1)[-1] if q.startswith('https://beron.mon.bg/rechnik/') else q.casefold()
   if key in scope:
    by_id={x['id']:x for x in c};ret=[by_id[id] for id in scope[key]['card_ids']]
   else:ret=[x for x in c if x['id']==q.casefold() or any(u.rstrip('/')==q or (q.isdigit() and u.rstrip('/')=='https://beron.mon.bg/rechnik/'+q) for u in [x['url'],*x.get('supporting_urls',[])])]
 else:
  n={'rules':'cards','docs':'private','topics':'topics'}[a.cmd];ret=search(load_file(DATA/(n+'.js'),n),a.query)
 print(json.dumps(ret,ensure_ascii=False,indent=2))
if __name__=='__main__':
 try:main()
 except (OSError,ValueError,subprocess.SubprocessError) as e:
  print(json.dumps({'error':str(e)},ensure_ascii=False),file=sys.stderr);sys.exit(2)
