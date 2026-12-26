"""Compatibility check on the unchanged v0.10 corpus prior to new v0.11 cards.

Run against a trusted v0.11 scope implementation while it has exactly the v0.10
canonical corpus, intent index and optional pack. This repeated diagnostic never
tunes or reads source text other than already-shipped synthetic test fixtures.
"""
from pathlib import Path
import argparse,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pack',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
 assert sha(ROOT/'references/editorial-cards.json')=='82c4d4d6e6bdab3cdb1ccda085c9103c9b0b6b8850898b105b096466acdcbb93'
 assert sha(ROOT/'data/intent.js')=='9c0b7505cffc72781664cc9bbd9a0d595ebb9c037d7d8e24f7b3cdd32f60d2f1'
 assert sha(a.pack/'passages.npy')=='e931b3ce8b7b86cf63835da6d43819830cd03ed96141779614676d872caacc7e'
 reports=('V100-HELDOUT-RESULT.json','V100-V090-REGRESSION.json','V100-V080-REGRESSION.json','V100-V070-REGRESSION.json','V100-V060-REGRESSION.json','V100-V050-REGRESSION.json','V100-DEV-CURRENT-RESULT.json')
 out={'status':'Repeated exact compatibility check on unchanged v0.10 corpus; not a new held-out test. Scoped feature omitted from each query.','before_corpus_sha256':sha(ROOT/'references/editorial-cards.json'),'before_index_sha256':sha(ROOT/'data/intent.js'),'before_pack_vectors_sha256':sha(a.pack/'passages.npy'),'implementation_sha256':{f:sha(ROOT/f) for f in ('scripts/intent.py','scripts/semantic_intent.py')},'old_reports_sha256':{f:sha(ROOT/'tests'/f) for f in reports},'modes':{}}
 for mode in ('deterministic','fused'):
  checked=0;differences=[]
  for file in reports:
   prior=json.loads((ROOT/'tests'/file).read_text())['results'][mode]['cases']
   for i,case in enumerate(prior):
    q=case['query'];r=intent.ask(q) if mode=='deterministic' else semantic_intent.ask(q,str(a.pack.resolve()))
    ranked=[{'id':x['id'],'url':x.get('url'),'score':x.get('score'),'confidence':x.get('confidence')} for x in r['results']]
    if ranked!=case['ranked'] or r['assessment']!=case['assessment'] or r.get('semantic',{}).get('status')!=case.get('semantic_status') or 'scope' in r:
     differences.append({'fixture':file,'row':i+1})
    checked+=1
  assert checked==247
  out['modes'][mode]={'queries':checked,'exact_rank_score_confidence_and_assessment_matches':checked-len(differences),'differences':differences}
  print(mode,checked-len(differences),'/',checked,flush=True)
 a.out.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 assert not any(m['differences'] for m in out['modes'].values()),'Default unscoped behavior differs'
if __name__=='__main__':main()
