"""Replay exact v0.20 historical browser backend rows (not a fresh retrieval test)."""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',required=True);p.add_argument('--replay',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 source=ROOT/'tests/V200-BROWSER-BACKEND-CASES.json';assert sha(source)=='67bc173f9cecf44fcf15cfce68729c7f85445a75d8555258e4b0b790909dad65';x=json.loads(source.read_bytes());old=dict(x['inputs_sha256']);new={k:sha(ROOT/k) for k in old};diff={k for k in old if old[k]!=new[k]};allowed={'VERSION','START.html','scripts/fact_coverage.py','scripts/bgref.py','scripts/mcp_server.py','scripts/beron_coverage.py'};assert diff<=allowed,(diff,allowed)
 x['status']='Exact immutable v0.20 Python backend result rows re-used for feature-only DOM/browser comparison; only permitted release-interface hashes refreshed. Not new independent retrieval evidence.';x['inputs_sha256']=new;x['immutable_v200_backends_sha256']=sha(source);x['allowed_input_changes']={k:[old[k],new[k]]for k in sorted(diff)};a.replay.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
 subprocess.run([sys.executable,'-B',str(ROOT/'tests/evaluate_v170_browser_ranking.py'),'--browser',a.browser,'--input-report',str(a.replay.resolve()),'--output',str(a.output.resolve())],cwd=ROOT,check=True)
if __name__=='__main__':main()
