"""Independent supplemental lexicon readers: standard library only, pinned local data.

GPL-2.0-only LibreOffice data, CC BY 3.0 BTB-WN data, and CC BY-SA 3.0
FrequencyWords snapshot remain separate aggregates. No normative decision, remote calls,
executable source content, private-document access, or full Hunspell-engine claim.
"""
from collections import defaultdict, Counter
from functools import lru_cache
from pathlib import Path
import math, re, unicodedata
from intent import words, similarity

ROOT=Path(__file__).resolve().parents[1]/'data'/'supplements'
LO=ROOT/'libreoffice-bg'; WN=ROOT/'omw-bg'; FREQ=ROOT/'frequency-bg'
LO_URL='https://github.com/LibreOffice/dictionaries/tree/612bdcc5364508e3fb7795c9b95559ca6e328570/bg_BG'
WN_URL='https://github.com/omwn/omw-data/tree/406bf83b3c507a3d1f26e88252d5d66893fd36bf/wns/bul'
FREQ_URL='https://github.com/hermitdave/FrequencyWords/blob/cdd980291e6cd9ab0e5b3b78b0fe1d1f64385c23/content/2018/bg/bg_50k.txt'

def provenance(source,kind):
 return dict(source=source, license=kind[0],url=kind[1],official_beron=False)
SPELL=provenance('Radostin Radnev / Bulgarian spellchecking contributors via LibreOffice',('GPL-2.0-only',LO_URL))
HYPH=provenance('Anton Zinoviev, Borislav Mitev; maintained by Radostin Radnev (LibreOffice)',('GPL-2.0-only',LO_URL))
THES=provenance('Radostin Radnev, OOo-thes-bg via LibreOffice',('GPL-2.0-only',LO_URL))
WORDNET=provenance('BulTreeBank Group / BTB-WN via Open Multilingual WordNet',('CC BY 3.0',WN_URL))
FREQUENCY=provenance('Hermit Dave / FrequencyWords; 2018 Bulgarian subtitle token counts',('CC BY-SA 3.0',FREQ_URL))


def clean(s):
 return unicodedata.normalize('NFC', unicodedata.normalize('NFD',s.strip()).replace('\u0301',''))
def norm(s):return clean(s).lower()

@lru_cache(maxsize=1)
def spell_data():
 lines=(LO/'bg_BG.dic').read_text(encoding='utf-8').splitlines()
 if int(lines[0])!=len(lines)-1:raise ValueError('Dictionary count mismatch')
 roots={}
 for row in lines[1:]:
  root,_,flags=row.partition('/')
  if root in roots: roots[root]+=flags
  else: roots[root]=flags
 rules=defaultdict(list); totals={}
 for line in (LO/'bg_BG.aff').read_text(encoding='utf-8').splitlines():
  parts=line.split()
  if not parts or parts[0] in ('SET','TRY','MAP'):continue
  if parts[0]!='SFX':raise ValueError('Unsupported affix directive in pinned data')
  if len(parts)==4:
   flag=parts[1];totals[flag]=int(parts[3]);continue
  _,flag,strip,add,end=parts
  strip='' if strip=='0' else strip;add='' if add=='0' else add
  if not (end=='.' or end.isalpha()):raise ValueError('Unsupported affix condition in pinned data')
  rules[flag].append((strip,add,end))
 if any(len(rules[f])!=n for f,n in totals.items()):raise ValueError('Affix group count mismatch')
 return roots,dict(rules)

def applies(root,strip,end):
 return bool(root) and root.endswith(strip) and (end=='.' or root.endswith(end))

def candidate_roots(q):
 roots,rules=spell_data();out={}
 if not q:return out
 # Exact case, sentence-initial lowercase, all-caps conventional forms. Capitalization
 # remains contextual and is never corrected by the dictionary.
 cases=list(dict.fromkeys([q, q.lower()])) if (q[:1].isupper() or q.isupper()) else [q]
 for case in cases:
  if case in roots:out[(case,'root')]=dict(root=case,kind='dictionary-root',matched_surface=case,case_exact=(q==case),flag=roots[case])
  for flag,rr in rules.items():
   for strip,add,end in rr:
    if add and not case.endswith(add):continue
    stem=(case[:-len(add)] if add else case)+strip
    if flag in roots.get(stem,'') and applies(stem,strip,end):
     out[(stem,flag)]=dict(root=stem,kind='suffix-generated',matched_surface=case,case_exact=(q==case),flag=flag)
 return out

