"""Verified local fielded lexical ranking. Derived only from bundled original notes.

This is the selected field candidate from frozen retrieval research. No phrase,
structural, semantic-rerank, source fetch, or automatic grammar verdict.
"""
import json,re,hashlib,math
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import intent
ROOT=Path(__file__).resolve().parents[1]
FIELDS=(('title',2.4),('en',2.1),('cue',1.45),('body',1.0),('example',1.1))
NAMES={f for f,_ in FIELDS}
INPUTS={'references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','data/intent.js'}
K=1.2
B=.60
QUOTE_WEIGHT=1.35
MAX_QUERY_TOKENS=120
MAX_QUERY_CHARS=512
_QUOTE=re.compile(r'„([^“”]{1,160})[“”]|“([^”]{1,160})”|"([^"]{1,160})"|«([^»]{1,160})»|`([^`]{1,160})`')

def spans(q):
 out=[]
 for m in _QUOTE.finditer(q):out.extend(intent.words(next(x for x in m.groups() if x is not None)))
 return frozenset(out)

@lru_cache(maxsize=1)
def load_index():
 p=ROOT/'data/field-intent.js'
 prefix='BGLOAD("field-intent",'
 s=p.read_text(encoding='utf-8').strip()
 if not s.startswith(prefix) or not s.endswith(');'):raise ValueError('Malformed fielded search index')
 d=json.loads(s[len(prefix):-2])
 if d.get('schema_version')!=1 or set(d['input_sha256'])!=INPUTS:raise ValueError('Unknown fielded index schema')
 for f,expected in d['input_sha256'].items():
  if not re.fullmatch('[a-f0-9]{64}',expected) or hashlib.sha256((ROOT/f).read_bytes()).hexdigest()!=expected:
   raise ValueError('Fielded index source mismatch')
 vocab=d['vocabulary'];means=d['means'];docs=d['documents']
 if not isinstance(vocab,dict) or not vocab or any(not isinstance(k,str) or not k or type(v) not in (int,float) or not math.isfinite(v) or v<=0 for k,v in vocab.items()):
  raise ValueError('Malformed field vocabulary')
 if set(means)!=NAMES or any(type(v) not in (int,float) or not math.isfinite(v) or v<=0 for v in means.values()):
  raise ValueError('Malformed field means')
 base=intent._load()['documents']
 if not isinstance(docs,list) or [(x['id'],x['kind']) for x in docs]!=[(x['id'],x['kind']) for x in base]:
  raise ValueError('Fielded document registry mismatch')
 totals=Counter();seen=set()
 for x in docs:
  fs,ls=x['fields'],x['lengths']
  if set(fs)!=NAMES or set(ls)!=NAMES:raise ValueError('Malformed field schema')
  for f,_ in FIELDS:
   bag=fs[f];n=ls[f]
   if type(n) is not int or n<0 or not isinstance(bag,dict) or any(t not in vocab or type(v) is not int or v<=0 for t,v in bag.items()) or sum(bag.values())!=n:
    raise ValueError('Malformed field term counts')
   totals[f]+=n;seen.update(bag)
 if seen!=set(vocab) or any((totals[f]/len(docs) or 1.)!=means[f] for f,_ in FIELDS):raise ValueError('Malformed field vocabulary or means')
 return d

@lru_cache(maxsize=1)
def _first_terms():
 first=defaultdict(list)
 for t in sorted(load_index()['vocabulary']):first[t[0]].append(t)
 return first

@lru_cache(maxsize=2048)
def expansions(term):
 terms=load_index()['vocabulary'];matches=[]
 if term in terms:matches.append((term,1.))
 if len(term)>=4:
  rel=[]
  for t in _first_terms().get(term[0],[]):
   if t==term:continue
   val=intent.similarity(term,t)
   if val>0:rel.append((t,val))
  matches.extend(sorted(rel,key=lambda x:(-x[1],x[0]))[:5])
 return tuple(matches)

def rank(q,scope=None):
 """Raw scores ranked before presentation rounding; exactly the frozen field formula."""
 d=load_index();old=intent._load();stop=set(old['stop']);vocab=d['vocabulary'];means=d['means']
 eligible,_=intent.resolve_scope(q,scope,old['documents'])
 raw=intent.words(q)[:MAX_QUERY_TOKENS];qs=list(dict.fromkeys(t for t in raw if t not in stop))
 if not qs:return None # caller retains existing ordering
 quotes=spans(q);exp={t:expansions(t) for t in qs};out=[]
 for doc in d['documents']:
  lid=doc['id']
  if eligible is not None and lid not in eligible:continue
  fields=doc['fields'];lengths=doc['lengths'];matches={}
  for term in qs:
   vals=[]
   for tok,sim in exp[term]:
    tf=0.
    for field,w in FIELDS:
     bag=fields[field]
     if tok in bag:
      norm=(1-B)+B*lengths[field]/means[field]
      tf+=w*bag[tok]/norm
    if tf>0:
     val=vocab[tok]*(sim**2)*tf*(K+1)/(tf+K)
     if term in quotes:val*=QUOTE_WEIGHT
     vals.append((val,sim))
   if vals:matches[term]=max(vals)
  if not matches:continue
  score=sum(v[0] for v in matches.values())*(.55+.45*len(matches)/len(qs))
  if doc['kind']=='topic' and lid not in old['target_topics']:score*=.63
  if score>0:out.append((lid,score,list(matches)))
 return sorted(out,key=lambda r:(-r[1],r[0]))[:25]
