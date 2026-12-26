"""Build offline E5 passage vectors from already verified local model files only."""
from pathlib import Path
import argparse,sys,json,time,os
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from semantic_intent import (Encoder,local_dir,corpus,sha,ROOT,CORPUS,REV,MODEL_SHA,TOKENIZER_SHA,MAX_TOKENS,SCHEMA,VECTORS,MANIFEST,DIM,MODEL_ID,MODEL_URL,ORIGINAL_REV)
def build(pack):
 import numpy as np
 pack=local_dir(pack)
 docs,views=corpus();t=time.perf_counter();enc=Encoder(pack);startup=time.perf_counter()-t
 flat=[v for pair in views for v in pair];chunks=[];t=time.perf_counter()
 for i in range(0,len(flat),16):
  chunks.append(enc.encode(flat[i:i+16],"passage: "))
  if i%128==0:print(f"Encoded {min(i+16,len(flat))}/{len(flat)} passage views",file=sys.stderr,flush=True)
 vectors=np.concatenate(chunks).reshape(len(docs),2,DIM)
 f=pack/VECTORS;tmp=pack/(VECTORS+".tmp")
 with tmp.open("wb") as w:np.save(w,vectors,allow_pickle=False)
 os.replace(tmp,f)
 m={"schema":SCHEMA,"model":MODEL_ID,"model_revision":REV,"original_revision":ORIGINAL_REV,"model_url":MODEL_URL,"license":"MIT","model_sha256":MODEL_SHA,"tokenizer_sha256":TOKENIZER_SHA,"maximum_tokens":MAX_TOKENS,"corpus_sha256":{n:sha(ROOT/n) for n in CORPUS},"doc_ids":[d["id"] for d in docs],"dimensions":DIM,"views":2,"vectors_bytes":f.stat().st_size,"vectors_sha256":sha(f)}
 tmp=pack/(MANIFEST+".tmp");tmp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");os.replace(tmp,pack/MANIFEST)
 print(json.dumps({"documents":len(docs),"views":len(flat),"startup_seconds":round(startup,3),"encode_seconds":round(time.perf_counter()-t,3),"vectors_sha256":m["vectors_sha256"],"vectors_bytes":m["vectors_bytes"]}))
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--pack",required=True);build(p.parse_args().pack)