def spelling(query):
 q=clean(query);out=list(candidate_roots(q).values()) if q.isalpha() else []
 out.sort(key=lambda x:(not x['case_exact'],x['kind']!='dictionary-root',x['root'],x['flag']))
 return dict(query=query,status='attested_or_generated' if out else 'no_supported_match',results=[dict(x,provenance=SPELL) for x in out],caution='Pinned spelling dictionary evidence. Case may depend on context. Not a complete Hunspell implementation, normative ruling, grammar checker, or proof of error on no match.')

def affixes(query):
 q=clean(query); roots,rules=spell_data();base=list(dict.fromkeys([q,q.lower()]));out=[]
 for w in base:
  if w not in roots:continue
  forms={w:set()}
  for f in roots[w]:
   for strip,add,end in rules.get(f,[]):
    if applies(w,strip,end):forms.setdefault((w[:-len(strip)] if strip else w)+add,set()).add(f)
  for form,flags in sorted(forms.items()):out.append(dict(root=w,surface=form,flags=sorted(flags),provenance=SPELL))
 return dict(query=query,results=out,caution='Generated from the exact pinned suffix directives. Multiple forms may be stylistic, obsolete or context-dependent. Flags are opaque spell-dictionary classes, not POS or official inflection labels.')

@lru_cache(maxsize=1)
def thesaurus_data():
 rows=(LO/'th_bg_BG_v2.dat').read_text(encoding='utf-8').splitlines();i=1;mapping={}
 if rows[0]!='UTF-8':raise ValueError('Unexpected thesaurus encoding')
 while i<len(rows):
  root,count=rows[i].rsplit('|',1);n=int(count);i+=1; groups=[]
  for row in rows[i:i+n]:
   label,*synonyms=row.split('|');groups.append((label,synonyms))
  if len(groups)!=n:raise ValueError('Truncated synonym groups')
  mapping[norm(root)]=(root,groups);i+=n
 return mapping

@lru_cache(maxsize=1)
def wordnet_data():
 groups=defaultdict(lambda:{'lemmas':[],'definitions':[]})
 for line in (WN/'lemmas-defs.tab').read_text(encoding='utf-8').splitlines():
  if not line or line.startswith('#'):continue
  s,k,*tail=line.split('\t');g=groups[s]
  if k=='bul:lemma':g['lemmas'].append(tail[0])
  elif k=='bul:def':g['definitions'].append(tail[-1])
  else:raise ValueError('Unexpected WordNet data relation')
 index=defaultdict(list)
 for key,g in groups.items():
  for lemma in g['lemmas']:index[norm(lemma)].append(key)
 return dict(groups),dict(index)

def synonyms(query):
 q=norm(query);table=thesaurus_data(); wn,ix=wordnet_data();out=[]
 candidates=[q]
 # Preserve source separation; use dictionary suffix analyses only as possible roots.
 if q not in table and q not in ix and q.isalpha():candidates.extend(dict.fromkeys(norm(x['root']) for x in candidate_roots(q).values()))
 for root in dict.fromkeys(candidates):
  if root in table:
   h,groups=table[root]
   for i,(category,syns) in enumerate(groups,1):out.append(dict(kind='thesaurus',headword=h,group=i,label=category,synonyms=syns,provenance=THES))
  for sid in ix.get(root,[]):
   g=wn[sid];out.append(dict(kind='synset',id=sid,headword=root,lemmas=g['lemmas'],definitions=g['definitions'],provenance=WORDNET))
 return dict(query=query,results=out,caution='Synonyms share specific senses and register, not necessarily every context. Dictionaries may contain obsolete and offensive terms. For inflections projected roots may be ambiguous.')

# Search native Bulgarian definitions, ranking exact lexical cues plus bounded fuzzy matching.
@lru_cache(maxsize=1)
def definition_index():
 groups,_=wordnet_data();docs=[];counts=Counter();stop=set('в от на по за със при се и или е а но като това който която което които към с да не през след по- как какво нещо вид често има имащ'.split())
 for sid,row in groups.items():
  terms=Counter(t for t in words(' '.join(row['definitions'])) if t not in stop and len(t)>1)
  if not terms:continue
  counts.update(terms.keys());docs.append((sid,terms))
 return docs,counts,stop

