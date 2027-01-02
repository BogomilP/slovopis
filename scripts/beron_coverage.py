"""Read and validate a dated aggregate-only БЕРОН citation audit; never make a network request."""
from pathlib import Path
import hashlib
import gzip
import json
import re
from datetime import datetime, timezone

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


# Only this exact feature-only release may retain the prior knowledge edition.
_KNOWLEDGE_SCOPE = 'references/KNOWLEDGE-EDITION.json'
_KNOWLEDGE_SCOPE_SHA = 'e35ecf5ffe8d907ab37f3c1d662c9a47d51a3cbe090105abd14482b25d80a2bf'


def knowledge_edition(root=ROOT):
    """Validate the immutable v0.21 release scope; older releases keep their edition."""
    root = Path(root)
    edition = (root / 'VERSION').read_text(encoding='ascii').strip()
    path = root / _KNOWLEDGE_SCOPE
    if edition != '0.21.0':
        if path.exists():
            raise ValueError('Feature-only knowledge scope is not valid for this release edition.')
        return edition
    try:
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != _KNOWLEDGE_SCOPE_SHA:
            raise ValueError('Feature-only knowledge scope differs from the reviewed release.')
        scope = json.loads(raw)
        if (scope.get('schema_version') != 1 or scope.get('release_edition') != edition
                or scope.get('knowledge_edition') != '0.20.0' or scope.get('new_fact_count') != 0
                or scope.get('new_source_check') is not False):
            raise ValueError('Invalid feature-only knowledge scope.')
        for name, digest in scope['pinned_sha256'].items():
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
                raise ValueError('Feature-only inherited knowledge differs: ' + name)
    except OSError as exc:
        raise ValueError('Required feature-only knowledge scope or pinned file is missing.') from exc
    return scope['knowledge_edition']


def load_audit(root=ROOT):
    directory = Path(root) / 'references'
    edition = knowledge_edition(root)
    raw_report = (directory / 'BERON-COVERAGE.json').read_bytes()
    if edition=='0.21.1' and _sha(raw_report)!=_V211_AUDIT_SHA:
        raise ValueError('v0.21.1 current audit bytes differ')
    if edition == _V212_EDITION and _sha(raw_report) != _V212_AUDIT_SHA:
        raise ValueError('v0.21.2 exact source-note append audit bytes differ')
    if edition == _V213_EDITION and _sha(raw_report) != _V213_AUDIT_SHA:
        raise ValueError('v0.21.3 exact cardinal correction audit bytes differ')
    report = json.loads(raw_report)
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


# The v0.17 correction epoch is deliberately narrow. It anchors the exact
# reviewed corpus and ledger; it is not a switch allowing historical edits.
_V170_LEDGER = 'CORRECTION-EPOCH-v170.json'
_V170_LEDGER_SHA = '0b2f4c21bcd4db8fe1754643e267101577e478fb5c0167253e9b3ebb96141bf7'
_V170_OBSERVATION = 'BERON-TARGETED-OBSERVATION-v170.json'
_V170_OBSERVATION_SHA = '0673aae11330deab8e0462fbb3c19c1f2bfd5fc81d5a7affbacbf826df8d0239'
_V170_CORPUS_SHA = '48614ed11835f14fa7d323abbdde1da7845a54b3a17ff209c4de158d5c741883'
_V160_CORPUS_SHA = '337245af6173e44b29510dcd8f7d28f1f20c67389846c2639a719b4cadbae27f'
_V160_AUDIT_SHA = 'feef56ccdeb335d8747751d1cbe0c38695ea6ec257ebbec6fc2392440810f8d4'
_CROSSWALK_SHA = '31baa03cd00172fc9875c1b060a36f79b49849f02509029232d2fde039436f05'
_TOPICS_SHA = '377ad711beb6ae9c26098ca282b53ee00c595311db2f4debb312fd479cb0592e'


def _canonical(rows):
    return (json.dumps(rows,ensure_ascii=False,indent=2)+'\n').encode('utf-8')


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _pinned_json(directory, name, digest):
    raw=(Path(directory)/name).read_bytes()
    if _sha(raw)!=digest:
        raise ValueError('incremental correction epoch pinned evidence checksum differs')
    return json.loads(raw)


def reconstruct_v160_corpus(cards, directory=ROOT/'references'):
    """Reverse only v0.17's two exact reviewed records to recover v0.16 bytes.

    This is also used during recursion when a subsequent append release
    presents its exact 614-record v0.17 prefix. No arbitrary edits or reorder
    operation is permitted; both input and recovered canonical are pinned.
    """
    try:
        if not isinstance(cards,list) or len(cards)!=614 or _sha(_canonical(cards))!=_V170_CORPUS_SHA:
            raise ValueError('incremental correction epoch current corpus checksum differs')
        ledger=_pinned_json(directory,_V170_LEDGER,_V170_LEDGER_SHA)
        if (ledger['schema_version']!=1 or ledger['edition']!='0.17.0' or ledger['previous_edition']!='0.16.0'
                or ledger['previous_card_count']!=600 or ledger['current_card_count']!=614
                or ledger['previous_canonical_sha256']!=_V160_CORPUS_SHA or ledger['current_canonical_sha256']!=_V170_CORPUS_SHA
                or ledger['previous_audit_sha256']!=_V160_AUDIT_SHA or ledger['target_observation_sha256']!=_V170_OBSERVATION_SHA
                or ledger['topics_sha256']!=_TOPICS_SHA or ledger['crosswalk_sha256']!=_CROSSWALK_SHA
                or ledger['appended_ids']!=[c['id'] for c in cards[600:]]):
            raise ValueError('incremental correction epoch exact ledger differs')
        ids=[c['id'] for c in cards]
        if len(set(ids))!=len(ids) or {c['id'] for c in ledger['corrections']}!={'tag','gram-v110-article-direct-address'} or len(ledger['corrections'])!=2:
            raise ValueError('incremental correction epoch reviewed IDs differ')
        previous=list(cards[:600]);indices=set()
        for entry in ledger['corrections']:
            i=entry['original_index'];old=entry['previous_record'];new=entry['corrected_record']
            if (type(i) is not int or not 0<=i<600 or i in indices or cards[i]!=new
                    or old['id']!=entry['id'] or new['id']!=entry['id']
                    or old['url']!=new['url'] or old['group']!=new['group']):
                raise ValueError('incremental correction epoch exact old/new record differs')
            indices.add(i);previous[i]=old
        if _sha(_canonical(previous))!=_V160_CORPUS_SHA:
            raise ValueError('incremental correction epoch reconstructed prior corpus differs')
        return previous
    except (KeyError,TypeError,OSError) as exc:
        raise ValueError('invalid incremental correction epoch evidence') from exc


