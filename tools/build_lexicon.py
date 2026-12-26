from pathlib import Path
import collections,json,hashlib,unicodedata,re,shutil
from collections import defaultdict, Counter
import argparse
ap=argparse.ArgumentParser(description="Rebuild from the licensed input snapshots documented in references/BUILD.md. No network.")
ap.add_argument("--kaikki",type=Path,required=True);ap.add_argument("--unimorph",type=Path,required=True);cfg=ap.parse_args()
P=Path(__file__).resolve().parents[1];A=P/'data'
for input_file, expected in [(cfg.kaikki,'eff1e84e80fb566ac1a350915ed24b0473b7cf39914efe50ecc3f13eac99cb5b'),(cfg.unimorph,'bccdd8b4e279e1aa75c8c4667711270289fe15cf6b3c7ecde244a04eca126727')]:
 if hashlib.sha256(input_file.read_bytes()).hexdigest()!=expected:raise SystemExit("Unexpected source snapshot hash: "+str(input_file))
def norm(s):return unicodedata.normalize('NFC', ''.join(ch for ch in unicodedata.normalize('NFD',s.lower().strip()) if ch!='\u0301'))
def bucket(s):return sum((i+1)*ord(c) for i,c in enumerate(s))%128
def dump(p,name,x):
 p.write_text('BGLOAD('+json.dumps(name)+','+json.dumps(x,ensure_ascii=False,separators=(',',':'))+');\n',encoding='utf-8')
def count_hash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
M=defaultdict(list);R=defaultdict(set); stats=Counter(); words=set(); U=defaultdict(list)
for s in (cfg.unimorph).read_text(encoding='utf-8').splitlines():
 if not s.strip():continue
 h,f,g=s.split('\t');U[h].append([f,g]); R[norm(f)].add(norm(h));stats['unimorph_rows']+=1
for h,rows in U.items():M[norm(h)].append({'source':'unimorph','headword':h,'forms':rows})
stats['unimorph_lemmas']=len(U)
for line in (cfg.kaikki).open(encoding='utf-8'):
 x=json.loads(line)
 if x['lang_code']!='bg':continue
 h=x['word']; words.add(h); key=norm(h);stats['wiktionary_records']+=1;senses=[]; forms=[];ipa=[]; canonical=[]
 for s in x.get('senses',[]):
  z={k:s[k] for k in ('id','glosses','tags','topics') if s.get(k)}
  if s.get('form_of'):z['form_of']=[a['word'] for a in s['form_of'] if 'word' in a]
  if s.get('alt_of'):z['alt_of']=[a['word'] for a in s['alt_of'] if 'word' in a]
  senses.append(z);stats['wiktionary_senses']+=1
 for a in x.get('sounds',[]):
  if a.get('ipa'):ipa.append({'ipa':a['ipa'],**({'tags':a['tags']} if a.get('tags') else {})})
 table=None;seen=set()
 for y in x.get('forms',[]):
  tags=y.get('tags',[]);f=y.get('form','')
  if 'inflection-template' in tags:table=f;continue
  if 'table-tags' in tags:table=None;continue
  if 'canonical' in tags:canonical.append([f,tags])
  if y.get('source') not in ('conjugation','declension') or not re.search('[А-Яа-яЍѝѢѣ]',f) or 'error-unrecognized-form' in tags:continue
  sig=(f,tuple(tags),table)
  if sig in seen:continue
  seen.add(sig); forms.append([f,tags,table]);R[norm(f)].add(key);stats['wiktionary_form_rows']+=1
 rec={'source':'wiktionary','headword':h,'pos':x['pos'],'senses':senses,'forms':forms}
 if canonical:rec['canonical']=canonical
 if ipa:rec['ipa']=ipa;stats['wiktionary_ipa_records']+=1
 if x.get('etymology_number'):rec['etymology_number']=x['etymology_number']
 M[key].append(rec)
stats['wiktionary_headword_strings']=len(words);stats['reverse_surface_keys']=len(R)
(A/'shards').mkdir(exist_ok=True)
for T,src in [('e',M),('r',R)]:
 bins=[{} for _ in range(128)]
 for k,v in sorted(src.items()):bins[bucket(k)][k]=sorted(v) if T=='r' else v
 for n,y in enumerate(bins):
  ident=T+str(n);dump(A/'shards'/(ident+'.js'),ident,y)
cards=json.loads((P/'references/editorial-cards.json').read_text());stats['original_cards']=len(cards)
dump(A/'cards.js','cards',cards)
dump(A/'topics.js','topics',json.loads((P/'references/TOPICS.json').read_text(encoding='utf-8')))
dump(A/'private.js','private',[])

sha_snapshot=count_hash(cfg.kaikki)
# Preserve independently maintained scope, supplement and release metadata on lexical-only rebuilds.
manifest=json.loads((A/'manifest.json').read_text(encoding='utf-8')) if (A/'manifest.json').is_file() else {}
manifest.update(edition='2026-12-26',official_beron_full_pages_offline=0,kaikki_raw_sha256=sha_snapshot,unimorph_raw_sha256=count_hash(cfg.unimorph),unimorph_commit='b60b78dbf1d65867419a260e91ca213dc355c2f3',authority='Open third-party lexical evidence + original usage notes. Not an official БЕРОН mirror.')
manifest.setdefault('stats',{}).update(stats)
(A/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n');dump(A/'stats.js','stats',manifest)
print(manifest)
