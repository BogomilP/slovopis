"""Evaluate frozen independent v0.7 fixtures and unchanged historical regressions.
Requires Python 3 and optional E5 runtime with trusted local verified model pack.
No network, shell execution, model installation, or changing fixtures.
Example: python -B tests/evaluate_v070_heldout.py --model-python /local/python --pack /local/verified-pack
"""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TESTS=ROOT/'tests'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--model-python',required=True,type=Path);p.add_argument('--pack',required=True,type=Path);p.add_argument('--fixtures',nargs='+',choices=['070','060','050'],default=['070','060','050']);args=p.parse_args()
 ids={c['id'] for c in json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))}
 filehash={f:sha(ROOT/f) for f in ['references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','data/cards.js','data/intent.js','scripts/bgref.py','scripts/intent.py','scripts/semantic_intent.py']}
 modelhash={f:sha(args.pack/f) for f in ['pack.json','passages.npy','tokenizer.json','model_quint8_avx2.onnx']}
 configs={'deterministic':([sys.executable,'-B','scripts/bgref.py','ask','{query}'],['python','-B','scripts/bgref.py','ask','{query}']), 'fused':([str(args.model_python.absolute()),'-B','scripts/semantic_intent.py','--pack',str(args.pack.resolve()),'--strategy','fused','{query}'],['$LOCAL_MODEL_PYTHON','-B','scripts/semantic_intent.py','--pack','$ABSOLUTE_VERIFIED_PACK_PATH','--strategy','fused','{query}'])}
 for version in args.fixtures:
  fixture=TESTS/f'V{version}-HELDOUT-CASES.json';data=json.loads(fixture.read_text(encoding='utf-8'));cases=data['cases'];expected={'070':(23,4),'060':(21,4),'050':(24,4)}[version];assert (sum(bool(x['targets']) for x in cases),sum(not x['targets'] for x in cases))==expected
  assert all(set(c['targets'])<=ids for c in cases)
  report={'status':'independent frozen held-out' if version=='070' else 'repeated historical regression; not independent','design':data['design'],'heldout_case_sha256':sha(fixture),'scoring_script_sha256':sha(__file__),'tested_files':filehash,'verified_model_files':modelhash,'results':{}}
  for mode,(command,portable) in configs.items():
   start=time.perf_counter();rows=[]
   for c in cases:
    proc=subprocess.run([v.replace('{query}',c['query']) for v in command],cwd=ROOT,capture_output=True,check=True,timeout=120)
    result=json.loads(proc.stdout);items=result['results'] if isinstance(result,dict) else result
    ranked=[{'id':i['id'],'url':i.get('url'),'score':i.get('score'),'confidence':i.get('confidence')} for i in items]
    rank=next((k+1 for k,x in enumerate(ranked) if x['id'] in c['targets']),None)
    rows.append({**c,'rank':rank,'ranked':ranked,'rejected':not ranked if not c['targets'] else None})
   pos=[x for x in rows if x['targets']];neg=[x for x in rows if not x['targets']]
   metrics={'positive':len(pos),'acceptable_top1':sum(x['rank']==1 for x in pos),'acceptable_top3':sum(bool(x['rank'] and x['rank']<=3) for x in pos),'acceptable_top5':sum(bool(x['rank'] and x['rank']<=5) for x in pos),'negative':len(neg),'unrelated_no_match':sum(x['rejected'] for x in neg),'elapsed_seconds':round(time.perf_counter()-start,3)}
   report['results'][mode]={'command':portable,'metrics':metrics,'cases':rows}
   print(version,mode,json.dumps(metrics),flush=True)
  f=TESTS/('V070-HELDOUT-RESULT.json' if version=='070' else f'V070-V{version}-REGRESSION.json')
  f.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
