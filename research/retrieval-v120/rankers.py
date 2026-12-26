"""Experimental, local research rankers. Do not import from production yet.

No source text beyond existing independent cards; no new model weights. Uses the
same v0.11 intent corpus and optional E5 vector pack.
"""
from functools import lru_cache
from collections import Counter, defaultdict
from pathlib import Path
import math,json,re,sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
import intent, semantic_intent

# Corpus-independent field constants, never per-rule or per-topic.
FIELDS=(('title',2.4),('en',2.1),('cue',1.45),('body',1.0),('example',1.1))
K=1.2
B=.60
PHRASE_LENGTH=(2,3,4)
PAIR_WEIGHT=1.25
QUOTE_WEIGHT=1.35
STRUCT_WEIGHT=.8
RRF_K=6
CONJUNCTIONS=frozenset(('и','или','да','че','ако','но','а','като','and','or','that','if','but'))
HARD_MAX_QUERY_TOKENS=120
FIELD_RANKERS=('field','field_phrase','rank_fuse')
FUSED_RANKERS=('guarded','reciprocal','reciprocal_views')

_QUOTE=re.compile(r'„([^“”]{1,160})[“”]|“([^”]{1,160})”|"([^"]{1,160})"|«([^»]{1,160})»|`([^`]{1,160})`')
def spans(text):
    out=[]
    for m in _QUOTE.finditer(text):
        out.extend(intent.words(next(x for x in m.groups() if x is not None)))
    return frozenset(out)

def structure(text):
    # Weak generic structural token features, not a parser or normative verdict.
    nums=re.findall(r'(?<!\w)\d+(?!\w)',text)
    out={'digit:'+str(min(len(n),5)) for n in nums}
    if re.search(r'(?<!\w)\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?!\w)',text):
        out.add('digit:three-group')
    if re.search(r'(?<!\w)\d+[.,:]\d+(?!\w)',text):
        out.add('digit:separator')
    if re.search(r'(?<!\w)\d+\s*[-–—/]\s*\d+(?!\w)',text):
        out.add('digit:range')
    if re.search(r'\b(?:[a-zA-ZА-Яа-я]+\d+|\d+[a-zA-ZА-Яа-я]+)\b',text):
        out.add('digit:alphanumeric')
    for tok,n in Counter(intent.words(text)).items():
        if n>1 and tok in CONJUNCTIONS:out.add('repeated:'+tok)
    return out

@lru_cache(maxsize=1)
def registry():
    d=intent._load()
    notes=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))
    topics=json.loads((ROOT/'references/TOPICS.json').read_text(encoding='utf-8'))
    aliases=json.loads((ROOT/'references/intent-aliases.json').read_text(encoding='utf-8'))
    stop=set(d['stop'])
    documents={}
    termdf=Counter();phrasedf=Counter();structdf=Counter();fieldtot=Counter()
    for i,c in enumerate(notes+topics):
        iscard=i<len(notes)
        lid=c['id'] if iscard else 'map-'+str(i-len(notes)+1).zfill(2)
        textfields={'title':c['title'],'en':c.get('en',''),
                    'cue':' '.join(dict.fromkeys(intent.words(c.get('tags','')+' '+aliases.get(lid,'')))),
                    'body':c.get('body',c.get('detail','')),'example':c.get('example','')}
        fields={};phrases=set();terms=set()
        for field,_ in FIELDS:
            seq=intent.words(textfields[field]);tf=Counter(x for x in seq if x not in stop)
            fieldtot[field]+=sum(tf.values())
            fields[field]=tf;terms.update(tf)
            if field=='cue':continue  # unordered cue text is not sentence evidence
            for n in PHRASE_LENGTH:
                for j in range(len(seq)-n+1):
                    p=tuple(seq[j:j+n])
                    if n>=3 or any(t not in stop for t in p):
                        phrases.add(p)
        st=structure(' '.join(textfields[k] for k in ('title','body','example','en')))
        termdf.update(terms);phrasedf.update(phrases);structdf.update(st)
        documents[lid]={'fields':fields,'phrases':phrases,'structure':st,'kind':'card' if iscard else 'topic'}
    N=len(documents)
    idf=lambda df:math.log(1+(N-df+.5)/(df+.5))
    terms={t:idf(n) for t,n in termdf.items()}
    phrases={p:idf(n) for p,n in phrasedf.items()}
    structs={p:idf(n) for p,n in structdf.items()}
    averages={f:fieldtot[f]/N or 1. for f,_ in FIELDS}
    first=defaultdict(list)
    for t in sorted(terms):first[t[0]].append(t)
    return documents,terms,phrases,structs,averages,first,stop

