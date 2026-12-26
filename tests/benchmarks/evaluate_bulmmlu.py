"""Frozen answer-key-blind evidence retrieval test. No network, model downloads, or source prompts in results."""
from pathlib import Path
import argparse, csv, hashlib, json, sys, collections
HERE=Path(__file__).resolve().parent
MAP=HERE/'bulmmlu-v040-rule-map.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--csv',required=True,type=Path);p.add_argument('--root',required=True,type=Path);p.add_argument('--pack',type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
 mapping=json.loads(MAP.read_text(encoding='utf-8'));root=a.root.resolve(); assert sha(a.csv)==mapping['source']['sha256'] and a.csv.stat().st_size==mapping['source']['bytes'];assert sha(root/'references/editorial-cards.json')==mapping['fixed_card_edition']['sha256']
 with a.csv.open(encoding='utf-8-sig',newline='') as f:raw=list(csv.reader(f,delimiter=';'))
 assert len(raw)==len(mapping['rows'])==118 and all(len(row)==6 and row[-1] in 'ABCD' and len(row[-1])==1 for row in raw)
 sys.path.insert(0,str(root/'scripts'));from intent import ask as deterministic
 strategies={'deterministic':lambda q:deterministic(q,limit=5)}
 if a.pack:
  from semantic_intent import ask as sem
  strategies['semantic_fused']=lambda q:sem(q,str(a.pack.resolve()),limit=5,strategy='fused')
 report={'design':mapping['design'],'mapping_sha256':sha(MAP),'source_sha256':sha(a.csv),'fixed_card_edition':mapping['fixed_card_edition'],'tested_files':{f:sha(root/f) for f in ('references/editorial-cards.json','data/intent.js','scripts/intent.py','scripts/semantic_intent.py')},'query_mode':'Unmodified question and ordered choices A–D separated by newlines; sixth answer field never sent to any ranker. No text in results.','metrics':{},'cases':{}}
 for name,run in strategies.items():
  out=[]
  for case,fields in zip(mapping['rows'],raw):
   assert case['row']==len(out)+1
   # Do not expose the sixth element, even indirectly. No answer-dependent filtering.
   query='\n'.join([fields[0]]+[f'{letter}. {text}' for letter,text in zip('ABCD',fields[1:5])]);r=run(query);ids=[x['id'] for x in r['results']];rank=next((i+1 for i,c in enumerate(ids) if c in case['targets']),None)
   out.append({'row':case['row'],'category':case['category'],'coverage':case['coverage'],'targets':case['targets'],'rank':rank,'ranked_ids':ids,'semantic_status':r.get('semantic',{}).get('status')})
  metrics={}
  for cov in ('direct_rule','partial_rule','no_relevant_rule_card','ambiguous'):
   rows=[x for x in out if x['coverage']==cov];m={'n':len(rows),'candidate_produced':sum(bool(x['ranked_ids']) for x in rows)}
   if cov in ('direct_rule','partial_rule'):m.update({f'hits_at_{n}':sum(x['rank'] is not None and x['rank']<=n for x in rows) for n in (1,3,5)})
   metrics[cov]=m
  metrics['per_category']={c:{'n':sum(x['category']==c for x in out),'targeted_rows':sum(x['category']==c and bool(x['targets']) for x in out),'hits_at_5':sum(x['category']==c and x['rank'] is not None and x['rank']<=5 for x in out)} for c in sorted({x['category'] for x in out})}
  metrics['semantic_status_counts']=dict(collections.Counter(str(x['semantic_status']) for x in out));report['metrics'][name]=metrics;report['cases'][name]=out
 a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report['metrics'],ensure_ascii=False,indent=2))
if __name__=='__main__':main()
