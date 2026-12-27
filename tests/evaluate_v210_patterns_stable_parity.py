"""Frozen v0.20 behavior replay across additive verb-pattern-only release; not generalization."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1]
BASE_COMMIT='8c2a291a04136586d6525e871515695a96e4eee1'
FIXTURE='tests/V200-BROWSER-BACKEND-CASES.json'
OLD_REPORT='tests/V200-RETRIEVAL-RESULT.json'
KEYS=('classic_cases','unscoped_cases','scoped_cases','scoped_classic_cases','technical_cases')
MODES=('classic','fielded','fused')
# CLI/MCP are the allowed additive interfaces; all preexisting rank, scope, source and lexical input bytes must be identical.
ALLOWED_INPUT_EDITS={'scripts/bgref.py','scripts/mcp_server.py'}
PREFIXES=('references/','data/','scripts/','configs/','assets/')
VERSION_ONLY={'data/manifest.json':(b'"version": "0.20.0"',b'"version": "0.21.0"'),'data/stats.js':(b'"version":"0.20.0"',b'"version":"0.21.0"')}
NONRANK_MUTABLE={'scripts/beron_coverage.py','scripts/fact_coverage.py','references/BUILD.md','references/INTEGRATION.md','references/QUALITY-ROADMAP.md','references/SEMANTIC-PACK.md','references/SOURCES.md'}
def version_metadata(base):
 out={}
 for f,(a,b) in VERSION_ONLY.items():
  old=(base/f).read_bytes();new=(ROOT/f).read_bytes();assert old.count(a)==1 and old.replace(a,b)==new,(f,'non-version metadata changed');out[f]={'baseline':sha(base/f),'candidate':sha(ROOT/f)}
 return out
ENV={**os.environ,'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','MKL_NUM_THREADS':'2','NUMEXPR_NUM_THREADS':'2','TOKENIZERS_PARALLELISM':'false','PYTHONDONTWRITEBYTECODE':'1'}
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
def tree(root):return subprocess.check_output(['git','-C',str(root),'ls-files','-z'],text=True).split('\0')[:-1]
def current_commit(root):return subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
def inputs(base):
 assert current_commit(base)==BASE_COMMIT
 return {f:sha(base/f) for f in tree(base) if f.startswith(PREFIXES) and f not in ALLOWED_INPUT_EDITS|set(VERSION_ONLY)|NONRANK_MUTABLE}
def cases(base):
 data=load(base/FIXTURE);q={}
 for key in KEYS:
  for row in data[key]:
   pair=(row['query'],row.get('scope'));q.setdefault(pair,[]);q[pair].append(key)
 result=[{'query':k[0],'scope':k[1],'origins':sorted(set(v))} for k,v in q.items()]
 assert len(result)==652 and len({(r['query'],r['scope'])for r in result})==652
 return result

def freeze(base,pack,dest):
 assert current_commit(base)==BASE_COMMIT
 tracked=inputs(base);assert all((ROOT/f).is_file() and sha(ROOT/f)==v for f,v in tracked.items()),'Old source/rank/lexical inputs changed'
 declared=load(base/OLD_REPORT)['model_files_sha256'];assert all(sha(pack/f)==h for f,h in declared.items())
 assert (base/'VERSION').read_text().strip()=='0.20.0'
 record={'schema_version':1,'baseline_commit':BASE_COMMIT,'baseline_edition':'0.20.0','candidate_edition':(ROOT/'VERSION').read_text().strip(),'script_sha256':sha(__file__),'historical_fixture_sha256':sha(base/FIXTURE),'historical_retrieval_report_sha256':sha(base/OLD_REPORT),'unchanged_input_hashes':tracked,'version_metadata_hashes':version_metadata(base),'nonranking_mutable_files_excluded':sorted(NONRANK_MUTABLE),'interface_hashes':{f:{'baseline':sha(base/f),'candidate':sha(ROOT/f)} for f in sorted(ALLOWED_INPUT_EDITS)},'pack_sha256':declared,'query_scope_cases':cases(base),'modes':list(MODES),'method':'Same 652 unique historical query/scope pairs, all 3 raw modes, complete response object equality; sequential local CPU two-thread encoder using same v0.20 pack, no vectors rebuilt. This is regression parity, not independent retrieval accuracy or generalization.'}
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(canonical(record)+b'\n');print('FROZEN',len(record['query_scope_cases']),'query/scope pairs',len(tracked),'unchanged tracked inputs',sha(dest),flush=True)

def worker(root,pack,freeze_path):
 sys.path.insert(0,str(root/'scripts'));import intent,semantic_intent
 rows=load(freeze_path)['query_scope_cases'];semantic_intent._load(str(pack));
 for i,row in enumerate(rows):
  q,s=row['query'],row['scope'];result={m:semantic_intent.ask(q,str(pack),scope=s) if m=='fused' else intent.ask(q,scope=s,ranking=m) for m in MODES}
  for r in result.values():
   a=r['assessment'];assert a['requires_context_verification'] and not a['automatic_edit_authorized'] and not a['normative_correctness_assessed']
  sys.stdout.buffer.write(canonical({'index':i,'result':result})+b'\n')
  if (i+1)%100==0:print(root.name,i+1,'of',len(rows),file=sys.stderr,flush=True)
 sys.stdout.flush()

def schemas(root):
 p=subprocess.Popen([sys.executable,'-B',str(root/'scripts/mcp_server.py')],cwd=root,env=ENV,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 try:
  def ask(i,method,params):
   p.stdin.write(canonical({'jsonrpc':'2.0','id':i,'method':method,'params':params})+b'\n');p.stdin.flush();r=json.loads(p.stdout.readline());assert r['id']==i and 'result' in r;return r['result']
  ask(1,'initialize',{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'stable-parity','version':'1'}});p.stdin.write(canonical({'jsonrpc':'2.0','method':'notifications/initialized'})+b'\n');p.stdin.flush();return ask(2,'tools/list',{})['tools']
 finally:
  p.stdin.close();p.wait(timeout=15);p.stdout.close();p.stderr.close()

def replay(base,pack,freeze_path,out):
 f=load(freeze_path);assert f['baseline_commit']==BASE_COMMIT and current_commit(base)==BASE_COMMIT and f['script_sha256']==sha(__file__) and f['historical_fixture_sha256']==sha(base/FIXTURE) and f['historical_retrieval_report_sha256']==sha(base/OLD_REPORT);assert f['version_metadata_hashes']==version_metadata(base);assert f['query_scope_cases']==cases(base) and f['unchanged_input_hashes']==inputs(base)
 assert all(sha(ROOT/n)==h for n,h in f['unchanged_input_hashes'].items());assert all(sha(base/n)==v['baseline'] and sha(ROOT/n)==v['candidate'] for n,v in f['interface_hashes'].items());assert all(sha(pack/n)==h for n,h in f['pack_sha256'].items())
 old=schemas(base);new=schemas(ROOT);old_names=[v['name'] for v in old];new_names=[v['name'] for v in new];extra=[v for v in new if v['name']not in old_names];assert len(extra)==1 and extra[0]['name']=='bg_verb_pattern' and [v for v in new if v['name']in old_names]==old;assert extra[0]['annotations']['readOnlyHint'] and not extra[0]['annotations']['openWorldHint'];print('MCP schemas exact',len(old),'unchanged +',extra[0]['name'],flush=True)
 counts={m:0 for m in MODES};digests={m:hashlib.sha256() for m in MODES};start=time.monotonic();
 with tempfile.TemporaryFile() as spool:
  cmd=lambda root:[sys.executable,'-B',str(Path(__file__).resolve()),'--worker',str(root),'--pack',str(pack),'--freeze',str(freeze_path)]
  # Sequential processes keep one two-thread ONNX session and one model pack in use at a time.
  subprocess.run(cmd(base),cwd=base,env=ENV,stdout=spool,check=True);spool.seek(0)
  p=subprocess.Popen(cmd(ROOT),cwd=ROOT,env=ENV,stdout=subprocess.PIPE)
  try:
   for idx,case in enumerate(f['query_scope_cases']):
    prior=json.loads(spool.readline());current=json.loads(p.stdout.readline());assert prior['index']==current['index']==idx
    for m in MODES:
     a,b=prior['result'][m],current['result'][m];assert a==b,(idx,m,case['query'],case['scope'],'complete result object differs');counts[m]+=1;digests[m].update(canonical(b)+b'\n')
   assert not spool.read(1) and not p.stdout.read(1);assert p.wait(timeout=30)==0
  finally:
   if p.poll() is None:p.kill();p.wait()
   p.stdout.close()
 assert counts==dict.fromkeys(MODES,652);assert all(sha(ROOT/fn)==h for fn,h in f['unchanged_input_hashes'].items()) and all(sha(pack/fn)==h for fn,h in f['pack_sha256'].items())
 report={'status':'exact repeated stable v0.20 response-object parity; not a new held-out or accuracy claim','freeze_sha256':sha(freeze_path),'script_sha256':sha(__file__),'baseline_commit':BASE_COMMIT,'historical_fixture_sha256':f['historical_fixture_sha256'],'query_scope_pairs':652,'unscoped_pairs':sum(x['scope'] is None for x in f['query_scope_cases']),'scoped_pairs':sum(x['scope'] is not None for x in f['query_scope_cases']),'mode_exact_object_matches':counts,'total_exact_matches':sum(counts.values()),'full_response_sequence_sha256':{m:h.hexdigest() for m,h in digests.items()},'unchanged_input_hashes':f['unchanged_input_hashes'],'interface_hashes':f['interface_hashes'],'version_metadata_hashes':f['version_metadata_hashes'],'nonranking_mutable_files_excluded':f['nonranking_mutable_files_excluded'],'pack_sha256':f['pack_sha256'],'old_mcp_schema_count':len(old),'new_mcp_schema_count':len(new),'old_mcp_schemas_equal':True,'old_mcp_schemas_sha256':hashlib.sha256(canonical(old)).hexdigest(),'new_sole_tool':extra[0]['name'],'no_edit_no_verdict_context_gates_preserved':True,'new_vectors_built':False,'elapsed_seconds':round(time.monotonic()-start,3)};out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(canonical(report)+b'\n');print('PASS',counts,sha(out),flush=True)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--baseline-root',type=Path);p.add_argument('--pack',type=Path,required=True);p.add_argument('--freeze',type=Path,required=True);p.add_argument('--output',type=Path);p.add_argument('--prepare',action='store_true');p.add_argument('--worker',type=Path);a=p.parse_args();pack=a.pack.resolve();f=a.freeze.resolve()
 if a.worker:worker(a.worker.resolve(),pack,f)
 elif a.prepare:freeze(a.baseline_root.resolve(),pack,f)
 else:replay(a.baseline_root.resolve(),pack,f,a.output.resolve())
if __name__=='__main__':main()
