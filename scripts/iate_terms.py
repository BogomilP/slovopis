"""Offline Bulgarian-centred historical IATE terminology, separate from EuroVoc."""
import collections,gzip,json,re,unicodedata
from functools import lru_cache
from pathlib import Path

DATA=Path(__file__).resolve().parents[1]/'data'/'supplements'/'iate'/'literal-terms-bg-en.jsonl.gz'
PROVENANCE={
 'source':'IATE (InterActive Terminology for Europe), historical 26 February 2019 full TBX export, BG-centred literal terms',
 'publisher':'European Union institutions and bodies; IATE',
 'url':'https://data.europa.eu/api/hub/search/datasets/iate',
 'source_url':'https://iate.europa.eu/em-api/artifacts/full-tbx',
 'license':'European Commission reuse notice (COM_REUSE), Decision 2011/833/EU',
 'license_url':'https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng',
 'edition':'2019-02-26',
 'official_beron':False
}
CAUTION=('Historical specialist terminology from 2019, not a current legal, translation or normative language reference. '
         'Terms sharing a source concept are bilingual terminology candidates, not general synonyms or machine translations. '
         'Domain, reliability and status fields are raw source codes; omission means absent or filtered, not validated. '
         'Preserve deprecated/admitted/preferred distinctions and check current IATE or applicable official law before relying on them.')

def norm(s):
    return ' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFD',s).replace('\u0301','')).casefold().split())
def tokens(s):
    return re.findall(r'[^\W_]+',s,re.UNICODE)
@lru_cache(maxsize=1)
def _load():
    rows=[];exact=collections.defaultdict(list);word_index=collections.defaultdict(set);ids={}
    with gzip.open(DATA,'rt',encoding='utf-8') as f:
        for line in f:
            r=json.loads(line);i=len(rows);rows.append(r);ids[r['id'].lower()]=i
            for lang in ('bg','en'):
                for term in r['terms'][lang]:
                    key=norm(term['label'])
                    exact[key].append((i,lang,term))
                    for word in set(tokens(key)):word_index[word].add(i)
    return rows,exact,word_index,ids

def iate_terms(query):
    q=norm(query)
    if not q:return dict(query=query,results=[],caution=CAUTION)
    rows,exact,word_index,ids=_load()
    matches=collections.defaultdict(list);classification='exact label'
    if q in ids:
        matches[ids[q]]=[];classification='concept ID'
    else:
        for i,lang,term in exact.get(q,()):
            matches[i].append({'language':lang,**term})
        if not matches and not any(x in q for x in ('/', '\\', '..')):
            # Fallback only if every query token is a complete token in the SAME
            # literal. Avoid inferring related words or translating the query.
            qt=tokens(q)
            if qt and (len(qt)>1 or len(qt[0])>=4):
                candidates=set.intersection(*(word_index.get(t,set()) for t in set(qt)))
                for i in candidates:
                    for lang in ('bg','en'):
                        for term in rows[i]['terms'][lang]:
                            words=tokens(norm(term['label']))
                            if any(words[j:j+len(qt)]==qt for j in range(len(words)-len(qt)+1)):
                                matches[i].append({'language':lang,**term})
                classification='literal token sequence'
    out=[]
    for i,terms in matches.items():
        row=rows[i]
        out.append({**row,'kind':'iate_concept','match':classification,'matched_terms':terms,'provenance':PROVENANCE})
    out.sort(key=lambda r:(min((len(t['label']) for t in r['matched_terms']),default=0),int(r['id'].split('-')[-1])))
    return dict(query=query,results=out,caution=CAUTION)
