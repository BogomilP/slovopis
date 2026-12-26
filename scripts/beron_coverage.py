"""Read and validate a dated aggregate-only БЕРОН citation audit; never make a network request."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
URL = re.compile(r'^https://beron\.mon\.bg/rechnik/([0-9]+)/?(?:#.*)?$')
METRICS = ('navigation_nodes', 'cited_cards_ids', 'cited_cards_or_topics_ids',
           'content_nodes', 'cited_content_ids', 'leaf_nodes', 'cited_leaf_ids')


def reference_ids(rows):
    """Only exact structured rule references; not incidental text or lexical links."""
    out = set()
    for record in rows:
        for url in [record.get('url', '')] + record.get('supporting_urls', []):
            match = URL.fullmatch(url)
            if match:
                out.add(int(match.group(1)))
    return out


def _counts(row):
    if not isinstance(row, dict) or any(type(row.get(k)) is not int or row[k] < 0 for k in METRICS):
        raise ValueError('Invalid source audit counts.')
    if not (row['cited_cards_ids'] <= row['cited_cards_or_topics_ids'] <= row['navigation_nodes']
            and row['cited_content_ids'] <= min(row['content_nodes'], row['cited_cards_or_topics_ids'])
            and row['cited_leaf_ids'] <= min(row['leaf_nodes'], row['cited_cards_or_topics_ids'])
            and max(row['leaf_nodes'], row['content_nodes']) <= row['navigation_nodes']):
        raise ValueError('Inconsistent source audit counts.')


def load_audit(root=ROOT):
    directory = Path(root) / 'references'
    report = json.loads((directory / 'BERON-COVERAGE.json').read_text(encoding='utf-8'))
    edition = (Path(root) / 'VERSION').read_text(encoding='ascii').strip()
    if report.get('schema_version') != 1 or report.get('edition') != edition:
        raise ValueError('Audit does not match the local edition.')
    records = {}
    for filename in ('editorial-cards.json', 'TOPICS.json'):
        raw = (directory / filename).read_bytes()
        if report['input_sha256'].get(filename) != hashlib.sha256(raw).hexdigest():
            raise ValueError('Audit is stale for the local reference corpus.')
        records[filename] = json.loads(raw.decode('utf-8'))
    cards, topics = records['editorial-cards.json'], records['TOPICS.json']
    metrics = report['metrics']
    _counts(metrics)
    groups = report['items']
    roots = set()
    for item in groups:
        _counts(item)
        nid = item.get('root_id')
        if type(nid) is not int or nid < 0 or nid in roots or item.get('source_url') != 'https://beron.mon.bg/rechnik/'+str(nid):
            raise ValueError('Invalid or duplicate source audit root.')
        roots.add(nid)
    if any(sum(row[k] for row in groups) != metrics[k] for k in METRICS):
        raise ValueError('Aggregate audit counts do not match source groups.')
    if 'previous_metrics' in report:
        previous = report['previous_metrics']
        _counts(previous)
        edition_tag = report.get('previous_edition')
        if not isinstance(edition_tag, str) or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', edition_tag):
            raise ValueError('Invalid previous source-audit version.')
        if any(type(r.get('previous_cited_ids')) is not int or type(r.get('previous_delta')) is not int or r['previous_cited_ids'] < 0 or r['previous_cited_ids'] + r['previous_delta'] != r['cited_cards_or_topics_ids'] for r in groups):
            raise ValueError('Inconsistent previous-release citation delta.')
        if sum(r['previous_cited_ids'] for r in groups) != previous['cited_cards_or_topics_ids']:
            raise ValueError('Previous-release group counts do not match previous aggregate.')
    card_ids = reference_ids(cards)
    combined_ids = card_ids | reference_ids(topics)
    if (len(cards) != report['original_card_count'] or len(topics) != report['online_pointer_count']
        or sum(bool(URL.fullmatch(card.get('url',''))) for card in cards) != report['cards_with_direct_beron_main_url']
        or len(combined_ids) != metrics['cited_cards_or_topics_ids'] + report['cited_cards_and_topic_ids_unmatched']
        or not 0 <= len(card_ids) - metrics['cited_cards_ids'] <= report['cited_cards_and_topic_ids_unmatched']):
        raise ValueError('Audit does not match structured references in the local corpus.')
    return report
