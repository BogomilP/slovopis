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
def assess_query(q,results):
 """Explain retrieval evidence, not the correctness or intended edit of the input.

 This conservative, additive policy never filters or reranks the candidates.
 Exact locators certify only that a reference was selected; every inferred
 match (including strong lexical or E5 matches) still needs context.
 """
 query=normal(q).rstrip('/')
 evidence=[]
 exact=False
 for x in results[:3]:
  refs=[x.get('url',''),*x.get('supporting_urls',[])]
  if query==x.get('id'):
   basis='exact_card_id';exact=True
  elif any(query and (query==u.rstrip('/').lower() or (q.strip().isdigit() and u.rstrip('/')=='https://beron.mon.bg/rechnik/'+q.strip())) for u in refs):
   basis='exact_section_or_url';exact=True
  elif 'lexical_rank' in x:
   basis='lexical_and_model' if x.get('lexical_rank') is not None else 'semantic_only'
  else:basis='lexical_cues'
  url=x.get('url','')
  if url.startswith('https://beron.mon.bg/'):source='official_beron_pointer'
  elif url.startswith(('https://ibl.bas.bg/pishi_pravilno/','https://ibl.bas.bg/ezikovispravki/')):source='ibe_language_pointer'
  else:source='other_source_pointer'
  evidence.append({'id':x['id'],'match_basis':basis,'source_kind':source,'source_url':url,
   'independent_note':x.get('kind')=='card','online_pointer_only':x.get('kind')=='topic',
   'official_text_bundled':False,'descriptive_scope':'descriptive' in x.get('authority','').lower()})
 if not results:selection='no_candidates';action='abstain_request_context'
 elif exact:selection='exact_reference';action='inspect_exact_reference'
 else:
  selection='inferred_candidates'
  weak=results[0].get('confidence') not in ('strong match','strong lexical match') or evidence[0]['match_basis']=='semantic_only' or evidence[0]['online_pointer_only']
  action='clarify_or_verify' if weak else 'inspect_candidates_confirm_context'
 return {'schema_version':1,'selection':selection,'recommended_action':action,
         'requires_context_verification':True,'normative_correctness_assessed':False,
         'automatic_edit_authorized':False,'evidence':evidence,
         'note':'A reference match cannot determine which rule applies to your sentence. Confirm intended meaning, grammatical function, register and source scope; if those are unclear, request a concrete example. Scores are not probabilities.'}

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
 return {'query':q,'status':'candidates' if out else 'no_supported_match','method':'Offline bilingual concept cues + fuzzy token search + 24-dimensional latent semantic ranking + explicit domain context cues. Scores are relevance, not probabilities.','results':out[:limit],'assessment':assess_query(q,out[:limit])}
