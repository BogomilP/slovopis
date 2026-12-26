"""Exact local morphological lookups in two independently licensed sources.

MULTEXT-East CC BY-SA 4.0; Apertium Bulgarian finite expansion GPL-3.0.
They are read separately and returned with individual provenance, never merged into
one relicensed dataset. No inference, no claim of official Bulgarian norm.
"""
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
import gzip, unicodedata
ROOT=Path(__file__).resolve().parents[1]/'data'/'supplements'
MUL={'source':'MULTEXT-East Bulgarian lexicon v4 (Dimitrova, Sinapova, Simov, Popov, Manova-Vidinska; CLARIN.SI)','license':'CC BY-SA 4.0','url':'https://hdl.handle.net/11356/1041','schema_url':'https://nl.ijs.si/ME/Vault/V4/msd/html/msd-bg.html','official_beron':False}
APE={'source':'Apertium Bulgarian (Rangelov, Tyers and contributors); finite main-section forms','license':'GPL-3.0','url':'https://github.com/apertium/apertium-bul/tree/eb63c022e6f86134ee9b41ed5e16f49dc954fd65','official_beron':False}

def clean(s):return unicodedata.normalize('NFC',unicodedata.normalize('NFD',s.strip().replace('_',' ')).replace('\u0301','')).lower()

# Selected factual codes from the language-specific MULTEXT-East v4 specifications,
# not the common-table positions. Raw tags remain available for all categories.
POS={'N':'noun','V':'verb','A':'adjective','P':'pronoun','R':'adverb','S':'adposition','C':'conjunction','M':'numeral','Q':'particle','I':'interjection','Y':'abbreviation','X':'residual','Z':'punctuation'}
G={'m':'masculine','f':'feminine','n':'neuter'};NUM={'s':'singular','p':'plural','t':'count'};DEF={'n':'indefinite','y':'definite','s':'short article','f':'full article'}
FIELDS={
 'N':[(1,'type',{'c':'common','p':'proper'}),(2,'gender',G),(3,'number',NUM),(4,'case',{'n':'nominative','v':'vocative'}),(5,'definiteness',DEF)],
 'A':[(3,'gender',G),(4,'number',NUM),(6,'definiteness',DEF)],
 'V':[(1,'type',{'m':'main','a':'auxiliary'}),(2,'verb_form',{'i':'indicative','m':'imperative','p':'participle','g':'gerund'}),(3,'tense',{'p':'present','i':'imperfect','s':'past','a':'aorist'}),(4,'person',{'1':'first','2':'second','3':'third'}),(5,'number',NUM),(6,'gender',G),(7,'voice',{'a':'active','p':'passive'}),(9,'definiteness',DEF)],
 'S':[(1,'type',{'p':'preposition'})],
 'C':[(1,'type',{'c':'coordinating','s':'subordinating'}),(2,'formation',{'s':'simple','c':'compound'})],
 'M':[(1,'type',{'c':'cardinal','o':'ordinal'}),(2,'gender',G),(3,'number',NUM),(5,'form',{'d':'digit','l':'letter'}),(6,'definiteness',DEF)],
 'P':[(1,'type',{'p':'personal','d':'demonstrative','i':'indefinite','s':'possessive','x':'reflexive','r':'relative','q':'interrogative'}),(2,'person',{'1':'first','2':'second','3':'third'}),(3,'gender',G),(4,'number',NUM),(5,'case',{'n':'nominative','a':'accusative','d':'dative'}),(8,'clitic',{'n':'no','y':'yes'}),(11,'definiteness',DEF)]
}
def msd_features(code):
 if not code:return {}
 f={'part_of_speech':POS.get(code[0],code[0])}
 for i,k,m in FIELDS.get(code[0],[]):
  if len(code)>i and code[i] in m:f[k]=m[code[i]]
 return f
# Source-specific, common Apertium tags (the untouched dictionary also includes its
# own sdefs). Others are deliberately retained raw rather than guessed.
APE_TAGS={'n':'noun','np':'proper noun','vblex':'lexical verb','adj':'adjective','adv':'adverb','prn':'pronoun','num':'numeral','pr':'preposition','part':'particle','det':'determiner','cnjcoo':'coordinating conjunction','cnjsub':'subordinating conjunction','vbser':'be verb','vbhaver':'have verb','vaux':'auxiliary verb','vbmod':'modal verb','m':'masculine','ma':'masculine animate','f':'feminine','nt':'neuter','sg':'singular','pl':'plural','ind':'indefinite','def':'definite','subj':'subject article form','obj':'object article form','p1':'first person','p2':'second person','p3':'third person','pres':'present','imp':'imperative','aor':'aorist','past':'past'}

@lru_cache(maxsize=1)
def mult_data():
 data=[];idx=defaultdict(list)
 with gzip.open(ROOT/'multext-bg'/'wfl-bg.txt.gz','rt',encoding='utf-8') as f:
  for line in f:
   s,l,t=line.rstrip('\n\r').split('\t');n=len(data);data.append((s,l,t));idx[clean(s)].append(n)
   if clean(l)!=clean(s):idx[clean(l)].append(n)
 return data,idx

@lru_cache(maxsize=1)
def aper_data():
 data=[];idx=defaultdict(list)
 with gzip.open(ROOT/'apertium-bg'/'finite-forms.tsv.gz','rt',encoding='utf-8') as f:
  for line in f:
   s,l,t,d,decl=line.rstrip('\n\r').split('\t');n=len(data);data.append((s,l,t,d,decl));keys=set()
   if 'analysis' in d:keys.add(clean(s))
   if 'generation' in d:keys.update((clean(l),clean(decl)))
   for k in keys:
    if k:idx[k].append(n)
 return data,idx

def morphology(query):
 q=clean(query);out=[]
 a,ix=mult_data()
 for n in ix.get(q,[]):
  s,l,t=a[n];matches=[kind for kind,val in [('surface',s),('lemma',l)] if clean(val)==q];out.append(dict(surface=s,lemma=l,raw_msd=t,decoded_features=msd_features(t),matches=matches,provenance=MUL))
 b,ix=aper_data()
 for n in ix.get(q,[]):
  s,l,t,d,decl=b[n];matches=[]
  if 'analysis' in d and clean(s)==q:matches.append('surface analysis')
  if 'generation' in d and q in (clean(l),clean(decl)):matches.append('lemma generation')
  tags=t.split('+');out.append(dict(surface=s,lemma=l,declared_lemma=decl,raw_tags=tags,selected_tag_glosses=[APE_TAGS[v] for v in tags if v in APE_TAGS],directions=d.split(','),matches=matches,provenance=APE))
 # Exact surface first; then forms, preserving individual source labels.
 out.sort(key=lambda r:(not any('surface' in m for m in r['matches']),r['provenance']['source'],r['surface'],r['lemma'],str(r.get('raw_msd',r.get('raw_tags')))))
 return dict(query=query,results=out,caution='Independent descriptive datasets: raw tags are source-specific and selected decoding is not exhaustive. Apertium finite entries only; analysis/generation restrictions honored. Corpus-derived variants are not automatically standard. No result or conflicting sources do not settle an official spelling or grammar question.')
