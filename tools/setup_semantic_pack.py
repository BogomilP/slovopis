"""Explicit, bounded setup download only; normal queries never call this module."""
from pathlib import Path
import argparse,hashlib,os,urllib.request,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from semantic_intent import MODEL_ID,REV,ORIGINAL_REV,MODEL,TOKENIZER,MODEL_SHA,TOKENIZER_SHA,SIZES
BASE="https://huggingface.co/"
CONVERTER=BASE+MODEL_ID+"/resolve/"+REV+"/"
ORIGINAL=BASE+"intfloat/multilingual-e5-small/resolve/"+ORIGINAL_REV+"/"
FILES=(
 (CONVERTER+"onnx/"+MODEL,MODEL,SIZES[MODEL],MODEL_SHA,None),
 (CONVERTER+TOKENIZER,TOKENIZER,SIZES[TOKENIZER],TOKENIZER_SHA,None),
 (CONVERTER+"config.json","converter-config.json",731,"631b8b809d98dd53a39cd203e16dd58e9eba06c78f625995fe3a8f74da35afdb",None),
 (ORIGINAL+"config.json","official-config.json",655,"69137736cab8b8903a07fe8afaafdda25aac55415a12a55d1bffa9f581abf959",None),
 (CONVERTER+"README.md","MODEL-CARD-converter.md",148988,None,"574399edb7bb4bef7fb2d501034f6e7c8bae5ebe"),
 (ORIGINAL+"README.md","MODEL-CARD-original.md",497538,None,"e56327af55e9742caf76bff9ba83b6904cd2003d"),
)
NOTICE="""Slovopis optional multilingual-e5-small model pack
Primary model: intfloat/multilingual-e5-small, revision """+ORIGINAL_REV+"""
https://huggingface.co/intfloat/multilingual-e5-small
Quantized converter: """+MODEL_ID+""", revision """+REV+"""
https://huggingface.co/"""+MODEL_ID+"""
Both upstream model cards declare MIT. Author credit remains with original authors and converter maintainers.
Reference: Wang et al., Multilingual E5 Text Embeddings: A Technical Report, arXiv:2402.05672.
Keep this notice and both unmodified model cards with redistributed model files.
MIT terms: https://opensource.org/license/mit

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the Software), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED AS IS, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
def verified(path,size,digest,blob):
 if not path.is_file() or path.is_symlink() or path.stat().st_size!=size:return False
 h=hashlib.sha256();b=hashlib.sha1(b"blob "+str(size).encode()+b"\0")
 with path.open("rb") as f:
  for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk);b.update(chunk)
 return (digest is None or h.hexdigest()==digest) and (blob is None or b.hexdigest()==blob)
def download(pack):
 if not Path(pack).expanduser().is_absolute():raise ValueError("Provide an absolute explicit pack directory")
 pack=Path(pack).expanduser();pack.mkdir(parents=True,exist_ok=True);pack=pack.resolve()
 for url,n,size,digest,blob in FILES:
  path=pack/n
  if path.exists():
   if not verified(path,size,digest,blob):raise ValueError("Refusing to overwrite existing incorrect file: "+n)
   continue
  tmp=pack/(n+".part")
  if tmp.exists():raise ValueError("Remove incomplete local file after review: "+n)
  try:
   count=0
   with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Slovopis-semantic-pack/0.4"}),timeout=45) as response,tmp.open("xb") as f:
    while True:
     chunk=response.read(1024*1024)
     if not chunk:break
     count+=len(chunk)
     if count>size:raise ValueError("Oversize artifact "+n)
     f.write(chunk)
   if not verified(tmp,size,digest,blob):raise ValueError("Pinned artifact verification failed: "+n)
   os.replace(tmp,path)
  except BaseException:
   tmp.unlink(missing_ok=True)
   raise
 notice=pack/"NOTICE-MODEL.txt"
 if notice.exists() and notice.read_text(encoding="utf-8")!=NOTICE:raise ValueError("Existing notice differs; not overwritten")
 if not notice.exists():notice.write_text(NOTICE,encoding="utf-8")
 print("Verified local model artifacts. Run tools/build_semantic_pack.py to build passage vectors.",file=sys.stderr)
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--pack",required=True);a=p.parse_args();download(a.pack)
