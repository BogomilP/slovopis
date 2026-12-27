"""Compare complete offline knowledge API responses with immutable v0.20.
No ranking, optional model, private imports, or network. Result retains hashes,
not source excerpts or complete response payloads.
"""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE='8c2a291a04136586d6525e871515695a96e4eee1'
CASES=[('beron-coverage',None,'bg_beron_coverage')]
CASES += [('coverage',q,'bg_coverage')for q in ('','grammar','orthography','punctuation','usage','formatting','compounds','names','capitalization','2647','https://beron.mon.bg/rechnik/2647','zzqx_no_topic')]
CASES += [('fact-coverage',q,'bg_fact_coverage')for q in ('','themes','inventory','navigation','closure','authority','morphology','syntax','gaps','status:source_checked_gap','status:related_only','status:uncertain','status:explicit_selected_fact','status:external_dataset_missing','scope:grammar','scope:punctuation','scope:usage','official-event-names','cap-v070-ordinal-form-of-name','simple-and-embedded-punctuation.03','https://ibl.bas.bg/ezikovispravki/vaprosi/obshchi-pravila-v-slozhnoto-izrechenie-10/2461','zzqx_no_topic')]
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
class Client:
 def __init__(self,r):
  self.p=subprocess.Popen([sys.executable,'-B',str(r/'scripts/mcp_server.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE);self.i=0
  self.call('initialize',{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'compatibility','version':'1'}})
  self.p.stdin.write(b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n');self.p.stdin.flush()
 def call(self,method,params):
  self.i+=1;self.p.stdin.write((json.dumps({'jsonrpc':'2.0','id':self.i,'method':method,'params':params},ensure_ascii=False)+'\n').encode());self.p.stdin.flush();return json.loads(self.p.stdout.readline())
 def close(self):self.p.stdin.close();self.p.wait(5)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--previous',type=Path,required=True);ap.add_argument('--out',type=Path,default=ROOT/'tests/V210-PATTERNS-KNOWLEDGE-PARITY.json');a=ap.parse_args()
 old=a.previous.resolve();revision=subprocess.check_output(['git','-C',str(old),'rev-parse','HEAD'],text=True).strip()
 if revision!=BASE or subprocess.check_output(['git','-C',str(old),'status','--porcelain'],text=True).strip():raise ValueError('Previous checkout must be clean immutable v0.20')
 if (ROOT/'VERSION').read_text().strip()!='0.21.0':raise ValueError('Expected v0.21 feature edition')
 rows=[];roots=[old,ROOT]
 for mode,q,tool in CASES:
  replies=[subprocess.check_output([sys.executable,'-B',str(r/'scripts/bgref.py'),mode]+([q]if q is not None else []))for r in roots]
  assert replies[0]==replies[1],(mode,q)
  rows.append({'mode':mode,'query':q,'tool':tool,'cli_exact_bytes':True,'cli_sha256':sha(replies[0]),'mcp':[]})
 clients=[Client(r) for r in roots]
 try:
  for row in rows:
   for offset in (0,5):
    args={'limit':4,'offset':offset}
    if row['query'] is not None:args['query']=row['query']
    left,right=[c.call('tools/call',{'name':row['tool'],'arguments':args})for c in clients]
    assert left==right,(row['tool'],row['query'],offset)
    row['mcp'].append({'offset':offset,'limit':4,'complete_jsonrpc_response_equal':True,'canonical_json_sha256':sha(canonical(left))})
 finally:
  for c in clients:c.close()
 result={'schema_version':1,'kind':'feature_only_knowledge_compatibility','base_edition':'0.20.0','base_revision':revision,'feature_release':'0.21.0','knowledge_edition':'0.20.0','knowledge_scope_sha256':sha((ROOT/'references/KNOWLEDGE-EDITION.json').read_bytes()),'method':'Compare unmodified full CLI stdout bytes and full parsed JSON-RPC response objects; MCP hashes use sorted-key compact canonical UTF-8 JSON. Includes same request IDs, metadata, items and pagination. No ranked search or model invocation.','counts':{'cli_exact':len(rows),'mcp_exact':sum(len(r['mcp'])for r in rows)},'cases':rows,'limitations':'Selected exhaustive coverage selector families and representative exact, unknown and scope queries. Not all possible query strings or linguistic correctness.'}
 a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result['counts']),sha(a.out.read_bytes()))
if __name__=='__main__':main()
