"""Score frozen bilingual cases against any command returning JSON results.
Pass JSON array tokens via --command-json; one token must contain {query}.
No shell execution, external network, or runtime model installation is performed.
Example: --command-json '["python","-B","scripts/bgref.py","ask","{query}"]'
"""
from pathlib import Path
import argparse,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[1]
CASES=Path(__file__).with_name('V040-HELDOUT-CASES.json')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--command-json',required=True);p.add_argument('--name',required=True);p.add_argument('--output',required=True,type=Path);args=p.parse_args()
 command=json.loads(args.command_json)
 assert isinstance(command,list) and all(isinstance(v,str) for v in command) and sum('{query}' in v for v in command)==1
 case_file=json.loads(CASES.read_text());rows=[]
 ids={c['id'] for c in json.loads((ROOT/'references/editorial-cards.json').read_text())}
 cases=case_file['cases'];assert len(cases)==36 and sum(bool(c['targets']) for c in cases)==30
 assert all(set(c['targets'])<=ids for c in cases)
 for case in cases:
  proc=subprocess.run([v.replace('{query}',case['query']) for v in command],cwd=ROOT,capture_output=True,check=True,timeout=120)
  result=json.loads(proc.stdout);items=result['results'] if isinstance(result,dict) else result
  candidates=[{'id':i['id'],'url':i.get('url'),'score':i.get('score'),'confidence':i.get('confidence')} for i in items]
  rank=next((k+1 for k,x in enumerate(candidates) if x['id'] in case['targets']),None)
  rows.append({**case,'rank':rank,'ranked':candidates,'rejected':not candidates if not case['targets'] else None})
 pos=[x for x in rows if x['targets']];neg=[x for x in rows if not x['targets']]
 result={'name':args.name,'design':case_file['design'],'heldout_case_sha256':hashlib.sha256(CASES.read_bytes()).hexdigest(),'scoring_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'tested_files':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ['data/cards.js','data/intent.js','scripts/intent.py']},'command':command,'metrics':{'positive':len(pos),'acceptable_top1':sum(x['rank']==1 for x in pos),'acceptable_top3':sum(bool(x['rank'] and x['rank']<=3) for x in pos),'acceptable_top5':sum(bool(x['rank'] and x['rank']<=5) for x in pos),'negative':len(neg),'unrelated_no_match':sum(x['rejected'] for x in neg)},'cases':rows}
 args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(result['metrics'],ensure_ascii=False))
if __name__=='__main__':main()