@lru_cache(maxsize=2048)
def expansions(term):
    _,terms,_,_,_,first,_=registry()
    matches=[]
    if term in terms:matches.append((term,1.0))
    if len(term)>=4:
        rel=[]
        for t in first.get(term[0],[]):
            if t==term:continue
            val=intent.similarity(term,t)
            if val>0: rel.append((t,val))
        # Query-local alternatives, not all fuzzy near-matches. Exact never absent.
        matches.extend(sorted(rel,key=lambda x:(-x[1],x[0]))[:5])
    return tuple(matches)

def exact_locator(q,base):
    return base['assessment']['selection']=='exact_reference'
def lexical_ranks(q,scope=None):
    """Return original ranking and experimental lexical candidate ordering."""
    base=intent.ask(q,limit=25,scope=scope)
    old=[x['id'] for x in base['results']]
    if not old or exact_locator(q,base):
        return {'base':old,**{n:old for n in FIELD_RANKERS}},base
    docs,idf,phrasedf,structdf,means,first,stop=registry()
    eligible,_=intent.resolve_scope(q,scope,intent._load()['documents'])
    raw=intent.words(q)[:HARD_MAX_QUERY_TOKENS]
    qs=list(dict.fromkeys(t for t in raw if t not in stop))
    if not qs:
        return {'base':old,**{n:old for n in FIELD_RANKERS}},base
    quote=spans(q);st=structure(q)
    qphrases=[]
    for n in PHRASE_LENGTH:
        for i in range(len(raw)-n+1):
            p=tuple(raw[i:i+n])
            if p in phrasedf and (n>=3 or any(x not in stop for x in p)):
                # Very common phrases convey no distinction.
                if phrasedf[p]>=1.6:
                    qphrases.append((i,i+n,p))
    exp={t:expansions(t) for t in qs}
    pure=[];phr=[]
    for lid,doc in docs.items():
        if eligible is not None and lid not in eligible:continue
        fields=doc['fields']
        # BM25F combines normalized field frequencies then saturates.
        fs={}
        for qterm in qs:
            vals=[]
            for tok,sim in exp[qterm]:
                tf=0.
                for field,w in FIELDS:
                    bag=fields[field]
                    if tok in bag:
                        norm=(1-B)+B*sum(bag.values())/means[field]
                        tf+=w*bag[tok]/norm
                if tf>0:
                    val=idf[tok]*(sim**2)*tf*(K+1)/(tf+K)
                    if qterm in quote:val*=QUOTE_WEIGHT
                    vals.append((val,sim))
            if vals:fs[qterm]=max(vals)
        if not fs:continue
        lex=sum(v[0] for v in fs.values())*(.55+.45*len(fs)/len(qs))
        if doc['kind']=='topic' and lid not in intent._load()['target_topics']:lex*=.63
        pure.append((lid,lex))
        # Phrase evidence is at most two nonoverlapping query spans; avoids
        # multiplying a single long match into many overlapping bonus n-grams.
        matches=[]
        for i,j,p in qphrases:
            if p in doc['phrases']:
                w=phrasedf[p]*(1+.22*(len(p)-2))
                if all(t in quote for t in p):w*=QUOTE_WEIGHT
                matches.append((w,i,j,p))
        used=set();extra=0.;nmatch=0
        for w,i,j,p in sorted(matches,key=lambda e:(-e[0],e[1],e[2])):
            loc=set(range(i,j))
            if loc&used:continue
            extra+=w;used|=loc;nmatch+=1
            if nmatch==2:break
        struct=sum(structdf[x] for x in st&doc['structure'] if structdf.get(x,0)>1.1)
        # Structure is only a weak additional cue, never sufficient for a candidate.
        extra+=STRUCT_WEIGHT*min(struct,4.)
        score=lex+PAIR_WEIGHT*extra
        if doc['kind']=='topic' and lid not in intent._load()['target_topics']:score*=.85
        phr.append((lid,score))
    ordered=lambda x:[lid for lid,score in sorted(x,key=lambda y:(-y[1],y[0])) if score>0][:25]
    field=ordered(pure);field_phrase=ordered(phr)
    rrf=reciprocal(old,field_phrase,1.,1.15)
    return {'base':old,'field':field,'field_phrase':field_phrase,'rank_fuse':rrf},base

