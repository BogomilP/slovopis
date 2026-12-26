"""Reproducibly build the local fielded search index from original notes only."""
from pathlib import Path
from collections import Counter
import hashlib,json,math,sys,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from intent import words

INPUTS=('references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','data/intent.js')
FIELDS=('title','en','cue','body','example')
def build(root=ROOT,out=None):
 root=Path(root);out=Path(out) if out is not None else root/'data/field-intent.js'
 digest={n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in INPUTS}
 cards=json.loads((root/INPUTS[0]).read_text(encoding='utf-8'));topics=json.loads((root/INPUTS[1]).read_text(encoding='utf-8'));aliases=json.loads((root/INPUTS[2]).read_text(encoding='utf-8'))
 legacy=(root/INPUTS[3]).read_text(encoding='utf-8').strip()
 prefix='BGLOAD("intent",'
 if not legacy.startswith(prefix) or not legacy.endswith(');'):raise ValueError('Malformed legacy intent index')
 old=json.loads(legacy[len(prefix):-2]);stop=set(old['stop'])
 docs=[];df=Counter();tot=Counter()
 for i,c in enumerate(cards+topics):
  iscard=i<len(cards);lid=c['id'] if iscard else 'map-'+str(i-len(cards)+1).zfill(2)
  text={'title':c['title'],'en':c.get('en',''),'cue':' '.join(dict.fromkeys(words(c.get('tags','')+' '+aliases.get(lid,'')))),'body':c.get('body',c.get('detail','')),'example':c.get('example','')}
  fields={};lengths={};terms=set()
  for f in FIELDS:
   bag=Counter(t for t in words(text[f]) if t not in stop)
   fields[f]=dict(sorted(bag.items()));lengths[f]=sum(bag.values());tot[f]+=lengths[f];terms.update(bag)
  df.update(terms);docs.append({'id':lid,'kind':'card' if iscard else 'topic','fields':fields,'lengths':lengths})
 if [(d['id'],d['kind']) for d in docs]!=[(d['id'],d['kind']) for d in old['documents']]:raise ValueError('Legacy and fielded document identities differ')
 n=len(docs)
 obj={'schema_version':1,'input_sha256':digest,'vocabulary':{t:math.log(1+(n-df[t]+.5)/(df[t]+.5)) for t in sorted(df)},'means':{f:tot[f]/n or 1. for f in FIELDS},'documents':docs}
 out.write_text('BGLOAD("field-intent",'+json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)+');\n',encoding='utf-8')
 return obj
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);a=p.parse_args();d=build(ROOT,a.output);print(len(d['documents']),'documents,',len(d['vocabulary']),'terms')