def _validate_v170_epoch(report, old, cards, directory):
    """Validate the single targeted metadata observation and unchanged crosswalk."""
    delta=report['incremental_delta']
    observation=_pinned_json(directory,_V170_OBSERVATION,_V170_OBSERVATION_SHA)
    expected_new=[{'id':840,'root_id':818,'source_url':'https://beron.mon.bg/rechnik/840','content_node':True,'leaf_node':False}]
    expected_verification=dict(old['navigation_snapshot_validation'],method='correction_epoch_targeted_reference',
        newly_verified_exact_source_ids=1,promoted_pointer_ids=0,no_fresh_source_check=False,
        independent_metadata_count_check=False,inherited_independent_metadata_count_check=True,targeted_exact_reference_verification=True)
    crosswalk=report.get('separate_source_crosswalk')
    if (report['previous_edition']!='0.16.0' or report['previous_audit_file']!='references/BERON-COVERAGE-v160.json'
            or delta['previous_audit_sha256']!=_V160_AUDIT_SHA or delta['previous_card_count']!=600
            or delta['correction_ledger_file']!='references/'+_V170_LEDGER or delta['correction_ledger_sha256']!=_V170_LEDGER_SHA
            or delta['targeted_source_observation_file']!='references/'+_V170_OBSERVATION or delta['targeted_source_observation_sha256']!=_V170_OBSERVATION_SHA
            or observation['schema_version']!=1 or observation['edition']!='0.17.0'
            or observation['status']!='targeted_new_reference_only' or observation['checked_utc']!=report['checked_utc']
            or any(observation[k]!=expected_new[0][k] for k in ('id','root_id','source_url','content_node','leaf_node'))
            or observation['verified_link_chain']!=['https://beron.mon.bg/rechnik/818','https://beron.mon.bg/rechnik/821','https://beron.mon.bg/rechnik/840']
            or delta['new_reference_ids']!=expected_new or delta['promoted_pointer_ids']!=[]
            or report['navigation_snapshot_validation']!=expected_verification
            or report['input_sha256']['editorial-cards.json']!=_V170_CORPUS_SHA or report['input_sha256']['TOPICS.json']!=_TOPICS_SHA
            or not isinstance(crosswalk,dict) or crosswalk!=old['separate_source_crosswalk'] or crosswalk['sha256']!=_CROSSWALK_SHA
            or _sha((directory/'BERON-SOURCE-CROSSWALK.json').read_bytes())!=_CROSSWALK_SHA
            or any(report[k]!=old[k] for k in ('source_navigation_snapshot_checked_utc','full_navigation_baseline_edition',
                'official_data_offline','official_publisher_reported_scale','source','baseline_0_6_0_metrics','baseline_audit_file',
                'cards_with_direct_beron_main_url','online_pointer_count','cited_cards_and_topic_ids_unmatched'))):
        raise ValueError('incremental correction epoch targeted evidence or lineage differs')
    # The historical v0.14 bridge remains separately validated by recursion.
    # The new nonterminal /840 must not inflate or promote any bridge-only ID.
    crosswalk_record=json.loads((directory/'BERON-SOURCE-CROSSWALK.json').read_bytes())
    if 840 in {x['source_id'] for x in crosswalk_record['rows']}:
        raise ValueError('incremental correction epoch changed historical bridge membership')
    return reconstruct_v160_corpus(cards,directory)


# v0.18 adds case-specific consultation and lexical evidence, not numbered
# rule-navigation coverage. The restricted marker never authorizes other edits.
_V180_LEDGER = 'CURATED-CASE-APPEND-v180.json'
_V180_LEDGER_SHA = 'f262f800917216aac7a0a15bcd637c4ec3f84cdfd93eb1c76847bda58d39d964'
_V180_CORPUS_SHA = '4e9b7bfef2aa06ed0d6841d9a7095c5055e49c123eb3d07239eb4e682b16a807'
_V170_AUDIT_SHA = 'f3faf6c11dca29c7142384a441918f068b2e64792b912208c52101ae350430ab'

def _validate_v180_case_append(report, old, cards, directory, oldraw):
    from source_authority import source_family
    d=report['incremental_delta'];v=report['navigation_snapshot_validation'];ov=old['navigation_snapshot_validation']
    ledger=_pinned_json(directory,_V180_LEDGER,_V180_LEDGER_SHA)
    added=cards[614:]
    actual_refs=[{'id':c['id'],'url':c['url'],'supporting_urls':c.get('supporting_urls',[]),'main_family':source_family(c['url'])}for c in added]
    expected_v=dict(ov,method='case_append_rule_navigation_unchanged',newly_verified_exact_source_ids=0,promoted_pointer_ids=0,
        no_fresh_source_check=True,independent_metadata_count_check=False,inherited_independent_metadata_count_check=True,targeted_exact_reference_verification=False)
    if (report['edition']!='0.18.0' or report['previous_edition']!='0.17.0' or report['previous_audit_file']!='references/BERON-COVERAGE-v170.json'
        or _sha(oldraw)!=_V170_AUDIT_SHA or old['edition']!='0.17.0' or d['previous_audit_sha256']!=_V170_AUDIT_SHA
        or d['previous_card_count']!=614 or d['previous_source_check_edition']!='0.17.0' or d['previous_audit_was_carry_forward'] is not False
        or d['case_append_ledger_file']!='references/'+_V180_LEDGER or d['case_append_ledger_sha256']!=_V180_LEDGER_SHA
        or d['appended_case_count']!=12 or d['appended_beron_lexical_primary_count']!=1
        or d['new_reference_ids']!=[] or d['promoted_pointer_ids']!=[] or len(cards)!=626 or len({c['id']for c in cards})!=626
        or _sha(_canonical(cards))!=_V180_CORPUS_SHA or _sha(_canonical(cards[:614]))!=_V170_CORPUS_SHA
        or ledger['schema_version']!=1 or ledger['edition']!='0.18.0' or ledger['old_edition']!='0.17.0'
        or ledger['previous_card_count']!=614 or ledger['current_card_count']!=626 or ledger['previous_canonical_sha256']!=_V170_CORPUS_SHA
        or ledger['current_canonical_sha256']!=_V180_CORPUS_SHA or ledger['previous_audit_sha256']!=_V170_AUDIT_SHA
        or ledger['topic_sha256']!=_TOPICS_SHA or ledger['crosswalk_sha256']!=_CROSSWALK_SHA
        or ledger['appended_ids']!=[c['id']for c in added] or ledger['appended_records_sha256']!=_sha(_canonical(added))
        or ledger['appended_source_refs']!=actual_refs or reference_ids(added)
        or [c['id']for c in added if source_family(c['url'])=='beron_lexical_reference']!=['gram-v180-conditional-person-agreement']
        or any(source_family(u) not in ('ibe_consultation','ibe_explainer','ibe_research_or_other','beron_lexical_reference') for c in added for u in [c['url'],*c.get('supporting_urls',[])])
        or old['incremental_delta']['corrected_corpus_epoch'] is not True or ov['targeted_exact_reference_verification'] is not True
        or ov['independent_metadata_count_check'] is not False or ov['no_fresh_source_check'] is not False
        or ov['inherited_independent_metadata_count_check'] is not True or v!=expected_v
        or report['checked_utc']!=old['checked_utc'] or report['metrics']!=old['metrics']
        or report['separate_source_crosswalk']!=old['separate_source_crosswalk']
        or _sha((directory/'BERON-SOURCE-CROSSWALK.json').read_bytes())!=_CROSSWALK_SHA
        or any(report[k]!=old[k] for k in ('source_navigation_snapshot_checked_utc','full_navigation_baseline_edition',
            'official_data_offline','official_publisher_reported_scale','source','baseline_0_6_0_metrics','baseline_audit_file',
            'cards_with_direct_beron_main_url','online_pointer_count','cited_cards_and_topic_ids_unmatched'))
        or any({k:v for k,v in row.items()if k not in ('previous_delta','previous_cited_ids')}!={k:v for k,v in prior.items()if k not in ('previous_delta','previous_cited_ids')}for row,prior in zip(report['items'],old['items']))):
        raise ValueError('incremental v0.18 exact case append or inherited navigation metadata differs')


