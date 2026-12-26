#!/usr/bin/env python3
"""Repeated, answer-key-blind BulMMLU rule-evidence diagnostic on v0.9.

Use the exact separately acquired licensed CSV, a trusted local project, and
optional verified local model pack. This script never fetches a source, calls a
provider, evaluates choice correctness, or includes question/choice text/keys
in its report. The preregistered maps remain separate from retrieval inputs.
"""
from pathlib import Path
import argparse,collections,csv,hashlib,json,sys,time

HERE=Path(__file__).resolve().parent
MAP=HERE/'bulmmlu-v040-rule-map.json'
OLD=HERE/'bulmmlu-v050-coverage-addendum-v2.json'
NEW=HERE/'bulmmlu-v090-coverage-addendum.json'
COVERAGE=('no_relevant_rule_card','partial_rule','direct_rule')


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))


def apply_addendum(rows, addendum, known):
    changes={r['row']:r for r in addendum['additions']}
    if len(changes)!=len(addendum['additions']):raise ValueError('Duplicate row in coverage addendum')
    output=[]
    for row in rows:
        item=dict(row);change=changes.pop(row['row'],None)
        if change:
            if row['coverage']=='ambiguous' or change['coverage'] not in COVERAGE or row['coverage'] not in COVERAGE or COVERAGE.index(change['coverage'])<COVERAGE.index(row['coverage']):
                raise ValueError('Unsupported coverage downgrade or ambiguous-row change')
            add=change['add_targets']
            if not isinstance(add,list) or not add or any(i not in known for i in add):raise ValueError('Unknown mapped card ID')
            item['coverage']=change['coverage'];item['targets']=list(dict.fromkeys(row['targets']+add))
        output.append(item)
    if changes:raise ValueError('Addendum references nonexistent row')
    expected=addendum.get('fixed_coverage_counts')
    if expected and dict(collections.Counter(r['coverage'] for r in output))!=expected:raise ValueError('Preregistered coverage counts differ')
    return output


def metrics(rows):
    out={}
    for cov in ('direct_rule','partial_rule','no_relevant_rule_card','ambiguous'):
        group=[x for x in rows if x['coverage']==cov];m={'n':len(group),'candidate_produced':sum(bool(x['ranked_ids']) for x in group)}
        if cov in ('direct_rule','partial_rule'):
            m.update({f'hits_at_{n}':sum(x['rank'] is not None and x['rank']<=n for x in group) for n in (1,3,5)})
        out[cov]=m
    out['per_category']={c:{'n':sum(x['category']==c for x in rows),'targeted_rows':sum(x['category']==c and bool(x['targets']) for x in rows),'hits_at_5':sum(x['category']==c and x['rank'] is not None and x['rank']<=5 for x in rows)} for c in sorted({x['category'] for x in rows})}
    out['semantic_status_counts']=dict(collections.Counter(str(x['semantic_status']) for x in rows))
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--csv',required=True,type=Path);p.add_argument('--root',required=True,type=Path);p.add_argument('--pack',type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    root=a.root.resolve();base=read(MAP);old=read(OLD);new=read(NEW)
    if sha(a.csv)!=base['source']['sha256'] or a.csv.stat().st_size!=base['source']['bytes'] or old['source_sha256']!=sha(a.csv) or new['source_sha256']!=sha(a.csv):raise ValueError('Wrong pinned benchmark bytes')
    if sha(MAP)!=old['base_map_sha256'] or sha(MAP)!=new['base_map_sha256'] or sha(OLD)!=new['v050_addendum_sha256']:raise ValueError('Prior maps do not match frozen hashes')
    cardpath=root/'references/editorial-cards.json';cards=read(cardpath);known={x['id'] for x in cards}
    if sha(cardpath)!=new['fixed_card_edition']['sha256'] or len(cards)!=new['fixed_card_edition']['count']:raise ValueError('Corpus differs from predeclared v0.9 map')
    if any(not set(row['targets'])<=known for row in base['rows']):raise ValueError('Prior mapped card disappeared')
    v050=apply_addendum(base['rows'],old,known);v090=apply_addendum(v050,new,known)
    raw=[]
    with a.csv.open(encoding='utf-8-sig',newline='') as f:
        for fields in csv.reader(f,delimiter=';'):
            if len(fields)!=6:raise ValueError('Unexpected CSV schema')
            raw.append(tuple(fields[:5])) # sixth field discarded; never read by the ranking functions
    if len(raw)!=len(base['rows']) or len(raw)!=118:raise ValueError('Unexpected benchmark row count')
    sys.path.insert(0,str(root/'scripts'))
    from intent import ask as deterministic
    strategies={'deterministic':lambda q:deterministic(q,limit=5)}
    if a.pack:
        from semantic_intent import ask as semantic
        strategies['semantic_fused']=lambda q:semantic(q,str(a.pack.resolve()),limit=5,strategy='fused')
    report={'design':'Repeated answer-key-blind rule-evidence retrieval on the same 118 publicly licensed BulMMLU rows. The new scope mapping was independently preregistered on final cards before retrieval; not a new held-out sample, multiple-choice accuracy, or proofreading correctness. No questions, choices, answers or provider calls in this report.',
      'base_map_sha256':sha(MAP),'v050_addendum_sha256':sha(OLD),'v090_addendum_sha256':sha(NEW),'source_sha256':sha(a.csv),'fixed_card_edition':new['fixed_card_edition'],'tested_files':{f:sha(root/f) for f in ('references/editorial-cards.json','data/intent.js','scripts/intent.py','scripts/semantic_intent.py')},'query_mode':'Question and four choices A-D in original order; answer field discarded at ingest. No prompt text in report.','coverage_v050':old['fixed_coverage_counts'],'coverage_v090':new['fixed_coverage_counts'],'coverage_changes':len(new['additions']),'metrics_old_map':{},'metrics_v050_map':{},'metrics_v090_map':{},'cases':{},'timing_seconds_warm':{}}
    if a.pack:report['semantic_pack_sha256']={f.name:sha(f) for f in sorted(a.pack.iterdir()) if f.is_file()}
    groups={'old_map':base['rows'],'v050_map':v050,'v090_map':v090}
    for name,run in strategies.items():
        t=time.monotonic();rankings=[]
        for i,fields in enumerate(raw):
            query='\n'.join([fields[0]]+[f'{letter}. {text}' for letter,text in zip('ABCD',fields[1:5])])
            result=run(query);ids=[r['id'] for r in result['results']]
            rankings.append((ids,result.get('semantic',{}).get('status')))
        report['timing_seconds_warm'][name]=round(time.monotonic()-t,4)
        report['cases'][name]={}
        for label,maprows in groups.items():
            out=[]
            for i,(row,(ids,status)) in enumerate(zip(maprows,rankings),1):
                if row['row']!=i:raise ValueError('Unexpected map ordering')
                rank=next((k+1 for k,c in enumerate(ids) if c in row['targets']),None)
                out.append({'row':i,'category':row['category'],'coverage':row['coverage'],'targets':row['targets'],'rank':rank,'ranked_ids':ids,'semantic_status':status})
            report['metrics_'+label][name]=metrics(out);report['cases'][name][label]=out
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('coverage_v050','coverage_v090','metrics_old_map','metrics_v050_map','metrics_v090_map','timing_seconds_warm')},ensure_ascii=False))

if __name__=='__main__':main()
