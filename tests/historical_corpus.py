"""Exact prior epoch for historical tests rather than silently accepting changed prefixes."""
from pathlib import Path
import json,sys,hashlib
R=Path(__file__).resolve().parents[1]/'references'
sys.path.insert(0,str(R.parent/'scripts'))
from beron_coverage import reconstruct_v160_corpus
def historical_v170():
    rows=json.loads((R/'editorial-cards.json').read_bytes())[:614]
    assert hashlib.sha256((json.dumps(rows,ensure_ascii=False,indent=2)+'\n').encode()).hexdigest()=='48614ed11835f14fa7d323abbdde1da7845a54b3a17ff209c4de158d5c741883'
    return rows
def historical_v160():
    return reconstruct_v160_corpus(historical_v170(),R)
def canonical_v160():
    return (json.dumps(historical_v160(),ensure_ascii=False,indent=2)+'\n').encode()