def reciprocal(left,right,wl=1.,wr=1.,k=RRF_K):
    scores=defaultdict(float)
    for rank,lid in enumerate(left,1):scores[lid]+=wl/(k+rank)
    for rank,lid in enumerate(right,1):scores[lid]+=wr/(k+rank)
    return sorted(scores,key=lambda x:(-scores[x],x))[:25]

def semantic_ranks(q,pack,lexical,scope=None):
    """Actual existing pinned E5, no generated language or network."""
    base=semantic_intent.ask(q,pack,limit=25,scope=scope)
    old=[x['id'] for x in base['results']]
    if exact_locator(q,base) or base.get('semantic',{}).get('status') in ('fallback','not_needed'):
        return {'base':old,**{n:old for n in FUSED_RANKERS}},base
    enc,docs,v=semantic_intent._load(str(semantic_intent.local_dir(pack)))
    qv=enc.encode([q],"query: ")[0]
    s=enc.np.matmul(v,qv)
    composite=.43*s[:,0]+.57*s[:,1]
    eligible,_=intent.resolve_scope(q,scope,docs)
    indexes=[i for i in range(len(docs)) if eligible is None or docs[i]['id'] in eligible]
    order=lambda a:sorted(indexes,key=lambda i:(-float(a[i]),docs[i]['id']))
    si=order(composite);ci=order(s[:,0]);bi=order(s[:,1])
    topidx=si[0];top=float(composite[topidx])
    cue_rank=ci.index(topidx)+1;body_rank=bi.index(topidx)+1
    gap=top-float(composite[si[1]]) if len(si)>1 else 0.
    # Preserve the existing semantic false-positive gate and avoid broadening
    # lexical abstention merely because another vector is available.
    if not lexical and not(top>=.82 and cue_rank<=5 and body_rank<=5):
        return {'base':old,**{n:old for n in FUSED_RANKERS}},base
    cutoff=max(.76,top-.065)
    sem=[docs[i]['id'] for i in si if float(composite[i])>=cutoff][:25]
    allow=set(sem)
    cues=[docs[i]['id'] for i in ci if docs[i]['id'] in allow][:25]
    bodies=[docs[i]['id'] for i in bi if docs[i]['id'] in allow][:25]
    promote=not lexical or (cue_rank<=2 and body_rank<=2 and top>=.83 and gap>=.004)
    if promote:
        seq=sem[:1]+lexical[:3]+sem[1:2]+lexical[3:]+sem[2:10]
    else:
        seq=lexical[:1]+sem[:1]+lexical[1:3]+sem[1:2]+lexical[3:]+sem[2:10]
    guard=list(dict.fromkeys(seq))[:25]
    fused=reciprocal(lexical,sem,1.0,.95)
    view_fusion=reciprocal(cues,bodies,.43,.57)
    views=reciprocal(lexical,view_fusion,1.0,.95)
    return {'base':old,'guarded':guard,'reciprocal':fused,'reciprocal_views':views},base
