"""Optional, local-only multilingual E5 retrieval for Slovopis.

Nothing here downloads models, executes model-provided Python, or handles private
documents. The caller supplies an explicit trusted local model pack directory.
"""
from pathlib import Path
import hashlib, json, os, re, math
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[1]
MODEL="model_quint8_avx2.onnx"
TOKENIZER="tokenizer.json"
MODEL_SHA="7486bedf9a52c6bab73586272c5bdc866ac077a77d6aac4ff1d8f3bdb02c7610"
TOKENIZER_SHA="cd98e5698b201ba914efb8c18b6709fa8735ab71dcad8d2b431e52e8bf68d932"
SIZES={MODEL:118388296,TOKENIZER:17082800}
REV="953f3cbda2dea51e7e2845d697366e0f65925958"
MODEL_ID="deepfile/multilingual-e5-small-onnx-qint8"
ORIGINAL_REV="614241f622f53c4eeff9890bdc4f31cfecc418b3"
CORPUS=("references/editorial-cards.json","references/TOPICS.json","references/intent-aliases.json")
DIM=384
SCHEMA=1
MAX_TOKENS=256
MAX_QUERY_CHARS=2048
MANIFEST="pack.json"
VECTORS="passages.npy"
MODEL_URL="https://huggingface.co/"+MODEL_ID+"/tree/"+REV

def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def local_dir(path):
 raw=str(path)
 if raw.startswith(('\\\\','//')):raise ValueError('Network shares are not local semantic pack paths.')
 p=Path(path).expanduser()
 if not p.is_absolute() or not p.is_dir():
  raise ValueError("Semantic pack requires an explicit absolute local directory.")
 return p.resolve()

def check_file(folder,name,digest,size=None):
 p=folder/name
 if not p.is_file() or p.is_symlink() or p.resolve().parent!=folder:
  raise ValueError("Missing or nonlocal semantic pack file: "+name)
 if size is not None and p.stat().st_size!=size:
  raise ValueError("Size mismatch: "+name)
 if sha(p)!=digest:raise ValueError("SHA-256 mismatch: "+name)
 return p

def corpus(root=ROOT):
 cards=json.loads((root/CORPUS[0]).read_text(encoding="utf-8"))
 topics=json.loads((root/CORPUS[1]).read_text(encoding="utf-8"))
 aliases=json.loads((root/CORPUS[2]).read_text(encoding="utf-8"))
 docs=[];views=[]
 for c in cards:
  cid=c["id"]
  docs.append(dict(kind="card",id=cid,title=c["title"],body=c["body"],example=c["example"],url=c["url"],supporting_urls=c.get("supporting_urls",[]),group=c["group"],authority=c.get("authority","Original source-linked guidance; not the official text."),caveat="Original descriptive linguistic guidance; not a normative rule or grammaticality verdict." if "descriptive" in c.get("authority","").lower() else "Original guidance, not the complete official text."))
  topic=" • ".join(str(c.get(k,"")) for k in ("title","en","group") if c.get(k))
  cues=" ".join([topic,str(c.get("tags","")),str(aliases.get(cid,""))])
  views.append((cues," ".join((topic,c["body"],"Example / Пример: "+c["example"]))))
 for i,t in enumerate(topics,1):
  cid="map-"+str(i).zfill(2)
  docs.append(dict(kind="topic",id=cid,title=t["title"],body=t["detail"],coverage=t["coverage"],url=t["url"],caveat="Coverage map only; check whether local notes exist."))
  views.append((t["title"]+" "+str(aliases.get(cid,"")),t["title"]+" "+t["detail"]))
 if len({d["id"] for d in docs})!=len(docs):raise ValueError("Duplicate editorial IDs")
 return docs,views

