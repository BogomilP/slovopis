#!/usr/bin/env python3
"""Score explicit target cards with frozen deterministic and optional local E5.

The v0.6 independent fixture is authored separately from aliases and ranking.
Other supplied cases are labeled author-smoke or repeated regression, not unseen.
No external model calls, installation, or training. No absolute private paths
are recorded in results. Use the same frozen corpus for both methods.
"""
from pathlib import Path
import argparse,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import intent

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cases',type=Path,default=ROOT/'tests/V060-HELDOUT-CASES.json');p.add_argument('--kind',choices=['independent','author-smoke','repeated-regression'],required=True);p.add_argument('--pack',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    data=json.loads(a.cases.read_text(encoding='utf-8'));cases=data['cases'];ids={c['id'] for c in json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))};rows=[]
    if a.pack:
        import semantic_intent
        # Must be an actual verified and active pack, not a silently substituted fallback.
        first=semantic_intent.ask('syntax-v060-share-recipient',str(a.pack.resolve()))
        if first.get('semantic',{}).get('status')!='active':raise ValueError('verified v0.6 semantic pack required')
    for c in cases:
        targets=c.get('targets',c.get('expected_card_ids',[]));assert set(targets)<=ids
        # The author-designed qualitative controls are informative, not negatives.
        scored=a.kind!='author-smoke' or c.get('expectation')=='evidence'
        d={'query':c['query'],'category':c.get('category'),'targets':targets,'scored':scored};modes={'deterministic':intent.ask(c['query'])}
        if a.pack:modes['fused']=semantic_intent.ask(c['query'],str(a.pack.resolve()))
        for name,value in modes.items():
            if name=='fused' and value.get('semantic',{}).get('status') not in ('active','abstained'):raise ValueError('semantic pack fell back')
            result=value['results'];rank=next((k+1 for k,x in enumerate(result) if x['id'] in targets),None)
            d[name]={'rank':rank,'rejected':not result if not targets and scored else None,'ranked':[{'id':i['id'],'url':i.get('url')} for i in result], 'semantic_status':value.get('semantic',{}).get('status') if name=='fused' else None}
        rows.append(d)
    pos=[r for r in rows if r['targets'] and r['scored']];neg=[r for r in rows if not r['targets'] and r['scored']];metrics={}
    for name in ('deterministic','fused') if a.pack else ('deterministic',):
        metrics[name]={'positive':len(pos),'acceptable_top1':sum(r[name]['rank']==1 for r in pos),'acceptable_top3':sum(bool(r[name]['rank'] and r[name]['rank']<=3) for r in pos),'acceptable_top5':sum(bool(r[name]['rank'] and r[name]['rank']<=5) for r in pos),'negative':len(neg),'unrelated_no_match':sum(r[name]['rejected'] for r in neg),'qualitative_controls':sum(not r['scored'] for r in rows)}
    result={'kind':a.kind,'design':data.get('design',data.get('caveat')),'fixture_name':a.cases.name,'case_sha256':hashlib.sha256(a.cases.read_bytes()).hexdigest(),'scorer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'tested_files':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ('data/cards.js','data/intent.js','scripts/intent.py','references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json')},'semantic_pack_vectors_sha256':hashlib.sha256((a.pack/'passages.npy').read_bytes()).hexdigest() if a.pack else None,'metrics':metrics,'cases':rows,'caveat':'Selected evidence retrieval only; not answer correctness, automatic proofreading, normative completeness, or population accuracy.'}
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(metrics,ensure_ascii=False))
if __name__=='__main__':main()