_V190_AUDIT_SHA = '48f9c5fc0e21198070b064edd23618147f8684bb58a9607c922c08d7a4f22c10'
_V200_CORPUS_SHA = 'c2657809d9dd0094ced11a956a252d87fb835506c7e9f4a2ef544d45e1d6f760'
_V200_CLOSURE_SHA = '0a2bd38f21428814963f3887daff40b68422942ed6d169c5e3a517c10a47e8f4'
_V200_CLOSURE = 'FACT-CLOSURE-v200.json'

def _validate_v200_gap_append(report,old,cards,directory,oldraw):
    from source_authority import source_family
    d=report['incremental_delta']; ledger=_pinned_json(directory,_V200_CLOSURE,_V200_CLOSURE_SHA); added=cards[626:]
    oldver=old['navigation_snapshot_validation']
    expected_ver=dict(oldver,method='gap_closure_append_rule_navigation_unchanged')
    if (report['edition']!='0.20.0' or report['previous_edition']!='0.19.0' or report['previous_audit_file']!='references/BERON-COVERAGE-v190.json'
        or _sha(oldraw)!=_V190_AUDIT_SHA or old['edition']!='0.19.0' or d['previous_audit_sha256']!=_V190_AUDIT_SHA
        or d['previous_card_count']!=626 or d['previous_source_check_edition']!='0.17.0' or d['previous_audit_was_carry_forward'] is not True
        or d['fact_closure_ledger_file']!='references/'+_V200_CLOSURE or d['fact_closure_ledger_sha256']!=_V200_CLOSURE_SHA
        or d['appended_case_count']!=11 or d['closed_selected_checks']!=10 or d['new_reference_ids']!=[] or d['promoted_pointer_ids']!=[]
        or len(cards)!=637 or len({c['id']for c in cards})!=637 or _sha(_canonical(cards))!=_V200_CORPUS_SHA
        or _sha(_canonical(cards[:626]))!=_V180_CORPUS_SHA or ledger['schema_version']!=1
        or ledger['edition']!='0.20.0' or ledger['prior_edition']!='0.19.0' or ledger['previous_audit_sha256']!=_V190_AUDIT_SHA
        or ledger['prior_card_count']!=626 or ledger['current_card_count']!=637 or ledger['prior_corpus_sha256']!=_V180_CORPUS_SHA
        or ledger['current_corpus_sha256']!=_V200_CORPUS_SHA or ledger['topics_sha256']!=_TOPICS_SHA or ledger['crosswalk_sha256']!=_CROSSWALK_SHA
        or ledger['appended_card_ids']!=[c['id']for c in added] or len(ledger['closed_selected_checks'])!=10 or reference_ids(added)
        or any(source_family(u) not in ('ibe_consultation','ibe_explainer') for c in added for u in [c['url'],*c.get('supporting_urls',[])])
        or old['incremental_delta'].get('technical_review_carry_unchanged') is not True or report['navigation_snapshot_validation']!=expected_ver
        or oldver.get('no_fresh_source_check') is not True or report['checked_utc']!=old['checked_utc'] or report['metrics']!=old['metrics']
        or _sha((directory/'BERON-SOURCE-CROSSWALK.json').read_bytes())!=_CROSSWALK_SHA
        or any(report[k]!=old[k] for k in ('source_navigation_snapshot_checked_utc','full_navigation_baseline_edition','official_data_offline',
            'official_publisher_reported_scale','source','baseline_0_6_0_metrics','baseline_audit_file','cards_with_direct_beron_main_url',
            'online_pointer_count','cited_cards_and_topic_ids_unmatched','separate_source_crosswalk'))
        or any({k:v for k,v in row.items()if k not in ('previous_delta','previous_cited_ids')}!={k:v for k,v in before.items()if k not in ('previous_delta','previous_cited_ids')}for row,before in zip(report['items'],old['items']))):
        raise ValueError('incremental v0.20 exact gap closure or inherited navigation metadata differs')

_V211_LEDGER='CORRECTION-EPOCH-v211.json'
_V211_LEDGER_SHA='25664af6d3227f644461b9b262b5329dbebc20845cbbf18b2d7c325587eb568d'
_V211_HISTORICAL_ARCHIVE='HISTORICAL-RESTORE-v211.json.gz'
_V211_HISTORICAL_SHA='6f56a1f2c801a5619689f47fa38102753513d89b139e481c96b33b61790610d1'
_V211_CORPUS_SHA='21dc0b8e02818ecfbb347f20b6202251c27da64bbbcf8e2de236b24eac5ef7f8'
_V200_AUDIT_SHA='4e6d8231387d9de790358dc71d885d6c444d3363f6ab70e5c632f5576b2caa3f'
_V210_PATTERN_SCOPE='KNOWLEDGE-EDITION-v210-PATTERNS.json'
_V211_AUDIT_SHA='242fdbadcdbc60b0662e014d7ac8716ee0787e67289681ae7e2fae232e7be644'

