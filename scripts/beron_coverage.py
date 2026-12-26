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
    # Verify each archived link back to its original complete snapshot,
    # including byte-identical canonical previous corpus prefixes.
    if report.get('full_navigation_baseline_edition') is not None and report.get('incremental_delta') is None:
        raise ValueError('incremental audit lineage missing')
    if report.get('incremental_delta') is not None:
        _validate_incremental(report, cards, topics, directory)
    return report


def _validate_incremental(report, cards, topics, directory):
    """Verify exact cumulative increments and return the full baseline edition/date."""
    try:
        metrics = report['metrics']
        _counts(metrics)
        groups = report['items']
        roots = {x['root_id'] for x in groups}
        if len(roots) != len(groups) or any(
                type(x['root_id']) is not int or x['source_url'] != 'https://beron.mon.bg/rechnik/'+str(x['root_id'])
                for x in groups):
            raise ValueError('invalid incremental group roots')
        for row in groups:
            _counts(row)
        if any(sum(row[k] for row in groups) != metrics[k] for k in METRICS):
            raise ValueError('incremental group aggregate differs')
        card_ids = reference_ids(cards)
        combined_ids = card_ids | reference_ids(topics)
        if (len(cards) != report['original_card_count'] or len(topics) != report['online_pointer_count']
            or len(card_ids) != metrics['cited_cards_ids'] or len(combined_ids) != metrics['cited_cards_or_topics_ids']
            or report['cited_cards_and_topic_ids_unmatched'] != 0
            or sum(bool(URL.fullmatch(c.get('url',''))) for c in cards) != report['cards_with_direct_beron_main_url']):
            raise ValueError('incremental archived corpus citations differ')
        delta = report.get('incremental_delta')
        if delta is None:
            return report['edition'], report['checked_utc']
        n = delta['previous_card_count']
        prevpath = report['previous_audit_file']
        carry_forward = delta.get('carry_forward_unchanged') is True
        if ('carry_forward_unchanged' in delta and not carry_forward
            or type(n) is not int or not 0 < n <= len(cards)
            or (n == len(cards)) != carry_forward
            or not re.fullmatch(r'references/BERON-COVERAGE-v[0-9]+\.json',prevpath)):
            raise ValueError('invalid incremental baseline or zero-delta carry-forward marker')
        oldraw = (directory/Path(prevpath).name).read_bytes()
        if hashlib.sha256(oldraw).hexdigest() != delta['previous_audit_sha256']:
            raise ValueError('incremental baseline checksum differs')
        old = json.loads(oldraw)
        date = delta.get('previous_audit_checked_utc', delta.get('previous_navigation_snapshot_utc'))
        if (old['edition'] != report['previous_edition'] or old['metrics'] != report['previous_metrics']
            or old['original_card_count'] != n or old['checked_utc'] != date
            or old['source_response_sha256'] != report['source_response_sha256']
            or tuple(map(int,old['edition'].split('.'))) >= tuple(map(int,report['edition'].split('.')))):
            raise ValueError('incremental baseline metadata differs')
        previous_delta = old.get('incremental_delta') or {}
        previous_was_carry = previous_delta.get('carry_forward_unchanged') is True
        if previous_was_carry and not carry_forward:
            previous_check_edition = previous_delta.get('previous_source_check_edition',old['previous_edition'])
            if (delta.get('previous_audit_was_carry_forward') is not True
                or delta.get('previous_source_check_edition') != previous_check_edition
                or report['checked_utc'] <= old['checked_utc']):
                raise ValueError('incremental audit after carry-forward lineage differs')
        elif delta.get('previous_audit_was_carry_forward',False) is not previous_was_carry and not carry_forward:
            raise ValueError('incremental previous carry-forward marker differs')
        if carry_forward and (
                delta['new_reference_ids'] != [] or delta.get('promoted_pointer_ids') != []
                or report['checked_utc'] != old['checked_utc']
                or metrics != old['metrics'] or report['input_sha256'] != old['input_sha256']
                or report['source_navigation_snapshot_checked_utc'] != old['source_navigation_snapshot_checked_utc']
                or report['official_data_offline'] != old['official_data_offline']
                or report['official_publisher_reported_scale'] != old['official_publisher_reported_scale']
                or report['source'] != old['source']
                or report['navigation_snapshot_validation'].get('no_fresh_source_check') is not True):
            raise ValueError('incremental zero-delta carry-forward metadata differs')
        old_prefix = (json.dumps(cards[:n],ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        if (hashlib.sha256(old_prefix).hexdigest() != old['input_sha256']['editorial-cards.json']
            or old['input_sha256']['TOPICS.json'] != report['input_sha256']['TOPICS.json']):
            raise ValueError('incremental previous corpus checksum differs')
        oldcards = reference_ids(cards[:n])
        oldcombined = oldcards | reference_ids(topics)
        if len(oldcombined) != old['metrics']['cited_cards_or_topics_ids'] or len(oldcards) != old['metrics']['cited_cards_ids']:
            raise ValueError('incremental baseline structured citations differ')

        # Numeric IDs lie within their ordered root's navigation interval;
        # verify root assignments before comparing root-specific gains.
        def check_ref(item, seen):
            i,rootid = item['id'],item['root_id']
            if (type(i) is not int or i in seen or rootid not in roots or
                rootid != max((k for k in roots if k <= i),default=None) or
                item['source_url'] != 'https://beron.mon.bg/rechnik/'+str(i)):
                raise ValueError('invalid incremental source reference')
            seen.add(i)
        newrows = delta['new_reference_ids']
        ids = set()
        for item in newrows:
            check_ref(item,ids)
            if type(item['content_node']) is not bool or type(item['leaf_node']) is not bool:
                raise ValueError('invalid incremental source reference metadata')
        promotions = delta.get('promoted_pointer_ids',[])
        promoted_ids = set()
        for item in promotions:
            check_ref(item,promoted_ids)
            if set(item)!= {'id','root_id','source_url'}:
                raise ValueError('invalid incremental pointer promotion')
        if (ids != combined_ids-oldcombined or promoted_ids != ((card_ids-oldcards)&oldcombined)
            or (card_ids-oldcards) != (ids|promoted_ids) or ids&promoted_ids):
            raise ValueError('incremental exact citation delta or pointer promotion differs')
        prior_groups = {x['root_id']:x for x in old['items']}
        if set(prior_groups) != roots:
            raise ValueError('incremental group roots differ')
        for row in groups:
            previous = prior_groups[row['root_id']]
            added = [x for x in newrows if x['root_id']==row['root_id']]
            promoted = sum(x['root_id']==row['root_id'] for x in promotions)
            gains = {'cited_cards_ids':len(added)+promoted,'cited_cards_or_topics_ids':len(added),
                     'cited_content_ids':sum(x['content_node'] for x in added),'cited_leaf_ids':sum(x['leaf_node'] for x in added)}
            if (row.get('previous_cited_ids') != previous['cited_cards_or_topics_ids']
                or row.get('previous_delta') != len(added)
                or any(row[k] != previous[k]+gains.get(k,0) for k in METRICS)):
                raise ValueError('incremental group counts differ')
        verification = report['navigation_snapshot_validation']
        if (verification.get('no_fresh_source_check',False) is not carry_forward
            or verification.get('newly_verified_exact_source_ids') != len(ids)
            or verification.get('promoted_pointer_ids',0) != len(promoted_ids)
            or verification.get('inherited_full_navigation_snapshot') is not True
            or verification.get('source_response_sha256_is_baseline') is not True):
            raise ValueError('incremental verification summary differs')
        baseline_edition,baseline_date = _validate_incremental(old,cards[:n],topics,directory)
        if (report.get('source_navigation_snapshot_checked_utc') != baseline_date
            or (old.get('incremental_delta') is not None and report.get('full_navigation_baseline_edition') != baseline_edition)
            or report.get('full_navigation_baseline_edition',baseline_edition) != baseline_edition):
            raise ValueError('incremental full navigation baseline differs')
        return baseline_edition,baseline_date
    except (KeyError,TypeError,OSError) as exc:
        raise ValueError('invalid incremental audit metadata') from exc
