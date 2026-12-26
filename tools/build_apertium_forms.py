"""Finite entry expansion of the pinned, GPL-3.0 Apertium Bulgarian dictionary.

This is not lttoolbox: regex sections, joining/postgeneration/group markers, and
non-main sections are excluded. Explicit direction restrictions are retained.
Generated TSV lives separately under the input dictionary's GPL-3.0 license.
"""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import gzip, hashlib, itertools, json, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]/'data'/'supplements'/'apertium-bg'
SOURCE=ROOT/'apertium-bul.bul.dix';dest=ROOT/'finite-forms.tsv.gz'
root=ET.parse(SOURCE).getroot();pardefs={p.get('n'):p for p in root.findall('pardefs/pardef')}
counts=Counter();both=frozenset(('analysis','generation'))

def side(el,allow_tags):
 if el is None:raise ValueError('missing side')
 text=el.text or '';tags=[]
 for x in el:
  if x.tag=='b':text+=' '
  elif x.tag=='s' and allow_tags:tags.append(x.get('n'))
  else:raise ValueError('unsupported symbol '+x.tag)
  text+=x.tail or ''
 return text,tuple(tags)

def static_entry(entry,stack):
 restriction=entry.get('r','');directions=both if not restriction else frozenset(('analysis',)) if restriction=='LR' else frozenset(('generation',)) if restriction=='RL' else frozenset()
 states=[('','',(),directions)]
 for x in entry:
  if x.tag=='i':
   t,tags=side(x,False);alts=[(t,t,(),both)]
  elif x.tag=='p':
   l,_=side(x.find('l'),False);r,tags=side(x.find('r'),True);alts=[(l,r,tags,both)]
  elif x.tag=='par':
   n=x.get('n');alts=expand_par(n,stack)
  else:raise ValueError('unsupported entry '+x.tag)
  if len(states)*len(alts)>100000:raise ValueError('bounded expansion limit')
  states=[(a+c,b+d,t+u,m&n) for a,b,t,m in states for c,d,u,n in alts if m&n]
 return states

@lru_cache(maxsize=None)
def expand_cached(name):
 return expand_uncached(name,(name,))

def expand_par(name,stack):
 if name in stack:raise ValueError('recursive paradigm')
 # The pinned dictionaries are acyclic: the stack is still used by nested calls.
 return expand_uncached(name,stack+(name,)) if stack else expand_cached(name)

def expand_uncached(name,stack):
 if name not in pardefs:raise ValueError('unresolved paradigm')
 results=[]
 for e in pardefs[name].findall('e'):
  try:results.extend(static_entry(e,stack))
  except ValueError as ex:counts['excluded_paradigm_variants:'+str(ex)]+=1
 return results

main=root.find("section[@id='main']");rows=set();total=0
for e in main.findall('e'):
 declared=e.get('lm','')
 try:expanded=static_entry(e,())
 except ValueError as ex:counts['excluded_main_entries:'+str(ex)]+=1;continue
 if not expanded:counts['empty_main_entries']+=1
 for surface,lemma,tags,directions in expanded:
  if not surface or not lemma or not tags or any('\t' in f or '\n' in f or '\r' in f for f in (surface,lemma,declared,*tags)):
   counts['excluded_empty_or_unsafe_rows']+=1;continue
  rows.add((surface,lemma,'+'.join(tags),','.join(sorted(directions)),declared));total+=1
blob=('\n'.join('\t'.join(x) for x in sorted(rows))+'\n').encode('utf-8')
with dest.open('wb') as out:
 with gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0,compresslevel=9) as f:f.write(blob)
summary={'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'form_file_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'main_entries':len(main.findall('e')),'paradigms':len(pardefs),'other_sections_entries_excluded':sum(len(s.findall('e')) for s in root.findall('section') if s.get('id')!='main'),'expanded_rows_before_deduplication':total,'unique_rows':len(rows),'unique_surface_strings':len({r[0] for r in rows}),'unique_analysis_lemmas':len({r[1] for r in rows}),'direction_counts':dict(Counter(r[3] for r in rows)),'exclusions':dict(counts),'scope':'Finite main-section lexical expansions only. Boundaries, joins, group markers, regex entries, prefix/final sections and unsupported variants omitted. No full finite-state transducer or grammar checker; raw source retained separately under GPL-3.0.'}
(ROOT/'build-report.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False,indent=2))
