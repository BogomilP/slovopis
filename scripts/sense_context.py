"""Read-only exact local BulSemCor lexical and annotated-MWE attestations."""
import collections
from functools import lru_cache
import gzip
from pathlib import Path
import re, unicodedata

DATA=Path(__file__).resolve().parents[1]/'data'/'supplements'/'bulsemcor'/'sense-attestations.tsv.gz'
PROVENANCE={
 'source':'Bulgarian Sense-Annotated Corpus (BulSemCor), 2023-01-03 distribution; aggregate-only derivative',
 'publisher':'Institute for Bulgarian Language, Bulgarian Academy of Sciences, Department of Computational Linguistics',
 'url':'https://dcl.bas.bg/en/resources_list/bulsemcor/',
 'source_url':'https://dcl.bas.bg/resources/BulSemCor-20230103.zip',
 'license':'CC BY-SA 4.0','license_url':'https://creativecommons.org/licenses/by-sa/4.0/',
 'official_beron':False
}
CAUTION=('Counts describe a filtered historical annotated sample, not the general language, normative spelling, or exhaustive sense inventory. '
         'Sense and WordNet identifiers are source labels, not definitions; no cross-dictionary identity is inferred. '
         'MWE rows represent only contiguous, source-marked lexical units; lemma fields are component sequences, not authoritative dictionary headwords. '
         'MWE component matches are contextual leads only. No corpus passages, author/document metadata, or annotation system identifiers other than lexical sense labels are returned.')

def clean(q):
    return ' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFD',q).replace('\u0301','')).lower().split())

@lru_cache(maxsize=1)
def _load():
    records=[];exact=collections.defaultdict(list);components=collections.defaultdict(list)
    with gzip.open(DATA,'rt',encoding='utf-8') as f:
        if f.readline().rstrip('\n')!='kind\tlemma\tsurface\tsense_id\twordnet_id\tcount':
            raise ValueError('Invalid BulSemCor aggregate header')
        for line in f:
            kind,lemma,surface,sense,wn,count=line.rstrip('\n').split('\t');i=len(records)
            records.append((kind,lemma,surface,sense,wn,int(count)))
            for key in {clean(x) for x in (lemma,surface,sense,wn)}:exact[key].append(i)
            if kind=='mwe':
                for key in set(clean(lemma).split()+clean(surface).split()):components[key].append(i)
    return records,exact,components

def sense_context(query):
    """Exact lemma/surface, raw sense label, WordNet label, or MWE component lookup."""
    q=clean(query);out=[]
    if not q:return dict(query=query,results=[],caution=CAUTION)
    rows,exact,components=_load()
    for i in set(exact.get(q,()))|set(components.get(q,())):
        kind,lemma,surface,sense,wn,count=rows[i]
        matches=[name for name,value in [('lemma',lemma),('surface',surface),('sense_id',sense),('wordnet_id',wn)] if clean(value)==q]
        if kind=='mwe':
            if q in clean(lemma).split() and q!=clean(lemma):matches.append('mwe lemma component')
            if q in clean(surface).split() and q!=clean(surface):matches.append('mwe surface component')
        out.append(dict(kind=kind,lemma=lemma,surface=surface,sense_id=sense,wordnet_id=wn,count=count,matches=matches,provenance=PROVENANCE))
    out.sort(key=lambda r:(all(m.startswith('mwe ') for m in r['matches']),-r['count'],r['kind'],r['lemma'],r['surface'],r['sense_id'],r['wordnet_id']))
    return dict(query=query,results=out,caution=CAUTION)
