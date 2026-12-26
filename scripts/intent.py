"""Small offline concept retrieval: weighted bilingual cues, fuzzy tokens + folded LSA. No dependencies."""
import json,re,math,unicodedata
from pathlib import Path
from functools import lru_cache
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def normal(s):return unicodedata.normalize('NFC',str(s).lower().replace('’',"'").strip())
def words(s):return re.findall(r'[^\W_]+',normal(s),re.UNICODE)
def gram(t):return {('$'+t+'$')[i:i+3] for i in range(len(t))}
def similarity(a,b):
 if a==b:return 1.
 if min(len(a),len(b))<4 or a[:1]!=b[:1] or abs(len(a)-len(b))>5:return 0.
 x,y=gram(a),gram(b);v=2*len(x&y)/(len(x)+len(y) or 1)
 # Productive Bulgarian/English endings; keep a reasonably long shared base.
 p=0
 for i,j in zip(a,b):
  if i!=j:break
  p+=1
 if p>=4 and p==min(len(a),len(b)):v=max(v,.77)
 return v if v>=.56 else 0.
@lru_cache(maxsize=1)
def _load():
 s=(ROOT/'data/intent.js').read_text(encoding='utf-8').strip()
 return json.loads(s[len('BGLOAD("intent",'):-2])
def ask(q,limit=5):
 d=_load(); raw=words(q);stop=set(d['stop']);qs=list(dict.fromkeys(t for t in words(q) if t not in stop));features=d['vocab'];vectors=d['latent'];D=d['documents'];iq=Counter();why={}
 for t in qs:
  if t in features:cs=[(1.,t)]
  else:cs=sorted(((similarity(t,x),x) for x in features if len(t)>=4 and x[:1]==t[:1]),key=lambda v:(-v[0],v[1]))[:2]
  for v,k in cs:
   if v>0:iq[k]+=v**2;why[k]=t
 qv=[0.]*d['dimensions']
 for t,w in iq.items():
  for j,v in enumerate(vectors[t]):qv[j]+=v*w*features[t]
 mag=math.sqrt(sum(v*v for v in qv)) or 1; qv=[v/mag for v in qv]
 out=[]
 for x in D:
  refs=[x['url'],*x.get('supporting_urls',[])]
  exact=normal(q)==x['id'] or any(normal(q).rstrip('/')==u.rstrip('/').lower() or (q.strip().isdigit() and u.rstrip('/')=='https://beron.mon.bg/rechnik/'+q.strip()) for u in refs)
  hits=[t for t in iq if t in x['weights']]; terms=list(dict.fromkeys(why[t] for t in hits));lex=sum(iq[t]*x['weights'][t]*features[t] for t in hits)
  cos=max(0.,sum(a*b for a,b in zip(qv,x['vector']))/100.)
  routed=[]
  for route in d.get('routes',[]):
   if x['id'] not in route['targets']:continue
   if all(any((t.startswith(c[:-1]) if c.endswith('*') else t==c) for t in raw for c in group) for group in route['groups']):routed.append(route['boost'])
  if not hits and not routed and not exact:continue
  # Lexical anchors are essential. Latent matches alone are too prone to confident false positives here.
  base=lex*(.7+.3*len(terms)/(len(qs) or 1))+3.8*cos+max(routed,default=0)
  if exact:base+=200
  if x['kind']=='topic' and x['id'] not in d['target_topics']:base*=.63
  exact_count=sum(t in x['weights'] for t in qs if t in features)
  confidence='strong match' if exact or (exact_count>=2 and base>=10) or (routed and base>=16) else 'possible match'
  if base<2.8:continue
  o={k:v for k,v in x.items() if k not in ('weights','vector')};o.update(score=round(base,2),confidence=confidence,why=terms+(['domain context cues'] if routed else []),caveat=('Original descriptive linguistic guidance; not a normative rule or grammaticality verdict.' if 'descriptive' in x.get('authority','').lower() else 'Original guidance, not the complete official text.') if x['kind']=='card' else 'Coverage map only; check whether local notes exist.');o['_exact_count']=exact_count;o['_routed']=bool(routed) or exact;out.append(o)
 out.sort(key=lambda x:(-x['score'],x['id']))
 domain=any((t.startswith(c[:-1]) if c.endswith('*') else t==c) for t in raw for c in d.get('domain_anchors',[]))
 if len(raw)>=5 and not domain and out and not out[0]['_routed'] and out[0]['_exact_count']<2:out=[]
 for o in out:o.pop('_exact_count');o.pop('_routed')
 return {'query':q,'status':'candidates' if out else 'no_supported_match','method':'Offline bilingual concept cues + fuzzy token search + 24-dimensional latent semantic ranking + explicit domain context cues. Scores are relevance, not probabilities.','results':out[:limit]}
