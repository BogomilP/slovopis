"""Recheck the pinned BulMMLU grammar retrieval sample using the unchanged blind map.
The v0.5 expanded addendum independently predeclares new mappings. Do not copy prompts,
choices, answer labels, local model paths, or any previous rankings into this report.
"""
from pathlib import Path
import argparse,collections,csv,hashlib,json,sys,time

HERE=Path(__file__).resolve().parent
MAP=HERE/'bulmmlu-v040-rule-map.json'
ADDENDUM=HERE/'bulmmlu-v050-coverage-addendum-v2.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def metrics(rows):
    out={}
    for cov in ('direct_rule','partial_rule','no_relevant_rule_card','ambiguous'):
        group=[x for x in rows if x['coverage']==cov];m={'n':len(group),'candidate_produced':sum(bool(x['ranked_ids']) for x in group)}
        if cov in ('direct_rule','partial_rule'):m.update({f'hits_at_{n}':sum(x['rank'] is not None and x['rank']<=n for x in group) for n in (1,3,5)})
        out[cov]=m
    out['per_category']={c:{'n':sum(x['category']==c for x in rows),'targeted_rows':sum(x['category']==c and bool(x['targets']) for x in rows),'hits_at_5':sum(x['category']==c and x['rank'] is not None and x['rank']<=5 for x in rows)} for c in sorted({x['category'] for x in rows})}
    out['semantic_status_counts']=dict(collections.Counter(str(x['semantic_status']) for x in rows))
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--csv',required=True,type=Path);p.add_argument('--root',required=True,type=Path);p.add_argument('--corpus-sha',required=True);p.add_argument('--pack',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    mapping=json.loads(MAP.read_text(encoding='utf-8'));addendum=json.loads(ADDENDUM.read_text(encoding='utf-8'));root=a.root.resolve()
    assert sha(a.csv)==mapping['source']['sha256']==addendum['source_sha256'];assert a.csv.stat().st_size==mapping['source']['bytes']
    assert sha(MAP)==addendum['base_map_sha256']
    assert sha(root/'references/editorial-cards.json')==a.corpus_sha==addendum['fixed_card_edition']['sha256']
    cards=json.loads((root/'references/editorial-cards.json').read_text(encoding='utf-8'));known={x['id'] for x in cards}
    assert all(set(r['targets'])<=known for r in mapping['rows']);changes={r['row']:r for r in addendum['additions']};assert all(set(r['add_targets'])<=known for r in changes.values())
    raw=[]
    with a.csv.open(encoding='utf-8-sig',newline='') as f:
        for fields in csv.reader(f,delimiter=';'):
            assert len(fields)==6
            raw.append(tuple(fields[:5])) # sixth field never read, stored, scored, or passed onward
    assert len(raw)==len(mapping['rows'])==118
    sys.path.insert(0,str(root/'scripts'))
    from intent import ask as deterministic
    from semantic_intent import ask as semantic
    strategies={'deterministic':lambda q:deterministic(q,limit=5),'semantic_fused':lambda q:semantic(q,str(a.pack.resolve()),limit=5,strategy='fused')}
    report={'design':'Repeated answer-key-blind evidence retrieval on the same 118 publicly licensed BulMMLU grammar questions used for v0.4.0. Not a fresh unseen benchmark or multiple-choice answer accuracy. All questions and choices are kept out of this report; no model solver. The v0.5 coverage addendum predeclares additional targets without answer keys or ranks. Broad public category priorities informed additional content. Original frozen-map results are directly comparable at the same top-k; expanded coverage is scored separately.',
        'mapping_sha256':sha(MAP),'coverage_addendum_sha256':sha(ADDENDUM),'source_sha256':sha(a.csv),'fixed_card_edition':{'count':len(cards),'sha256':a.corpus_sha},
        'tested_files':{f:sha(root/f) for f in ('references/editorial-cards.json','data/intent.js','scripts/intent.py','scripts/semantic_intent.py')},
        'semantic_pack_sha256':{f.name:sha(f) for f in sorted(a.pack.iterdir()) if f.is_file()},
        'query_mode':'Original question and four ordered choices A–D separated by newlines. Answer label discarded at ingestion; no text in report.',
        'coverage_v050':addendum['fixed_coverage_counts'],'coverage_changes':len(changes),'metrics_old_map':{},'metrics_v050_map':{},'cases':{},'timing_seconds':{}}
    for name,run in strategies.items():
        t=time.monotonic();out=[]
        for case,fields in zip(mapping['rows'],raw):
            assert case['row']==len(out)+1
            query='\n'.join([fields[0]]+[f'{letter}. {text}' for letter,text in zip('ABCD',fields[1:5])])
            result=run(query);ids=[r['id'] for r in result['results']];rank=next((i+1 for i,c in enumerate(ids) if c in case['targets']),None)
            out.append({'row':case['row'],'category':case['category'],'coverage':case['coverage'],'targets':case['targets'],'rank':rank,'ranked_ids':ids,'semantic_status':result.get('semantic',{}).get('status')})
        report['timing_seconds'][name]=round(time.monotonic()-t,4)
        report['metrics_old_map'][name]=metrics(out);updated=[]
        for row in out:
            c=changes.get(row['row']);new=dict(row)
            if c:
                new['coverage']=c['coverage'];new['targets']=list(dict.fromkeys(row['targets']+c['add_targets']));new['rank']=next((i+1 for i,cid in enumerate(row['ranked_ids']) if cid in new['targets']),None)
            updated.append(new)
        report['metrics_v050_map'][name]=metrics(updated);report['cases'][name]={'old_map':out,'expanded_map':updated}
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'metrics_old_map':report['metrics_old_map'],'metrics_expanded_map':report['metrics_v050_map'],'timing_seconds':report['timing_seconds']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
