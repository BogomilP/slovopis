"""Generate separate local browser data wrappers, never merge different licenses."""
from pathlib import Path
import json,gzip
ROOT=Path(__file__).resolve().parents[1]/'data'/'supplements'
for directory,code,files in [('libreoffice-bg','lo',['bg_BG.dic','bg_BG.aff','th_bg_BG_v2.dat','hyph_bg_BG.dic']),('omw-bg','wn',['lemmas-defs.tab']),('frequency-bg','freq',['bg_50k.txt']),('multext-bg','mul',['wfl-bg.txt.gz']),('apertium-bg','ape',['finite-forms.tsv.gz']),('bulsemcor','bulsemcor',['sense-attestations.tsv.gz']),('iate','iate',['literal-terms-bg-en.jsonl.gz'])]:
 root=ROOT/directory
 data={f:(gzip.open(root/f,'rt',encoding='utf-8').read() if f.endswith('.gz') else (root/f).read_text(encoding='utf-8')) for f in files}
 # Source data stays data: quote all strings, including JS line separators. Each output
 # inherits the license of its one independent input dataset directory.
 out='SUPLOAD('+json.dumps(code)+','+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('\u2028','\\u2028').replace('\u2029','\\u2029')+');\n'
 (root/'browser.js').write_text(out,encoding='utf-8')
# BVFL already uses a canonical structured JSON dataset, not a line table. Its
# source-specific wrapper is byte-identical to tools/build_bvfl.py's output.
p=ROOT/'bvfl';raw=gzip.open(p/'frames.json.gz','rt',encoding='utf-8').read()
(p/'browser.js').write_text('SUPLOAD("bvfl",'+raw.replace('\u2028','\\u2028').replace('\u2029','\\u2029')+');\n',encoding='utf-8',newline='\n')
