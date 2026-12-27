"""Exact prior epoch for historical tests rather than silently accepting changed prefixes."""
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1]/'references'
sys.path.insert(0,str(R.parent/'scripts'))
from beron_coverage import reconstruct_v160_corpus
def historical_v160():
    return reconstruct_v160_corpus(json.loads((R/'editorial-cards.json').read_bytes()),R)
def canonical_v160():
    return (json.dumps(historical_v160(),ensure_ascii=False,indent=2)+'\n').encode()
