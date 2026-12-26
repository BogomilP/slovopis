"""Offline, read-only Bulgarian valency frames from the licensed CLaDA BVFL snapshot."""
from collections import defaultdict
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import re
import unicodedata

DATA = Path(__file__).resolve().parents[1] / 'data' / 'supplements' / 'bvfl' / 'frames.json.gz'
ROW_COUNT = 9574
DERIVED_JSON_BYTES = 8380313
DERIVED_JSON_SHA256 = "6af7581b3b2393aca762d5c1ba2680058afcfef6a3eabdb7377be4af1e7b08d5"
MAX_DATA_BYTES = 64 * 1024 * 1024
ARCHIVE_SHA256 = '607ebe2b8e630d4a87be34da92e94bd82552ca53a60479fa38458809a0771ec7'
SOURCE_URL = 'https://clada.iict.bas.bg/LanguageResourcesBG/BVFL/ValencyLexicon-BG-ver1.0.zip'
NOTICE = ('Only descriptive evidence in this pinned resource is listed, not an official БЕРОН rule. '
          'Frames combine surface syntactic structure and ontology labels; they are not sentence attestations or usage-frequency counts. '
          'Multiple rows can reflect senses, frame variants, or duplicates; they do not prove obligatoriness or license an automatic correction. '
          'The preposition filter checks explicit labels in the main frame (including nested subframes), not frames embedded in the definition. '
          'Absence or an empty definition does not imply ungrammaticality. Human interpretation is required.')
SENSE_KEY = re.compile(r'[^%\s]+%[1-5]:[0-9]{2}:[0-9]{2}:[^:\s]*:[^:\s]*\Z')
FORBIDDEN_CATEGORIES = {'Cc', 'Cf', 'Cs', 'Zl', 'Zp'}


def key(s):
    return ' '.join(unicodedata.normalize('NFC', s).casefold().split())


def valid_text(value, name, maximum=256):
    if (not isinstance(value, str) or not value.strip() or len(value) > maximum or
            any(unicodedata.category(c) in FORBIDDEN_CATEGORIES for c in value)):
        raise ValueError(f'{name} must be a nonempty single-line string of at most {maximum} code points without control characters')
    return value


def aliases(lemma):
    match = re.fullmatch(r'(.+) \((се|си)\)', lemma)
    return (match[1], match[1] + ' ' + match[2]) if match else ()


def supports_prep(labels, query):
    if query is None:
        return True
    return any(query == key(label) or ('/' in label and query in {key(x) for x in label.split('/') if x.strip()})
               for label in labels)


@lru_cache(maxsize=1)
def _load():
    # Fixed local install path only; no caller-provided file path or archive parse.
    with gzip.open(DATA, 'rb') as f:
        raw = f.read(MAX_DATA_BYTES + 1)
    if len(raw) != DERIVED_JSON_BYTES or hashlib.sha256(raw).hexdigest() != DERIVED_JSON_SHA256:
        raise ValueError('BVFL local data differs from the reviewed stable snapshot')
    bundle = json.loads(raw)
    if not isinstance(bundle, dict) or set(bundle) != {'source', 'stats', 'rows'}:
        raise ValueError('Unexpected BVFL local data layout')
    source, rows = bundle['source'], bundle['rows']
    if (not isinstance(source, dict) or source.get('archive_sha256') != ARCHIVE_SHA256
            or source.get('archive_url') != SOURCE_URL or source.get('license') != 'CC BY 3.0'
            or not isinstance(bundle['stats'], dict) or not isinstance(rows, list) or len(rows) != ROW_COUNT):
        raise ValueError('Unexpected BVFL source snapshot or row count')
    exact, alias, wordnet = defaultdict(list), defaultdict(list), defaultdict(list)
    for i, row in enumerate(rows, 1):
        if (not isinstance(row, dict) or row.get('row_position') != i or
                row.get('row_id') != f'bvfl-2020:{i:05d}' or not isinstance(row.get('lemma'), str) or
                not isinstance(row.get('wordnet_sense_keys'), list) or
                not all(isinstance(x, str) for x in row['wordnet_sense_keys']) or
                not isinstance(row.get('explicit_preposition_labels'), list) or
                not all(isinstance(x, str) for x in row['explicit_preposition_labels']) or
                not isinstance(row.get('frame_tree'), dict) or
                not (row.get('definition') is None or isinstance(row['definition'], str))):
            raise ValueError('Unexpected BVFL row layout or ordinal')
        lemma = row['lemma']
        exact[key(lemma)].append(i)
        for expanded in aliases(lemma):
            alias[key(expanded)].append(i)
        for sense in row['wordnet_sense_keys']:
            wordnet[sense].append(i)
    return source, rows, exact, alias, wordnet


def lookup(query, preposition=None, definition_contains=None, offset=0, limit=12):
    """Exact lemma, explicitly optional reflexive alias, or exact PWN key lookup."""
    valid_text(query, 'query')
    if type(offset) is not int or not 0 <= offset <= 10000 or type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError('offset must be 0–10000; limit 1–100')
    prep = key(valid_text(preposition, 'preposition')) if preposition is not None else None
    contains = key(valid_text(definition_contains, 'definition filter')) if definition_contains is not None else None
    source, rows, exact, alias, wordnet = _load()
    q = query.strip()
    if q in wordnet or SENSE_KEY.fullmatch(q):
        candidates = list(dict.fromkeys(wordnet.get(q, [])))
        mode = 'wordnet_key'
        match_by = {n: 'exact_source_wordnet_key' for n in candidates}
    else:
        q = key(query)
        exacts, aliased = exact.get(q, []), alias.get(q, [])
        candidates = list(dict.fromkeys(exacts + aliased))
        mode = 'lemma'
        match_by = {n: 'exact_source_lemma' if n in exacts else 'explicit_optional_reflexive_alias' for n in candidates}
    chosen = [n for n in candidates if supports_prep(rows[n-1]['explicit_preposition_labels'], prep)
              and (contains is None or contains in key(rows[n-1]['definition'] or ''))]
    page = [{**rows[n-1], 'match': match_by[n]} for n in chosen[offset:offset+limit]]
    return {'source': source, 'source_url': SOURCE_URL,
            'status': 'found' if chosen else ('no_matching_frames' if candidates else 'not_found'),
            'query': {'mode': mode, 'value': query.strip() if mode == 'wordnet_key' else query,
                      'preposition': preposition, 'definition_contains': definition_contains},
            'candidate_rows': len(candidates), 'matched_rows': len(chosen),
            'matching_source_lemmas': sorted({rows[n-1]['lemma'] for n in chosen}),
            'multiple_matching_rows': len(chosen) > 1,
            'offset': offset, 'limit': limit, 'returned': len(page),
            'next_offset': offset + len(page) if offset + len(page) < len(chosen) else None,
            'rows': page, 'interpretation': NOTICE}
