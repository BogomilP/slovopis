"""Adapt actual safety backend rows to the existing browser parity runner, no new scores."""
from pathlib import Path
import argparse,json,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',required=True);p.add_argument('--backend',required=True,type=Path);p.add_argument('--adapted',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();d=json.loads(a.backend.read_bytes());assert len(d['classic_cases'])==len(d['unscoped_cases'])==604 and not d['scoped_cases'] and not d['scoped_classic_cases'] and len(d['technical_cases'])==20
 first,second,*rest=d['technical_cases'];assert first['query']==second['query'] and first['scope']==second['scope']=='grammar' and first['ranking']['requested']=='classic' and second['ranking']['requested']=='fielded'
 # Repartition one already executed scoped exact pair for the legacy harness; never duplicate or recompute any result.
 d['scoped_classic_cases']=[first];d['scoped_cases']=[second];d['technical_cases']=rest;d['original_safety_backend_sha256']=sha(a.backend);assert sum(len(d[k])for k in ('classic_cases','unscoped_cases','scoped_cases','scoped_classic_cases','technical_cases'))==1228;a.adapted.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
 subprocess.run([sys.executable,'-B',str(ROOT/'tests/evaluate_v170_browser_ranking.py'),'--browser',a.browser,'--input-report',str(a.adapted.resolve()),'--output',str(a.output.resolve())],cwd=ROOT,check=True)
if __name__=='__main__':main()
