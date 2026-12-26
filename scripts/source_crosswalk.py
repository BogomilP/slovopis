"""Selective exact-source navigation: verified original-note mappings, not official text.

Only exact numeric ID or exact official HTTPS rule-page URL selects a bridge.
Never search these metadata notes as if they were language rules.
"""
import re

URL_PREFIX='https://beron.mon.bg/rechnik/'
STATUSES={'related','partial','new_note'}
EXACT=re.compile(r'(?:https://beron\.mon\.bg/rechnik/)?([1-9][0-9]{0,7})\Z')
TEXT_FIELDS=('topic_bg','scope_note_bg','checked_date','authority')

def _checked(row,key,card_ids,groups):
    if not isinstance(row,dict) or not re.fullmatch(r'[1-9][0-9]{0,7}',key):
        raise ValueError('Malformed source crosswalk entry.')
    if (type(row.get('source_id')) is not int or str(row['source_id'])!=key
        or row.get('source_url')!=URL_PREFIX+key or row.get('status') not in STATUSES
        or row.get('group') not in groups):
        raise ValueError('Invalid source crosswalk locator or scope.')
    ids=row.get('card_ids')
    if (not isinstance(ids,list) or not 1<=len(ids)<=25 or any(not isinstance(i,str) for i in ids)
        or len(set(ids))!=len(ids) or not set(ids)<=card_ids):
        raise ValueError('Source crosswalk points to unknown or repeated local notes.')
    if any(not isinstance(row.get(f),str) or not row[f].strip() or len(row[f])>2000 for f in TEXT_FIELDS):
        raise ValueError('Missing source crosswalk evidence metadata.')
    return row

def compile_crosswalk(record,cards,groups):
    """Validate the independently authored canonical bridge data for browser/CLI registry."""
    if not isinstance(record,dict) or record.get('schema_version')!=1:
        raise ValueError('Unsupported source crosswalk schema.')
    rows=record.get('rows');out={}
    if not isinstance(rows,list) or not 1<=len(rows)<=500:
        raise ValueError('Invalid source crosswalk rows.')
    for r in rows:
        key=str(r.get('source_id')) if isinstance(r,dict) else ''
        if key in out: raise ValueError('Repeated source crosswalk locator.')
        out[key]=_checked(r,key,set(cards),groups)
    return out

def lookup(registry,query):
    """Exact bridge lookup only; no approximate or group matching, no network."""
    match=EXACT.fullmatch(str(query).strip().rstrip('/'))
    if not match:return None
    key=match.group(1);m=registry.get('source_crosswalk',{})
    if not isinstance(m,dict):raise ValueError('Malformed local source crosswalk.')
    if key not in m:return None
    groups=registry['groups'];ids={i for g in groups.values() for i in g['card_ids']}
    return _checked(m[key],key,ids,groups)