class Encoder:
 def __init__(self,pack):
  import numpy as np
  import onnxruntime as ort
  from tokenizers import Tokenizer
  self.np=np
  # The graph and tokenizer are pinned to known bytes, not arbitrary supplied files.
  model=check_file(pack,MODEL,MODEL_SHA,SIZES[MODEL]);tokenizer=check_file(pack,TOKENIZER,TOKENIZER_SHA,SIZES[TOKENIZER])
  if hasattr(ort,"disable_telemetry_events"):ort.disable_telemetry_events()
  # Local file APIs only; no model-provided Python or HF hub calls.
  self.tok=Tokenizer.from_file(str(tokenizer))
  self.tok.enable_truncation(max_length=MAX_TOKENS)
  pad=self.tok.token_to_id("<pad>")
  if pad is None:raise ValueError("Tokenizer has no required pad token")
  self.tok.enable_padding(pad_id=pad,pad_token="<pad>")
  opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
  opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
  opts.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
  self.session=ort.InferenceSession(str(model),providers=["CPUExecutionProvider"],sess_options=opts)
  self.inputs={i.name for i in self.session.get_inputs()}
  if not {"input_ids","attention_mask"}<=self.inputs or not self.inputs<={"input_ids","attention_mask","token_type_ids"}:raise ValueError("Unexpected ONNX model inputs")
  self.output_name=self.session.get_outputs()[0].name

 def encode(self,texts,prefix):
  if prefix not in ("query: ","passage: "):raise ValueError("Unsupported embedding prefix")
  np=self.np
  if not texts:return np.empty((0,DIM),dtype=np.float32)
  enc=self.tok.encode_batch([prefix+t for t in texts])
  inputs={"input_ids":np.asarray([x.ids for x in enc],dtype=np.int64),"attention_mask":np.asarray([x.attention_mask for x in enc],dtype=np.int64)}
  if "token_type_ids" in self.inputs:inputs["token_type_ids"]=np.asarray([x.type_ids for x in enc],dtype=np.int64)
  hidden=self.session.run([self.output_name],inputs)[0]
  if hidden.ndim!=3 or hidden.shape[2]!=DIM or hidden.shape[:2]!=inputs["attention_mask"].shape:raise ValueError("Unexpected model output / hidden-state shape")
  mask=inputs["attention_mask"].astype(np.float32)[...,None]
  pooled=(hidden*mask).sum(axis=1)/np.maximum(mask.sum(axis=1),1)
  n=np.linalg.norm(pooled,axis=1,keepdims=True)
  if not np.all(np.isfinite(pooled)) or np.any(n<=1e-12):raise ValueError("Invalid embedding")
  return np.asarray(pooled/n,dtype=np.float32)

@lru_cache(maxsize=1)
def _load(pack):
 import numpy as np
 pack=local_dir(pack)
 manifest=pack/MANIFEST
 if not manifest.is_file() or manifest.is_symlink() or manifest.stat().st_size>100_000:raise ValueError("Missing/invalid pack manifest")
 m=json.loads(manifest.read_text(encoding="utf-8"))
 if m.get("schema")!=SCHEMA or m.get("model_revision")!=REV or m.get("model_sha256")!=MODEL_SHA or m.get("tokenizer_sha256")!=TOKENIZER_SHA or m.get("maximum_tokens")!=MAX_TOKENS:raise ValueError("Wrong semantic pack model/schema")
 hashes={name:sha(ROOT/name) for name in CORPUS}
 if m.get("corpus_sha256")!=hashes:raise ValueError("Semantic pack references different canonical editorial files; rebuild vectors")
 docs,views=corpus()
 if m.get("doc_ids")!=[d["id"] for d in docs]:raise ValueError("Pack document mismatch")
 # NPY is numeric only, no pickle, constrained to exact expected dimensions and size.
 size=m.get("vectors_bytes")
 if not isinstance(size,int) or not len(docs)*2*DIM*4<=size<=len(docs)*2*DIM*4+1024:raise ValueError("Invalid vectors size")
 vf=check_file(pack,VECTORS,m.get("vectors_sha256"),size)
 # Validate numeric header and exact intended shape before NumPy can allocate.
 with vf.open('rb') as f:
  ver=np.lib.format.read_magic(f)
  if ver==(1,0):shape,fortran,dtype=np.lib.format.read_array_header_1_0(f,max_header_size=1024)
  elif ver==(2,0):shape,fortran,dtype=np.lib.format.read_array_header_2_0(f,max_header_size=1024)
  else:raise ValueError("Unexpected NPY version")
  if shape!=(len(docs),2,DIM) or fortran or dtype!=np.dtype('float32') or f.tell()+len(docs)*2*DIM*4!=size:raise ValueError("Unexpected vector header")
 v=np.load(vf,allow_pickle=False,max_header_size=1024)
 if v.dtype!=np.float32 or v.shape!=(len(docs),2,DIM) or not np.isfinite(v).all() or not np.allclose(np.linalg.norm(v,axis=2),1.,atol=.002):raise ValueError("Invalid passage vectors")
 return Encoder(pack),docs,v

