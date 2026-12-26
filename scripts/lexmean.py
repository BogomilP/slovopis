#!/usr/bin/env python3
"""Offline reverse dictionary: Wiktionary gloss ranking and local EN/BG concept bridges."""
import argparse
import collections
import json
import math
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

DATA = Path(__file__).resolve().parents[1] / 'data'
STOP = set('a an the somebody someone something who whom which that to of for in on as by or and at with from is are was were be being been it its they their this these those use used using thing type kind word term name called mean means meaning say translate translation bulgarian english find looking need want what when where how me you i can could would one another people person man woman човек който която което които как какво кое кой дума думата нещо онова този тази тези това означава значение нарича наричат говоря кажа превод български английски и или в на от до с за по при към е са се си да че ли го я ги му ми им във със'.split())

def normalize(s):
    return unicodedata.normalize('NFC', ''.join(ch for ch in unicodedata.normalize('NFD',s.lower()) if ch != '\u0301'))

def stem(t):
    if not re.fullmatch('[a-z]+',t): return t
    for end, repl, minimum in [('ies','y',5),('ing','',6),('ers','er',6),('ed','',5),('s','',4)]:
        if t.endswith(end) and len(t)>=minimum:
            t=t[:-len(end)]+repl
            if end in ['ing','ed'] and len(t)>2 and t[-1]==t[-2]:t=t[:-1]
            break
    return t

def tokens(s):
    return [stem(t) for t in re.findall(r'[^\W\d_]+', normalize(s), re.UNICODE) if t not in STOP and len(t)>1]

@lru_cache(maxsize=1)
def index():
    path=DATA/'semantic-lex.js'; s=path.read_text(encoding='utf-8').strip(); prefix='BGLEXLOAD('
    if not s.startswith(prefix) or not s.endswith(');'):raise ValueError('Malformed local meaning index')
    return json.loads(s[len(prefix):-2])

def meaning(query, limit=8):
    """Returns a dict of ranked senses. Scores are heuristic, not confidence probabilities."""
    if not isinstance(query,str) or not 1<=limit<=30:raise ValueError('Expected query text and limit 1..30')
    if len(query)>500:raise ValueError('Meaning queries must be at most 500 characters')
    I=index(); docs=I['d']; posting=I['p']; raw_tokens=list(dict.fromkeys(tokens(query)))[:32]; groups=[]
    matched_alias=[]; aliases=I['a']; flat=' '+ ' '.join(tokens(query))+' '; bridges=[]
    for key,vals in aliases.items():
        ks=tokens(key)
        if ks and ' '+' '.join(ks)+' ' in flat:
            bridges.append((key, vals))
    # Each detected concept adds explicit related terms; labels are never hidden.
    for key,vals in bridges:
        terms=list(dict.fromkeys(t for val in vals for t in tokens(val) if t in posting))
        if terms:
            groups.append((terms,3.8));matched_alias.append(key)
    for t in raw_tokens:
        choices=[]
        if t in posting:choices.append(t)
        # For Cyrillic tokens, reuse short, literal translations from the same local dataset.
        if re.search('[а-яѝ]',t):
            choices+=I['b'].get(t,[])
            if not choices and len(t)>=5:
                for key in I['b']:
                    if len(key)>=4 and (t.startswith(key) and len(t)-len(key)<=3 or key.startswith(t) and len(key)-len(t)<=2):
                        choices+=I['b'][key][:3]
                        if len(choices)>=10:break
        choices=list(dict.fromkeys(x for x in choices if x in posting))[:12]
        if choices:groups.append((choices,1.0 if t.isascii() else .72))
    # De-duplicate groups so bridge repetitions cannot inflate certainty.
    dedup={}
    for ts,w in groups:
        key=tuple(sorted(ts));dedup[key]=max(dedup.get(key,0),w)
    groups=list(dedup.items())
    scores=collections.defaultdict(float);hits=collections.defaultdict(int)
    for alternatives,weight in groups:
        best={}
        for term in alternatives:
            matches=posting[term];idf=1+math.log((len(docs)+1)/(len(matches)+1))
            for i in matches:
                value=idf*weight
                if value>best.get(i,0):best[i]=value
        for i,v in best.items():scores[i]+=v;hits[i]+=1
    phrase=' '.join(raw_tokens)
    bridge_phrases={ ' '.join(tokens(v)) for key,vals in bridges for v in vals if tokens(v) }
    special={'archaic','obsolete','dated','dialectal','rare','nonstandard','non-standard','historical','vulgar','offensive','misspelling'}
    rank=[]
    for i,score in scores.items():
        h,pos,gloss,tags,topics,identifier,length=docs[i];g=' '.join(tokens(' '.join(gloss)))
        if len(raw_tokens)>=2 and phrase in g:score+=3.0
        coverage=hits[i]/max(1,len(groups));score*=.42+.58*coverage
        score*=1/(1+.012*max(0,length-7))
        if special.intersection(tags):score*=.58
        if 'figuratively' in tags:score*=.87
        # Prefer literal dictionary translation of the inferred concept, not text merely mentioning it.
        if bridge_phrases.intersection(' '.join(tokens(x)) for gl in gloss for x in re.split(r'[,;]', gl.split('(')[0])):
            score+=30
        if bridges and ('opposite of' in normalize(query) or 'противоположно на' in normalize(query)) and pos=='adj':score+=6
        if ('feeling of' in normalize(query) or 'чувство на' in normalize(query)) and pos=='noun':score+=4
        rank.append((score,i,coverage))
    rank.sort(key=lambda x:(-x[0],docs[x[1]][0],x[1]));result=[];seen=set()
    for score,i,coverage in rank:
        h,pos,gloss,tags,topics,identifier,length=docs[i];key=(h,pos)
        if key in seen:continue
        seen.add(key)
        result.append({'rank':len(result)+1,'headword':h,'pos':pos,'glosses':gloss,'tags':tags,'topics':topics,'sense_id':identifier,'score':round(score,3),'query_group_coverage':round(coverage,3),'provenance':{'source':'English Wiktionary contributors via Kaikki/Wiktextract','license':'CC BY-SA 4.0','url':'https://en.wiktionary.org/wiki/'+quote(h.replace(' ','_'),safe='')+'#Bulgarian','official_beron':False}})
        if len(result)>=limit:break
    return {'query':query,'query_groups':[list(x) for x,w in groups],'concept_bridges':matched_alias,'status':'candidate_matches' if result else 'no_match','results':result,'caution':'These are ranked descriptive senses, not a normative determination or exhaustive semantic model. Query group coverage and scores are lexical heuristics, not probabilities. Examine glosses and labels; if no plausible result, try another formulation.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('query');p.add_argument('--limit',type=int,default=8);a=p.parse_args();print(json.dumps(meaning(a.query,a.limit),ensure_ascii=False,indent=2))
