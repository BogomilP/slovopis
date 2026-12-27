"""Exact prior epoch for historical tests rather than silently accepting changed prefixes."""
from pathlib import Path
import json,sys,hashlib
R=Path(__file__).resolve().parents[1]/'references'
sys.path.insert(0,str(R.parent/'scripts'))
from beron_coverage import reconstruct_v160_corpus,restore_v211_previous_cards
def historical_v200():
    raw=(R/'editorial-cards.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='21dc0b8e02818ecfbb347f20b6202251c27da64bbbcf8e2de236b24eac5ef7f8'
    rows=restore_v211_previous_cards(json.loads(raw),R)
    assert hashlib.sha256((json.dumps(rows,ensure_ascii=False,indent=2)+'\n').encode()).hexdigest()=='c2657809d9dd0094ced11a956a252d87fb835506c7e9f4a2ef544d45e1d6f760'
    return rows
def historical_v170():
    rows=historical_v200()[:614]
    assert hashlib.sha256((json.dumps(rows,ensure_ascii=False,indent=2)+'\n').encode()).hexdigest()=='48614ed11835f14fa7d323abbdde1da7845a54b3a17ff209c4de158d5c741883'
    return rows
def historical_v160():
    return reconstruct_v160_corpus(historical_v170(),R)
def canonical_v160():
    return (json.dumps(historical_v160(),ensure_ascii=False,indent=2)+'\n').encode()