def _fallback(q,limit,reason,scope=None):
 from intent import ask
 ret=ask(q,limit,scope=scope)
 ret["semantic"]={"status":"fallback","reason":reason}
 return ret

def ask(q,pack=None,limit=5,strategy="fused",scope=None,ranking=None):
 """Augment lexical/LSA retrieval using a caller-supplied local pack, or fail closed."""
 from intent import ask as default_ask, legacy_ask, normal, words, _load as lexical_data, assess_query, resolve_scope, with_scope, RANKING_MODES, ranking_metadata
 if not isinstance(q,str):raise ValueError("Query must be text")
 if strategy not in ("fused","supplement"):raise ValueError("Unknown semantic strategy")
 limit=min(25,max(1,int(limit)))
 if ranking is not None:
  if not isinstance(ranking,str) or ranking not in RANKING_MODES:raise ValueError("ranking must be classic or fielded")
  if ranking=="fielded":
   return dict(default_ask(q,limit,scope=scope,ranking="fielded"),semantic={"status":"not_needed","reason":"Explicit fielded lexical ranking; optional local model was not invoked."})
  return dict(ask(q,pack,limit,strategy,scope=scope),ranking=ranking_metadata("classic","classic","explicit_classic"))
 if not pack:return _fallback(q,limit,"No explicit local pack configured.",scope=scope)
 if len(q)>MAX_QUERY_CHARS:return _fallback(q,limit,"Query exceeds bounded semantic input; deterministic search applied.",scope=scope)
 # Preserve exact v0.11 fused and supplement paths. The optional fielded
 # ranker deliberately bypasses model fusion; its experimental model variant
 # did not clear the preregistered independent release gate.
 lexical_ask=legacy_ask if strategy=="fused" else default_ask
 base=lexical_ask(q,limit=max(25,limit),scope=scope)
 scope_meta=base.get('scope')
 if scope_meta and scope_meta['exact_reference_outside_scope']:
  return dict(base,semantic={'status':'not_needed','reason':'Exact reference outside explicitly selected local scope; model was not invoked.'})
 try:
  enc,docs,v=_load(str(local_dir(pack)))
  qv=enc.encode([q],"query: ")[0]
  np=enc.np
  # Pool each of two views independently: compact bilingual cue and explanatory passage.
  s=np.matmul(v,qv)
  sim=(.43*s[:,0]+.57*s[:,1])
  allowed,_=resolve_scope(q,scope,docs)
  eligible=[i for i in range(len(docs)) if allowed is None or docs[i]["id"] in allowed]
  semantic_order=sorted(eligible,key=lambda i:(-float(sim[i]),docs[i]["id"]))
  sr={docs[i]["id"]:r+1 for r,i in enumerate(semantic_order)}
  lx={c["id"]:(i+1,c) for i,c in enumerate(base["results"])}
  topidx=semantic_order[0];top=float(sim[topidx]);gap=top-float(sim[semantic_order[1]])
  cue_rank=int(np.sum(s[eligible,0]>s[topidx,0]))+1
  body_rank=int(np.sum(s[eligible,1]>s[topidx,1]))+1
  # The independent lexical baseline can reject unrelated questions. An unanchored
  # semantic-only result must agree across both views and clear a conservative
  # development threshold. Scores are not calibrated probabilities.
  if not base["results"] and not(top>=.82 and cue_rank<=5 and body_rank<=5):
   return dict(base,semantic={"status":"abstained","top_cosine":round(top,5),"margin":round(gap,5),"model":MODEL_ID,"revision":REV})
  # Exact IDs / explicit official sections cannot be overridden by semantic similarity.
  exact=[c["id"] for c in base["results"] if normal(q)==c["id"] or any(normal(q).rstrip("/")==u.rstrip("/").lower() or (q.strip().isdigit() and u.rstrip("/")=="https://beron.mon.bg/rechnik/"+q.strip()) for u in [c.get("url",""),*c.get("supporting_urls",[])])]
  lrank=[c["id"] for c in base["results"]]
  semids=[docs[i]["id"] for i in semantic_order if float(sim[i])>=max(.76,top-.065)]
  semantic_candidates=[{**docs[i],"semantic_rank":r+1,"semantic_cosine":round(float(sim[i]),5),"confidence":"possible match"} for r,i in enumerate(semantic_order[:limit]) if float(sim[i])>=max(.76,top-.065)]
  if strategy=="supplement":
   return with_scope(dict(base,semantic={"status":"active","strategy":"supplement","model":MODEL_ID,"revision":REV,"url":MODEL_URL,"top_cosine":round(top,5),"margin":round(gap,5),"candidates":semantic_candidates},results=base["results"][:limit],assessment=assess_query(q,base["results"][:limit])),scope_meta)
  # Guarded interleaving protects the lexical baseline. Promote the first vector
  # match only for very strong agreement of both independent textual views.
  # This is deliberately not a replacement for the existing deterministic engine.
  promote=not exact and (not lrank or (cue_rank<=2 and body_rank<=2 and top>=.83 and gap>=.004))
  if exact:
   sequence=exact+lrank+semids[:3]
  elif promote:
   sequence=semids[:1]+lrank[:3]+semids[1:2]+lrank[3:]+semids[2:10]
  else:
   sequence=lrank[:1]+semids[:1]+lrank[1:3]+semids[1:2]+lrank[3:]+semids[2:10]
  byid={d["id"]:i for i,d in enumerate(docs)};out=[]
  for pos,lid in enumerate(dict.fromkeys(sequence),1):
   if lid not in byid:continue
   i=byid[lid];d=docs[i];r,record=lx.get(lid,(None,None));semrank=sr[lid];cos=float(sim[i])
   out.append({**d,"score":round(1./pos,6),"confidence":"strong lexical match" if record and record.get("confidence")=="strong match" and semrank<=5 else "possible match","why":(record.get("why",[]) if record else [])+["local E5 semantic comparison"],"semantic_cosine":round(cos,5),"semantic_rank":semrank,"lexical_rank":r,"lexical_score":record.get("score") if record else None})
  return with_scope({"query":q,"status":"candidates" if out else "no_supported_match","method":"Offline bilingual lexical/LSA retrieval + optional local E5 bilingual cue/passage cosine + guarded rank fusion. Relevance is not a probability or a normative judgment.","results":out[:limit],"assessment":assess_query(q,out[:limit]),"semantic":{"status":"active","model":MODEL_ID,"revision":REV,"url":MODEL_URL,"top_cosine":round(top,5),"margin":round(gap,5),"top_cue_rank":cue_rank,"top_body_rank":body_rank,"semantic_first":promote,"candidates":semantic_candidates}},scope_meta)
 except Exception as e:
  # No hidden recovery download or execution. Bound error to class to avoid exposing paths.
  return _fallback(q,limit,"Local semantic pack unavailable or invalid ("+type(e).__name__+").",scope=scope)

if __name__=="__main__":
 import argparse,sys
 from intent import SCOPE_GROUPS,RANKING_MODES
 if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("query");p.add_argument("--pack",help="absolute local optional semantic pack directory");p.add_argument("--limit",type=int,default=5);p.add_argument("--scope",choices=SCOPE_GROUPS);p.add_argument("--ranking",choices=RANKING_MODES);p.add_argument("--strategy",choices=["fused","supplement"],default="fused")
 a=p.parse_args()
 print(json.dumps(ask(a.query,a.pack,a.limit,a.strategy,scope=a.scope,ranking=a.ranking),ensure_ascii=False,indent=2))