def define_bg(query):
 groups,index=wordnet_data();docs,df,stop=definition_index();qs=list(dict.fromkeys(t for t in words(query) if t not in stop and len(t)>1)); features={}
 for t in qs:
  if t in df:features[t]=(1.,t)
  else:
   for sim,k in sorted(((similarity(t,x),x) for x in df if t[:1]==x[:1]),key=lambda v:(-v[0],v[1]))[:2]:
    if sim>=.68:features[k]=(sim,t)
 hits=[];n=len(docs)
 for sid,tc in docs:
  anchors=[w for w in features if w in tc]
  if not anchors:continue
  score=sum(features[w][0]*math.log(1+(n-df[w]+.5)/(df[w]+.5))*min(2,tc[w]) for w in anchors)
  if norm(query) in [norm(x) for x in groups[sid]['lemmas']]:score+=30
  score*=.5+.5*len({features[w][1] for w in anchors})/max(1,len(qs))
  if score>=2.2:hits.append((score,sid,[features[w][1] for w in anchors]))
 # Exact word lookups with very frequent/short terms still need returnable results.
 already={sid for _,sid,_ in hits};hits.extend((100.,sid,[norm(query)]) for sid in index.get(norm(query),[]) if sid not in already)
 hits.sort(key=lambda x:(-x[0],x[1]));out=[]
 for score,sid,terms in hits[:25]:out.append(dict(id=sid,score=round(score,3),matched_terms=terms,**groups[sid],provenance=WORDNET))
 return dict(query=query,results=out,method='Offline Bulgarian WordNet exact and fuzzy definition retrieval.',caution='Scores are relevance, not confidence in normative usage. Compare full senses; no result proves nothing.')

@lru_cache(maxsize=1)
def hyphen_data():
 lines=(LO/'hyph_bg_BG.dic').read_text(encoding='utf-8').splitlines();trie={};left=2;right=2
 for row in lines[1:]:
  if row.startswith('LEFTHYPHENMIN '):left=int(row.split()[1]);continue
  if row.startswith('RIGHTHYPHENMIN '):right=int(row.split()[1]);continue
  if not row.strip():continue
  letters='';values=[0]
  for c in row:
   if '0'<=c<='9':values[-1]=int(c)
   elif c.isalpha() or c=='.':letters+=c;values.append(0)
   else:raise ValueError('Unsupported hyphen pattern')
  cur=trie
  for l in letters:cur=cur.setdefault(l,{})
  if '' in cur:cur['']=[max(a,b) for a,b in zip(cur[''],values)]
  else:cur['']=values
 return trie,left,right

def hyphenate(query):
 q=clean(query);word=q.lower();pos=[]
 if re.fullmatch('[а-яѝ]+',word):
  trie,left,right=hyphen_data();padded='.'+word+'.';weight=[0]*(len(padded)+1)
  for start in range(len(padded)):
   cur=trie
   for c in padded[start:]:
    cur=cur.get(c)
    if cur is None:break
    for j,w in enumerate(cur.get('',[])):weight[start+j]=max(weight[start+j],w)
  pos=[i for i in range(left,len(word)-right+1) if weight[i+1]%2]
 return dict(query=query,results=[dict(position=i,break_left=q[:i],break_right=q[i:],provenance=HYPH) for i in pos],all_breaks=''.join(c+('·' if j+1 in pos else '') for j,c in enumerate(q)),caution='Historical hyphenation patterns suggest line-break points, not phonetic syllabification or a guarantee of modern official spelling. Check the rules and typography.')

@lru_cache(maxsize=1)
def freq_data():
 out={}
 for rank,row in enumerate((FREQ/'bg_50k.txt').read_text(encoding='utf-8').splitlines(),1):
  w,count=row.rsplit(' ',1);out[w]=(rank,int(count))
 return out

def frequency(query):
 q=norm(query);r=freq_data().get(q);out=[]
 if r:out=[dict(word=q,rank=r[0],observed_tokens=r[1],provenance=FREQUENCY)]
 return dict(query=query,results=out,caution='Counts/rank from the historical top-50,000 subtitle tokens, not balanced literary frequency, normative spelling or correctness. Missing means outside this list or unseen.')

from advanced_morphology import morphology
from transliteration import transliterate
from sense_context import sense_context
from terminology import terminology
from iate_terms import iate_terms
OPERATIONS={'iate-terms':iate_terms,'sense-context':sense_context,'terminology':terminology,'morphology':morphology,'transliterate':transliterate,'spelling':spelling,'affix-forms':affixes,'synonyms':synonyms,'define-bg':define_bg,'hyphenate':hyphenate,'frequency':frequency}