def restore_v211_previous_cards(cards, directory=ROOT/'references'):
    """Restore only the two exact v0.21.1 reviewed in-place records to v0.20."""
    try:
        if not isinstance(cards,list) or len(cards)!=637 or _sha(_canonical(cards))!=_V211_CORPUS_SHA:
            raise ValueError('v0.21.1 corrected corpus checksum differs')
        ledger=_pinned_json(directory,_V211_LEDGER,_V211_LEDGER_SHA)
        if (ledger['schema_version']!=1 or ledger['edition']!='0.21.1' or ledger['prior_release']!='0.21.0'
            or ledger['prior_knowledge_edition']!='0.20.0' or ledger['original_record_count']!=637 or ledger['new_cards']!=0
            or ledger['prior_corpus_sha256']!=_V200_CORPUS_SHA or ledger['current_corpus_sha256']!=_V211_CORPUS_SHA
            or ledger['numbered_reference_id_delta']!=[] or ledger['existing_numbered_source_ids']!=[491,540]):
            raise ValueError('v0.21.1 exact correction ledger differs')
        expected={170:'gram-count-broken',501:'gram-v110-reflexive-short-speaker'}
        if len(ledger['replacements'])!=2 or {entry['index']:entry['id']for entry in ledger['replacements']}!=expected:
            raise ValueError('v0.21.1 correction indices differ')
        archive_path='references/'+_V211_HISTORICAL_ARCHIVE
        if ledger['historical_restore_archive']!={'path':archive_path,'sha256':_V211_HISTORICAL_SHA,
                'normative_current_guidance':False,'ordinary_lookup_returns_old_bodies':False}:
            raise ValueError('v0.21.1 historical restoration scope differs')
        raw=(Path(directory)/_V211_HISTORICAL_ARCHIVE).read_bytes()
        if _sha(raw)!=_V211_HISTORICAL_SHA:
            raise ValueError('v0.21.1 compressed historical restoration checksum differs')
        archive=json.loads(gzip.decompress(raw))
        if (archive['schema_version']!=1 or archive['prior_corpus_sha256']!=_V200_CORPUS_SHA
                or len(archive['records'])!=2 or {entry['index']:entry['id']for entry in archive['records']}!=expected):
            raise ValueError('v0.21.1 exact historical restoration indices differ')
        historic={entry['index']:entry for entry in archive['records']}
        prior=list(cards)
        for entry in ledger['replacements']:
            i=entry['index'];old=historic[i]['historical_record'];new=entry['corrected_record']
            recordhash=_sha(json.dumps(old,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8'))
            if (old['id']!=expected[i] or new['id']!=expected[i] or cards[i]!=new or 'prior_record'in entry
                    or entry['historical_record_archive']!=archive_path or entry['prior_record_sha256']!=recordhash
                    or historic[i]['record_sha256']!=recordhash):
                raise ValueError('v0.21.1 exact historical or corrected record differs')
            prior[i]=old
        if _sha(_canonical(prior))!=_V200_CORPUS_SHA or reference_ids(prior)!=reference_ids(cards):
            raise ValueError('v0.21.1 restored corpus or numbered references differ')
        return prior
    except (KeyError,TypeError,OSError)as exc:
        raise ValueError('v0.21.1 invalid pinned correction ledger')from exc

def _validate_v211_epoch(report,old,cards,directory,oldraw):
    prior=restore_v211_previous_cards(cards,directory)
    d=report['incremental_delta'];v=old['navigation_snapshot_validation']
    scope=_pinned_json(directory,_V210_PATTERN_SCOPE,_KNOWLEDGE_SCOPE_SHA)
    if (_sha(_canonical(report))!=_V211_AUDIT_SHA or report['edition']!='0.21.1' or report['previous_edition']!='0.20.0'
        or report['previous_audit_file']!='references/BERON-COVERAGE-v200.json' or _sha(oldraw)!=_V200_AUDIT_SHA
        or d['previous_audit_sha256']!=_V200_AUDIT_SHA or old['edition']!='0.20.0'
        or d['previous_card_count']!=637 or d['previous_source_check_edition']!='0.17.0' or d['previous_audit_was_carry_forward']is not True
        or d['correction_ledger_file']!='references/'+_V211_LEDGER or d['correction_ledger_sha256']!=_V211_LEDGER_SHA
        or d['historical_restore_archive_file']!='references/'+_V211_HISTORICAL_ARCHIVE or d['historical_restore_archive_sha256']!=_V211_HISTORICAL_SHA
        or d['prior_feature_scope_file']!='references/'+_V210_PATTERN_SCOPE or d['prior_feature_scope_sha256']!=_KNOWLEDGE_SCOPE_SHA
        or scope['release_edition']!='0.21.0' or scope['knowledge_edition']!='0.20.0'
        or scope['pinned_sha256']['references/editorial-cards.json']!=_V200_CORPUS_SHA
        or scope['pinned_sha256']['references/BERON-COVERAGE.json']!=_V200_AUDIT_SHA
        or d['corrected_record_count']!=2 or d['new_cards']!=0 or d['existing_numbered_source_ids']!=[491,540]
        or d['new_reference_ids']!=[] or d['promoted_pointer_ids']!=[]
        or report['checked_utc']!=old['checked_utc'] or report['metrics']!=old['metrics']
        or report['cards_with_direct_beron_main_url']!=old['cards_with_direct_beron_main_url']+1
        or report['navigation_snapshot_validation']!=dict(v,method='in_place_correction_knowledge_navigation_unchanged')
        or old['incremental_delta'].get('ledger_gap_append_unchanged')is not True
        or any(report[k]!=old[k] for k in ('source_navigation_snapshot_checked_utc','full_navigation_baseline_edition','official_data_offline',
            'official_publisher_reported_scale','source','baseline_0_6_0_metrics','baseline_audit_file','online_pointer_count',
            'cited_cards_and_topic_ids_unmatched','separate_source_crosswalk'))
        or any({k:v for k,v in row.items()if k not in ('previous_delta','previous_cited_ids')}!={k:v for k,v in before.items()if k not in ('previous_delta','previous_cited_ids')}for row,before in zip(report['items'],old['items']))):
        raise ValueError('v0.21.1 exact correction or inherited navigation metadata differs')
    return prior

# Draft v0.21.2 source-note append epoch; exact independently reviewed artifacts only.
_V212_EDITION = '0.21.2'
_V212_LEDGER = 'REVIEWED-SOURCE-NOTE-APPEND-v212.json'
_V212_LEDGER_SHA = '9d777894a670456eb52b76e70e6e9ca8e3e773aa8078117018d41c9a8e078348'
_V212_AUDIT_SHA = 'f20c8c7eede58d38cb32150d92d57606bd81674bf1f1a90eea228d801dad9465'
_V212_CORPUS_SHA = '6819dd60a80b88dcb60472238d64407119bb1c9a521e049efe8fb3dace4ddf9c'
_V212_SUFFIX_SHA = 'c2ce25c43eec93b787fcec93a5c882846ee46a35a07e447b90e3387e77604af4'


def _validate_v212_source_note_append(report, cards, topics, directory):
    """Validate the exact source-note append and recurse into unchanged v0.21.1."""
    from source_authority import source_family
    try:
        if (report.get('edition') != _V212_EDITION
                or report.get('incremental_delta', {}).get('reviewed_source_note_append_epoch') is not True
                or _sha(_canonical(report)) != _V212_AUDIT_SHA):
            raise ValueError('Unreviewed source-note append edition, marker or audit')
        ledger = _pinned_json(directory, _V212_LEDGER, _V212_LEDGER_SHA)
        oldraw = (directory / 'BERON-COVERAGE-v211.json').read_bytes()
        if _sha(oldraw) != _V211_AUDIT_SHA:
            raise ValueError('Exact v0.21.1 archived audit differs')
        old = json.loads(oldraw)
        prior, suffix = cards[:637], cards[637:]
        if (len(cards) != 667 or len(suffix) != 30 or len({c['id'] for c in cards}) != 667
                or _sha(_canonical(prior)) != _V211_CORPUS_SHA
                or _sha(_canonical(cards)) != _V212_CORPUS_SHA
                or _sha(_canonical(suffix)) != _V212_SUFFIX_SHA):
            raise ValueError('Exact reviewed source-note append corpus differs')
        if (_sha((directory / 'TOPICS.json').read_bytes()) != _TOPICS_SHA
                or _sha((directory / 'BERON-SOURCE-CROSSWALK.json').read_bytes()) != _CROSSWALK_SHA):
            raise ValueError('Inherited topic or crosswalk bytes differ')
        def locate(url):
            family = source_family(url)
            if family == 'unclassified':
                raise ValueError('Unclassified reviewed append source')
            return {'url': url, 'family': family}
        refs = [{'id': c['id'], 'primary': locate(c['url']),
                 'supporting': [locate(u) for u in c.get('supporting_urls', [])]} for c in suffix]
        numbered = [{'card_id': c['id'], 'url': u, 'id': int(URL.fullmatch(u).group(1))}
                    for c in suffix for u in [c['url'], *c.get('supporting_urls', [])] if URL.fullmatch(u)]
        prior_ids, added_ids = reference_ids(prior), reference_ids(suffix)
        prior_combined, current_combined = prior_ids | reference_ids(topics), reference_ids(cards) | reference_ids(topics)
        direct_prior = sum(bool(URL.fullmatch(c['url'])) for c in prior)
        direct_current = sum(bool(URL.fullmatch(c['url'])) for c in cards)
        direct_added = [c['id'] for c in suffix if URL.fullmatch(c['url'])]
        expected_ledger = {
            'schema_version': 1, 'edition': _V212_EDITION, 'previous_edition': '0.21.1',
            'reviewed_source_snapshot': '9ca63132fbd3d46ff2cfad04516545b9922ccfb3',
            'prior_card_count': 637, 'current_card_count': 667,
            'previous_canonical_sha256': _V211_CORPUS_SHA, 'current_canonical_sha256': _V212_CORPUS_SHA,
            'appended_card_count': 30, 'appended_canonical_sha256': _V212_SUFFIX_SHA,
            'appended_card_ids': [c['id'] for c in suffix], 'appended_source_locators': refs,
            'previous_audit_file': 'references/BERON-COVERAGE-v211.json',
            'previous_audit_sha256': _V211_AUDIT_SHA, 'topics_sha256': _TOPICS_SHA, 'crosswalk_sha256': _CROSSWALK_SHA,
            'numbered_reference_id_delta': [], 'promoted_pointer_ids': [],
            'existing_numbered_source_ids': sorted(added_ids), 'numbered_reference_occurrences': numbered,
            'previous_direct_numbered_main_count': direct_prior, 'current_direct_numbered_main_count': direct_current,
            'new_direct_numbered_main_cards': direct_added, 'fresh_numbered_navigation_source_check': False,
            'official_factual_completeness_measured': False,
        }
        if (ledger != expected_ledger or len(numbered) != 9 or sorted(added_ids) != [472,491,513,1706,1725,1729,1947]
                or not added_ids <= prior_ids or prior_ids != reference_ids(cards) or prior_combined != current_combined
                or direct_prior != 384 or direct_current != 385 or direct_added != ['syntax-personified-count']):
            raise ValueError('Exact reviewed source-note append source inventory differs')
        d = report['incremental_delta']
        expected_delta = {
            'previous_card_count': 637, 'previous_audit_checked_utc': old['checked_utc'],
            'previous_audit_sha256': _V211_AUDIT_SHA, 'reviewed_source_note_append_epoch': True,
            'append_ledger_file': 'references/' + _V212_LEDGER, 'append_ledger_sha256': _V212_LEDGER_SHA,
            'appended_card_count': 30, 'new_cards': 30, 'existing_numbered_source_ids': sorted(added_ids),
            'method': 'Exact reviewed appended original notes; inherited numbered reference IDs and navigation metadata unchanged; verify exact v0.21.1 prefix and recursive prior audit.',
            'new_reference_ids': [], 'promoted_pointer_ids': [], 'previous_source_check_edition': '0.17.0',
            'previous_audit_was_carry_forward': False,
        }
        expected_items = [dict(x, previous_cited_ids=x['cited_cards_or_topics_ids'], previous_delta=0)
                          for x in old['items']]
        expected_report = dict(old, edition=_V212_EDITION,
            snapshot_note='Thirty independently reviewed, ordinary source-linked grammar notes append to the exact v0.21.1 canonical prefix. The previously observed numbered navigation, distinct structured numbered references, topic pointers and separate crosswalk are unchanged. Nine citation occurrences refer to seven previously cited numbered references, and one added note has a direct numbered primary pointer. No fresh numbered navigation metadata review or completeness measurement.',
            original_card_count=667, cards_with_direct_beron_main_url=385,
            input_sha256=dict(old['input_sha256'], **{'editorial-cards.json': _V212_CORPUS_SHA}),
            items=expected_items, previous_edition='0.21.1', previous_metrics=old['metrics'],
            previous_audit_file='references/BERON-COVERAGE-v211.json', incremental_delta=expected_delta,
            navigation_snapshot_validation=dict(old['navigation_snapshot_validation'], method='reviewed_source_note_append_navigation_unchanged'))
        if (old['edition'] != '0.21.1' or old['original_card_count'] != 637 or d != expected_delta
                or report != expected_report or len(prior_ids) != old['metrics']['cited_cards_ids']
                or len(prior_combined) != old['metrics']['cited_cards_or_topics_ids']):
            raise ValueError('Inherited source-note append audit metadata differs')
        # Recurse through the original exact correction and all older archives.
        baseline, checked = _validate_incremental(old, prior, topics, directory)
        if baseline != old['full_navigation_baseline_edition'] or checked != old['source_navigation_snapshot_checked_utc']:
            raise ValueError('Inherited source-note append historical lineage differs')
        return baseline, checked
    except (KeyError,TypeError,OSError) as exc:
        raise ValueError('Invalid exact reviewed source-note append metadata') from exc


_V213_EDITION = '0.21.3'
_V213_LEDGER = 'CORRECTION-EPOCH-v213.json'
_V213_LEDGER_SHA = 'a222aae9b22f5c7332c3a58a74d9352c46ea9eef917468e07711f53e158a3d98'
_V213_HISTORICAL_ARCHIVE = 'HISTORICAL-RESTORE-v213.json.gz'
_V213_HISTORICAL_SHA = 'b7023d262c7013e46baac7962fb9438b83837728a9064514e9225caf0e044a64'
_V213_CORPUS_SHA = 'e85fb44d0934a311216c6d22d36d431d32dfdb8300fce5cac9890f7ca4f039d2'
_V213_AUDIT_SHA = '19fcd76be111d5c1339bc1341e219087477fbf0f899669d189f1922efeffa7c0'
_V213_OLD_RECORD_SHA = 'a9c6ae4a5d5c82352fadd1c27890e93252db63dcd53be20f4ce31618ca826821'
_V213_NEW_RECORD_SHA = '1983842503bfd3cda488dace257d40d57e31b753b8762cee00ff9efd1604e8d5'

def restore_v213_previous_cards(cards, directory=ROOT/'references'):
    """Reverse only the exact reviewed in-place cardinal correction."""
    from source_authority import source_family
    try:
        if (not isinstance(cards, list) or len(cards) != 667 or len({c['id'] for c in cards}) != 667
                or _sha(_canonical(cards)) != _V213_CORPUS_SHA or _sha(_canonical(cards[637:])) != _V212_SUFFIX_SHA):
            raise ValueError('v0.21.3 exact corrected corpus differs')
        ledger = _pinned_json(directory, _V213_LEDGER, _V213_LEDGER_SHA)
        if (ledger['schema_version'] != 1 or ledger['edition'] != _V213_EDITION
                or ledger['prior_release'] != '0.21.2-development-candidate'
                or ledger['prior_release_commit'] != 'faa8da3c0576c8621dd15bc163d99fed64a8af9c'
                or ledger['prior_knowledge_edition'] != _V212_EDITION
                or ledger['original_record_count'] != 667 or ledger['new_cards'] != 0
                or ledger['prior_corpus_sha256'] != _V212_CORPUS_SHA or ledger['current_corpus_sha256'] != _V213_CORPUS_SHA
                or ledger['retained_appended_30_sha256'] != _V212_SUFFIX_SHA
                or ledger['numbered_reference_id_delta'] != [] or ledger['existing_numbered_source_ids'] != []
                or ledger['previous_audit_file'] != 'references/BERON-COVERAGE-v212.json'
                or ledger['previous_audit_sha256'] != _V212_AUDIT_SHA or ledger['topics_sha256'] != _TOPICS_SHA
                or ledger['crosswalk_sha256'] != _CROSSWALK_SHA or ledger['fresh_numbered_navigation_source_check'] is not False
                or ledger['official_factual_completeness_measured'] is not False or ledger['automatic_edit_authorized'] is not False):
            raise ValueError('v0.21.3 exact correction ledger differs')
        archive_path = 'references/' + _V213_HISTORICAL_ARCHIVE
        if ledger['historical_restore_archive'] != {'path': archive_path, 'sha256': _V213_HISTORICAL_SHA,
                'normative_current_guidance': False, 'ordinary_lookup_returns_old_bodies': False}:
            raise ValueError('v0.21.3 historical restoration scope differs')
        raw = (Path(directory) / _V213_HISTORICAL_ARCHIVE).read_bytes()
        if _sha(raw) != _V213_HISTORICAL_SHA:
            raise ValueError('v0.21.3 compressed historical archive differs')
        hist = json.loads(gzip.decompress(raw))
        replacements = ledger['replacements']
        if (hist['schema_version'] != 1 or hist['prior_corpus_sha256'] != _V212_CORPUS_SHA
                or len(hist['records']) != 1 or len(replacements) != 1):
            raise ValueError('v0.21.3 historical correction count differs')
        ent, historic = replacements[0], hist['records'][0]
        old, new = historic['historical_record'], ent['corrected_record']
        record_sha = lambda r: _sha(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))
        identity = 'gram-v050-cardinal-definite'
        if (ent['index'] != 300 or historic['index'] != 300 or ent['id'] != identity or historic['id'] != identity
                or old['id'] != identity or new['id'] != identity or cards[300] != new or 'prior_record' in ent
                or record_sha(old) != _V213_OLD_RECORD_SHA or record_sha(new) != _V213_NEW_RECORD_SHA
                or ent['prior_record_sha256'] != _V213_OLD_RECORD_SHA or ent['corrected_record_sha256'] != _V213_NEW_RECORD_SHA
                or historic['record_sha256'] != _V213_OLD_RECORD_SHA or ent['historical_record_archive'] != archive_path
                or source_family(new['url']) != 'ibe_explainer'
                or [source_family(u) for u in new['supporting_urls']] != ['ibe_consultation', 'ibe_consultation', 'ibe_bulgarian_language_journal_research']):
            raise ValueError('v0.21.3 reviewed record, identity or source roles differ')
        prior = list(cards)
        prior[300] = old
        if (_sha(_canonical(prior)) != _V212_CORPUS_SHA or reference_ids(prior) != reference_ids(cards)
                or reference_ids([old]) != reference_ids([new]) or len(reference_ids(prior)) != 264
                or sum(bool(URL.fullmatch(c['url'])) for c in prior) != 385
                or sum(bool(URL.fullmatch(c['url'])) for c in cards) != 385):
            raise ValueError('v0.21.3 restored prior corpus or numbered references differ')
        return prior
    except (KeyError, TypeError, OSError) as exc:
        raise ValueError('v0.21.3 invalid pinned correction ledger') from exc


def _validate_v213_cardinal_correction(report, cards, topics, directory):
    """Retain the complete prior audited history, restoring one corrected record only."""
    try:
        if (report.get('edition') != _V213_EDITION
                or report.get('incremental_delta', {}).get('reviewed_cardinal_correction_epoch') is not True
                or _sha(_canonical(report)) != _V213_AUDIT_SHA):
            raise ValueError('Unreviewed v0.21.3 correction report')
        prior = restore_v213_previous_cards(cards, directory)
        oldraw = (Path(directory) / 'BERON-COVERAGE-v212.json').read_bytes()
        if (_sha(oldraw) != _V212_AUDIT_SHA
                or _sha((Path(directory) / 'TOPICS.json').read_bytes()) != _TOPICS_SHA
                or _sha((Path(directory) / 'BERON-SOURCE-CROSSWALK.json').read_bytes()) != _CROSSWALK_SHA):
            raise ValueError('v0.21.3 archived report/topic/crosswalk differs')
        old = json.loads(oldraw)
        expected_delta = {
            'previous_card_count': 667, 'previous_audit_checked_utc': old['checked_utc'],
            'previous_audit_sha256': _V212_AUDIT_SHA, 'reviewed_cardinal_correction_epoch': True,
            'correction_ledger_file': 'references/' + _V213_LEDGER, 'correction_ledger_sha256': _V213_LEDGER_SHA,
            'historical_restore_archive_file': 'references/' + _V213_HISTORICAL_ARCHIVE,
            'historical_restore_archive_sha256': _V213_HISTORICAL_SHA, 'corrected_record_count': 1,
            'new_cards': 0, 'new_reference_ids': [], 'promoted_pointer_ids': [],
            'previous_source_check_edition': '0.17.0', 'previous_audit_was_carry_forward': False,
            'method': 'Exact in-place source-supported correction; restore prior 667-card v0.21.2 bytes, then recursively verify the unchanged prior append audit. No fresh numbered navigation observation.',
        }
        expected_items = [dict(x, previous_cited_ids=x['cited_cards_or_topics_ids'], previous_delta=0)
                          for x in old['items']]
        expected_report = dict(old, edition=_V213_EDITION,
            snapshot_note='One exact source-supported in-place correction to a v0.21.2 note; retain all 667 IDs, the 30-note append lineage, numbered navigation/citation counts, topic pointers and separate crosswalk. No fresh numbered navigation metadata review, new note, promotion or completeness measurement.',
            input_sha256=dict(old['input_sha256'], **{'editorial-cards.json': _V213_CORPUS_SHA}),
            items=expected_items, previous_edition=_V212_EDITION, previous_metrics=old['metrics'],
            previous_audit_file='references/BERON-COVERAGE-v212.json', incremental_delta=expected_delta,
            navigation_snapshot_validation=dict(old['navigation_snapshot_validation'], method='reviewed_cardinal_correction_navigation_unchanged'))
        if (old['edition'] != _V212_EDITION or old['original_card_count'] != 667 or report != expected_report
                or reference_ids(prior) | reference_ids(topics) != reference_ids(cards) | reference_ids(topics)):
            raise ValueError('v0.21.3 inherited numbered navigation metadata differs')
        baseline, checked = _validate_incremental(old, prior, topics, directory)
        if baseline != old['full_navigation_baseline_edition'] or checked != old['source_navigation_snapshot_checked_utc']:
            raise ValueError('v0.21.3 inherited historical lineage differs')
        return baseline, checked
    except (KeyError, TypeError, OSError) as exc:
        raise ValueError('Invalid exact reviewed cardinal correction metadata') from exc


def _validate_incremental(report, cards, topics, directory):
    """Verify exact cumulative increments and return the full baseline edition/date."""
    marker = report.get('incremental_delta')
    if report.get('edition') == _V213_EDITION or (isinstance(marker, dict) and 'reviewed_cardinal_correction_epoch' in marker):
        return _validate_v213_cardinal_correction(report, cards, topics, directory)
    if report.get('edition') == _V212_EDITION or (isinstance(marker, dict) and 'reviewed_source_note_append_epoch' in marker):
        return _validate_v212_source_note_append(report, cards, topics, directory)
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
        external_append = delta.get('non_beron_append_unchanged') is True
        case_append = delta.get('rule_navigation_append_unchanged') is True
        technical_carry = delta.get('technical_review_carry_unchanged') is True
        if technical_carry != (report['edition']=='0.19.0') or ('technical_review_carry_unchanged' in delta and not technical_carry) or (technical_carry and not carry_forward):
            raise ValueError('invalid technical review carry marker')
        gap_append = delta.get('ledger_gap_append_unchanged') is True
        if gap_append != (report['edition']=='0.20.0') or ('ledger_gap_append_unchanged' in delta and not gap_append) or (gap_append and (carry_forward or external_append or case_append)):
            raise ValueError('invalid incremental restricted gap closure marker')
        correction211 = delta.get('in_place_correction_epoch') is True
        if correction211 != (report['edition']=='0.21.1') or ('in_place_correction_epoch' in delta and not correction211) or (correction211 and (carry_forward or external_append or case_append or gap_append)):
            raise ValueError('invalid v0.21.1 in-place correction marker')
        unchanged_check = carry_forward or external_append or case_append or gap_append or correction211
        if (case_append != (report['edition']=='0.18.0')
            or 'rule_navigation_append_unchanged' in delta and not case_append
            or case_append and (carry_forward or external_append)):
            raise ValueError('invalid incremental restricted case append marker')
        correction_epoch = delta.get('corrected_corpus_epoch') is True
        if (correction_epoch != (report['edition']=='0.17.0')
                or 'corrected_corpus_epoch' in delta and not correction_epoch
                or correction_epoch and (carry_forward or external_append or case_append)):
            raise ValueError('invalid incremental correction epoch marker')
        append_editions = {
            '0.15.0': ('0.14.0','references/BERON-COVERAGE-v140.json',6,
                       '4f0be6c02ace83709055335a5c9a67dfc095b6c4d554fa19c48b32e5b890a5d7'),
            '0.16.0': ('0.15.0','references/BERON-COVERAGE-v150.json',18,
                       '7c2bf793d2e5ad61fbc446198345681eacb50bcbe67fa85682526e3d78833353'),
        }
        append_spec = append_editions.get(report['edition'])
        if ('non_beron_append_unchanged' in delta and not external_append
            or (append_spec is not None and not external_append)
            or (external_append and (carry_forward or append_spec is None))
            or 'carry_forward_unchanged' in delta and not carry_forward
            or type(n) is not int or not 0 < n <= len(cards)
            or (n == len(cards)) != (carry_forward or correction211)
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
        previous_was_carry = (previous_delta.get('carry_forward_unchanged') is True or previous_delta.get('non_beron_append_unchanged') is True or previous_delta.get('rule_navigation_append_unchanged') is True or previous_delta.get('ledger_gap_append_unchanged') is True)
        if previous_was_carry and not unchanged_check:
            previous_check_edition = previous_delta.get('previous_source_check_edition',old['previous_edition'])
            if (delta.get('previous_audit_was_carry_forward') is not True
                or delta.get('previous_source_check_edition') != previous_check_edition
                or report['checked_utc'] <= old['checked_utc']):
                raise ValueError('incremental audit after carry-forward lineage differs')
        elif delta.get('previous_audit_was_carry_forward',False) is not previous_was_carry and not unchanged_check:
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
        if external_append:
            added = cards[n:]
            previous_edition,archive_file,expected_count,_ = append_spec
            new_consultations = report['edition']=='0.16.0'
            ibl_url = re.compile(r'https://ibl\.bas\.bg/(?:pishi_pravilno/[a-z0-9-]+/'
                + (r'|ezikovispravki/vaprosi/[a-z0-9-]+/[1-9][0-9]*/?' if new_consultations else '') + r')')
            old_verification = old['navigation_snapshot_validation']
            expected_verification = dict(old_verification, method='non_beron_append_unchanged',
                newly_verified_exact_source_ids=0, promoted_pointer_ids=0, no_fresh_source_check=True,
                independent_metadata_count_check=False, inherited_independent_metadata_count_check=True)
            inherited_check = previous_delta.get('previous_source_check_edition',old['edition']) if previous_was_carry else old['edition']
            source_check_valid = (old_verification.get('independent_metadata_count_check') is False
                and old_verification.get('inherited_independent_metadata_count_check') is True
                and old_verification.get('no_fresh_source_check') is True
                and delta.get('previous_audit_was_carry_forward') is True) if new_consultations else old_verification.get('independent_metadata_count_check') is True
            if (old['edition'] != previous_edition or prevpath != archive_file
                or delta.get('previous_source_check_edition') != inherited_check
                or not added or len(added) != expected_count
                or (new_consultations and sum(len(c.get('supporting_urls', [])) for c in added)!=1)
                or type(delta.get('appended_ibl_card_count')) is not int
                or delta['appended_ibl_card_count'] != len(added)
                or len({c['id'] for c in cards}) != len(cards)
                or any(not ibl_url.fullmatch(u) for c in added
                       for u in [c['url']] + c.get('supporting_urls', []))
                or report['checked_utc'] != old['checked_utc']
                or metrics != old['metrics'] or delta['new_reference_ids'] != []
                or delta.get('promoted_pointer_ids') != []
                or report['navigation_snapshot_validation'] != expected_verification
                or not source_check_valid
                or any(report[k] != old[k] for k in (
                    'source_navigation_snapshot_checked_utc', 'full_navigation_baseline_edition',
                    'official_data_offline', 'official_publisher_reported_scale', 'source',
                    'baseline_0_6_0_metrics', 'baseline_audit_file',
                    'cards_with_direct_beron_main_url', 'online_pointer_count',
                    'cited_cards_and_topic_ids_unmatched', 'separate_source_crosswalk'))
                or any({k:v for k,v in row.items() if k not in ('previous_delta','previous_cited_ids')}
                       != {k:v for k,v in before.items() if k not in ('previous_delta','previous_cited_ids')}
                       for row,before in zip(groups,old['items']))):
                raise ValueError('incremental IBL-only carry-forward metadata differs')
        if technical_carry:
            if (old['edition']!='0.18.0' or prevpath!='references/BERON-COVERAGE-v180.json'
                or _sha(oldraw)!='daa569d0d5e483c724c18fdceac5e12f7ec13c4701cda88bb596e2c3c35ecd91'
                or len(cards)!=626 or _sha(_canonical(cards))!=_V180_CORPUS_SHA
                or delta.get('previous_source_check_edition')!='0.17.0' or delta.get('previous_audit_was_carry_forward') is not True
                or old['incremental_delta'].get('rule_navigation_append_unchanged') is not True
                or report['navigation_snapshot_validation']!=dict(old['navigation_snapshot_validation'],method='technical_review_carry_forward_unchanged')
                or any(report[k]!=old[k] for k in ('source_navigation_snapshot_checked_utc','full_navigation_baseline_edition','official_data_offline','official_publisher_reported_scale','source','baseline_0_6_0_metrics','baseline_audit_file','cards_with_direct_beron_main_url','online_pointer_count','cited_cards_and_topic_ids_unmatched','separate_source_crosswalk'))
                or _sha((directory/'BERON-SOURCE-CROSSWALK.json').read_bytes())!=_CROSSWALK_SHA
                or any({k:v for k,v in row.items()if k not in ('previous_delta','previous_cited_ids')}!={k:v for k,v in before.items()if k not in ('previous_delta','previous_cited_ids')}for row,before in zip(groups,old['items']))):
                raise ValueError('incremental technical review exact corpus or inherited audit differs')
        if gap_append:
            _validate_v200_gap_append(report,old,cards,directory,oldraw)
        if case_append:
            _validate_v180_case_append(report,old,cards,directory,oldraw)
        previous_cards = _validate_v211_epoch(report,old,cards,directory,oldraw) if correction211 else _validate_v170_epoch(report,old,cards,directory) if correction_epoch else cards[:n]
        old_prefix = _canonical(previous_cards)
        if (_sha(old_prefix) != old['input_sha256']['editorial-cards.json']
            or old['input_sha256']['TOPICS.json'] != report['input_sha256']['TOPICS.json']):
            raise ValueError('incremental previous corpus checksum differs')
        oldcards = reference_ids(previous_cards)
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
        if (verification.get('no_fresh_source_check',False) is not unchanged_check
            or verification.get('newly_verified_exact_source_ids') != len(ids)
            or verification.get('promoted_pointer_ids',0) != len(promoted_ids)
            or verification.get('inherited_full_navigation_snapshot') is not True
            or verification.get('source_response_sha256_is_baseline') is not True):
            raise ValueError('incremental verification summary differs')
        if not unchanged_check and report['checked_utc'] <= old['checked_utc']:
            raise ValueError('incremental source check date did not advance')
        crosswalk = report.get('separate_source_crosswalk')
        if not external_append and not correction_epoch and not case_append and not technical_carry and not gap_append and not correction211 and (report['edition'] == '0.14.0' or crosswalk is not None):
            if verification.get('independent_metadata_count_check') is not True:
                raise ValueError('incremental independent metadata count check missing')
            _validate_separate_crosswalk(crosswalk,report,old,ids,oldcombined,combined_ids,cards,directory)
        baseline_edition,baseline_date = _validate_incremental(old,previous_cards,topics,directory)
        if (report.get('source_navigation_snapshot_checked_utc') != baseline_date
            or (old.get('incremental_delta') is not None and report.get('full_navigation_baseline_edition') != baseline_edition)
            or report.get('full_navigation_baseline_edition',baseline_edition) != baseline_edition):
            raise ValueError('incremental full navigation baseline differs')
        if external_append and (hashlib.sha256(oldraw).hexdigest() != append_spec[3]
                or crosswalk['sha256'] != '31baa03cd00172fc9875c1b060a36f79b49849f02509029232d2fde039436f05'):
            raise ValueError('incremental immutable prior audit/crosswalk checksum differs')
        return baseline_edition,baseline_date
    except (KeyError,TypeError,OSError) as exc:
        raise ValueError('invalid incremental audit metadata') from exc


def _validate_separate_crosswalk(crosswalk, report, old, ids, oldcombined, combined_ids, cards, directory):
    """Check the separately reviewed bridge links without counting them as canonical citations."""
    if not isinstance(crosswalk,dict) or crosswalk.get('file') != 'references/BERON-SOURCE-CROSSWALK.json':
        raise ValueError('incremental separate crosswalk metadata missing')
    raw=(directory/'BERON-SOURCE-CROSSWALK.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=crosswalk.get('sha256'):
        raise ValueError('incremental separate crosswalk checksum differs')
    record=json.loads(raw)
    observation=record['metadata_observation']
    if (record['schema_version']!=1 or record['edition']!=report['edition']
            or record['prior_card_citation_audit_edition']!=old['edition']
            or observation!=crosswalk['metadata_observation']
            or observation['source']!=report['source']
            or not re.fullmatch(r'[0-9a-f]{64}',observation['response_sha256'])
            or observation['response_sha256']==report['source_response_sha256']
            or crosswalk['included_in_standard_audit'] is not False):
        raise ValueError('incremental separate crosswalk metadata differs')
    try:
        start,end=[datetime.fromisoformat(observation['checked_date']+'T'+t).replace(tzinfo=timezone.utc) for t in observation['utc_observation_interval']]
        report_time=datetime.fromisoformat(report['checked_utc'])
        if not start<=end<=report_time or record['checked_date']!=observation['checked_date']:
            raise ValueError
    except (ValueError,TypeError):
        raise ValueError('incremental separate crosswalk observation time differs')
    for key in ('navigation_nodes','content_nodes','leaf_nodes'):
        if observation[key]!=old['metrics'][key] or observation[key]!=report['metrics'][key]:
            raise ValueError('incremental separate crosswalk denominators differ')
    for k,v in (('v130_cited_navigation_nodes','cited_cards_or_topics_ids'),('v130_cited_content_nodes','cited_content_ids'),('v130_cited_leaf_nodes','cited_leaf_ids')):
        if observation[k]!=old['metrics'][v]:
            raise ValueError('incremental separate crosswalk prior citation totals differ')
    all_ids=set(); linked=set(); known={c['id']:c for c in cards}
    for row in record['rows']:
        i=row['source_id'];targets=row['card_ids']
        if (type(i) is not int or i in all_ids or i in oldcombined
                or row['source_url']!=f'https://beron.mon.bg/rechnik/{i}'
                or row['status'] not in ('new_note','related','partial')
                or not targets or len(set(targets))!=len(targets) or not set(targets)<=known.keys()):
            raise ValueError('incremental separate crosswalk mapping differs')
        all_ids.add(i)
        if row['status']=='new_note':
            if i not in reference_ids([known[t] for t in targets]):
                raise ValueError('incremental separate crosswalk new note citation differs')
            linked.add(i)
    bridge=all_ids-linked
    if (linked!=ids or bridge&combined_ids
            or len(all_ids)!=old['metrics']['leaf_nodes']-old['metrics']['cited_leaf_ids']
            or crosswalk['reviewed_previously_uncited_terminal_ids']!=len(all_ids)
            or crosswalk['now_structured_card_ids']!=len(linked)
            or crosswalk['bridge_only_ids']!=len(bridge)
            or report['metrics']['leaf_nodes']-report['metrics']['cited_leaf_ids']!=len(bridge)):
        raise ValueError('incremental separate crosswalk must not inflate structured citations')
