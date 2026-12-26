"""Offline EuroVoc BG/EN controlled-term lookup; no network or normative assertion."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import gzip,json,re,unicodedata
ROOT=Path(__file__).resolve().parents[1]/'data'/'supplements'/'eurovoc'
PROVENANCE={'source':'Publications Office of the European Union — EuroVoc 4.24, SKOS_CORE BG/EN labels','version':'4.24','url':'https://data.europa.eu/data/datasets/eurovoc','license':'European Commission reuse notice (COM_REUSE; Decision 2011/833/EU)','license_url':'https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng','official_beron':False,'evidence_type':'controlled vocabulary labels, not dictionary definitions or legal translations'}
STOP=frozenset('на и в за по от до към с със или без при чрез върху под the and of for in to by or with from a an'.split())
CAUTION='EuroVoc controlled vocabulary, not a normative spelling, legal translation or general synonym dictionary. Preferred and alternative labels are identified by their source; shared concept labels may have different register or specificity. Broader and scheme links are literal RDF identifiers, not inferred equivalences. Missing Bulgarian labels are not machine-translated.'

def norm(s):
    return ' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',s).casefold(),flags=re.UNICODE))

@lru_cache(maxsize=1)
def data():
    with gzip.open(ROOT/'concepts-bg-en.jsonl.gz','rt',encoding='utf-8') as f: records=[json.loads(line) for line in f]
    entries=[]; ix=defaultdict(set); exact=defaultdict(set)
    for i,c in enumerate(records):
        for lang in ('bg','en'):
            for kind in ('preferred','alternative'):
                for label in c['labels'][lang][kind]:
                    n=norm(label)
                    if not n:continue
                    tokens=frozenset(n.split());j=len(entries);entries.append((i,lang,kind,label,n,tokens)); exact[n].add(j)
                    for tok in tokens:ix[tok].add(j)
    return records,entries,ix,exact

def terminology(query,limit=20):
    if not isinstance(query,str) or len(query)>300:raise ValueError('Query must be a string of at most 300 characters')
    if not isinstance(limit,int) or isinstance(limit,bool) or not 1<=limit<=100:raise ValueError('Limit must be an integer from 1 to 100')
    q=norm(query); records,entries,ix,exact=data();best={};query_tokens=set(q.split())
    meaningful=query_tokens-STOP
    uri=query.strip()
    for i,c in enumerate(records):
        if uri==c['uri']:
            best[i]=(110,'concept URI',[])
            break
    if q:
        candidates=set(exact.get(q,()))
        for token in query_tokens:candidates.update(ix.get(token,()))
        for j in candidates:
            i,lang,kind,label,n,tokens=entries[j];overlap=len(tokens&query_tokens)
            if n==q: score=100 if kind=='preferred' else 96;reason='exact label'
            elif query_tokens<=tokens:
                score=82 if (' '+q+' ') in (' '+n+' ') else 76;score-=min(15,len(tokens-query_tokens)*3);reason='all query tokens'
            elif len(query_tokens)>1 and tokens<=query_tokens and len(tokens-STOP)>=1:
                score=60+min(10,overlap*2);reason='label tokens in query'
            elif meaningful and len((tokens-STOP)&meaningful)>=2 and len((tokens-STOP)&meaningful)/len(meaningful)>=.6:
                score=45+round(10*len((tokens-STOP)&meaningful)/len(meaningful));reason='partial content-token overlap'
            else:continue
            if kind=='alternative' and n!=q:score-=3
            match={'language':lang,'label_type':kind,'label':label,'reason':reason}
            if i not in best or score>best[i][0]:best[i]=(score,reason,[match])
            elif score==best[i][0]:best[i][2].append(match)
    ranked=sorted(best.items(),key=lambda x:(-x[1][0],records[x[0]]['uri']))
    results=[]
    for i,(score,reason,matches) in ranked[:limit]:
        c=records[i];results.append({**c,'score':score,'match_type':reason,'matched_labels':sorted(matches,key=lambda m:(m['language'],m['label_type'],m['label'])),'provenance':{**PROVENANCE,'concept_url':c['uri']}})
    return {'query':query,'results':results,'total_candidates':len(ranked),'caution':CAUTION}
