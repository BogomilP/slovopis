#!/usr/bin/env python3
"""Render the local aggregate-only coverage report as a standalone offline HTML page."""
from pathlib import Path
from html import escape
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from beron_coverage import load_audit


def run(root=ROOT):
    report=load_audit(root)
    m=report['metrics']; baseline=report.get('previous_metrics',report['baseline_0_6_0_metrics']); previous=report.get('previous_edition','0.6.0'); n=m['cited_cards_or_topics_ids']; total=m['navigation_nodes']
    e=lambda v:escape(str(v),quote=True)
    def fraction(a,b):return '{}/{}'.format(a,b)
    def meter(a,b):
        q=(100*a/b) if b else 0
        return '<span class="meter"><i style="width:{:.4f}%"></i></span>'.format(q)
    rows=[]
    for r in report['items']:
        a,b = r['cited_cards_or_topics_ids'],r['navigation_nodes']
        rows.append('<tr><th scope="row"><a href="{}">{}</a><small>{}</small></th><td>{}{}<small>{} direct-card IDs</small></td><td>{}</td><td>{}</td></tr>'.format(e(r['source_url']),e(r['label_bg']),e(r['label_en']),fraction(a,b),meter(a,b),e(r['cited_cards_ids']),fraction(r['cited_content_ids'],r['content_nodes']),fraction(r['cited_leaf_ids'],r['leaf_nodes'])))
    scale=report['official_publisher_reported_scale']; cards =report['original_card_count']; topics=report['online_pointer_count']; gain=n-baseline['cited_cards_or_topics_ids']
    absent=''.join('<li>{}</li>'.format(e(x)) for x in report['limitations'])
    html='''<!doctype html><html lang="bg"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Slovopis · БЕРОН citation audit</title><style>
:root {color-scheme:light dark;--bg:#fcfbf7;--fg:#1f2933;--soft:#e9e6db;--accent:#0f766e;--muted:#505a63;--card:#fff} @media(prefers-color-scheme:dark){:root{--bg:#151c22;--fg:#e9eeee;--soft:#36454d;--accent:#5ccbbd;--muted:#bbcbce;--card:#1b252c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.58 system-ui,sans-serif}main{max-width:980px;padding:2rem 1rem;margin:auto}h1{font-size:clamp(2rem,4vw,3rem);margin:.4rem 0}h2{font-size:1.35rem;margin-top:2rem}a{color:var(--accent);overflow-wrap:anywhere}p{max-width:90ch}.kicker{color:var(--muted);text-transform:uppercase;letter-spacing:.1em;font-size:.81rem}.warning{padding:1rem;border:2px solid var(--accent);border-radius:1rem;background:var(--card);font-weight:600}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:.8rem;margin:1.25rem 0}.card{padding:1rem;border:1px solid var(--soft);border-radius:.8rem;background:var(--card)}.card strong{display:block;font-size:2rem;line-height:1.2;font-variant-numeric:tabular-nums}.card small,small{display:block;color:var(--muted);font-size:.84rem;font-weight:400}.scroll{overflow-x:auto;border:1px solid var(--soft);border-radius:.8rem}table{width:100%%;border-collapse:collapse;min-width:670px;line-height:1.4}th,td{text-align:left;padding:.8rem;border-bottom:1px solid var(--soft)}th[scope=row]{max-width:18rem}thead th{background:var(--card);font-size:.89rem}td{font-variant-numeric:tabular-nums;white-space:nowrap}.meter{display:block;height:.5rem;background:var(--soft);border-radius:.3rem;overflow:hidden;width:8rem;margin:.35rem 0}.meter i{height:100%%;display:block;background:var(--accent)}footer{border-top:1px solid var(--soft);padding-top:1rem;margin-top:2rem}code{overflow-wrap:anywhere}
</style></head><body><main><p class="kicker">Slovopis · Издание %s · Reference audit</p><nav><a href="START.html">← Начало / Start</a> · <a href="references/BERON-COVERAGE.json">JSON data</a></nav><h1>Обхват на препратките към БЕРОН</h1><p>Проверено спрямо публичната навигация на официалния източник на %s (UTC). This is a dated, offline citation audit, not a live check or a reproduction of БЕРОН.</p><div class="warning">Препратките не означават, че правилата са извлечени или покрити изцяло. Citation breadth is not extraction, coverage completeness, normative approval or writing accuracy.</div>
<div class="cards"><section class="card"><strong>%s</strong>Цитирани навигационни ID / cited public navigation IDs%s<small>%+.0f IDs vs v%s; %.1f%% source-link breadth only.</small></section><section class="card"><strong>%s</strong>Цитирани възли със собствено съдържание / content-bearing IDs<small>One node may contain many separate rules.</small></section><section class="card"><strong>%s</strong>Цитирани крайни възли / leaf IDs<small>Does not establish depth of coverage.</small></section><section class="card"><strong>%s + %s</strong>Оригинални карти и онлайн препратки<small>Independent local notes plus source pointers.</small></section></div>
<h2>Препратки по широки области / Source citations by broad area</h2><p>Card citations and topic pointers are deduplicated by exact numeric source ID. Links open the official site only if you choose to go online. No individual uncited outline or source body is reproduced here.</p><div class="scroll"><table><thead><tr><th>Област / Area</th><th>All navigation IDs cited</th><th>Content-bearing IDs cited</th><th>Leaf IDs cited</th></tr></thead><tbody>%s</tbody></table></div>
<h2>Отделен официален словник / Separate official lexicon</h2><p>БЕРОН reports about <strong>%s</strong> official word forms and <strong>%s</strong> inflection types in its <a href="%s">own project description</a>. These figures are not equivalent to counts from our open, independently licensed lexical sources. No official complete rule pages, lexicon export, audio archive, full inflection assignments, exception notes, or Q&amp;A are bundled here.</p>
<h2>Граници / Limitations</h2><ul>%s</ul><footer>Source navigation: <a href="%s">official public index</a> · offline JSON query <code>python -B scripts/bgref.py beron-coverage</code> · MCP <code>bg_beron_coverage</code></footer></main></body></html>''' % (e(report['edition']),e(report['checked_utc']),fraction(n,total),meter(n,total),gain,e(previous),100*n/total if total else 0,fraction(m['cited_content_ids'],m['content_nodes']),fraction(m['cited_leaf_ids'],m['leaf_nodes']),e(cards),e(topics),''.join(rows),'{:,}'.format(scale['approximate_official_word_forms']),e(scale['reported_inflection_types']),e(scale['source']),absent,e(report['source']))
    if report.get('incremental_delta'):
        base_date=report['source_navigation_snapshot_checked_utc'][:10]
        nnew=len(report['incremental_delta']['new_reference_ids'])
        original='This is a dated, offline citation audit, not a live check or a reproduction of БЕРОН.'
        full=report.get('full_navigation_baseline_edition',previous)
        promotions=len(report['incremental_delta'].get('promoted_pointer_ids',[]))
        chain=f'Full v{full} navigation snapshot from {base_date}; cumulative checks through archived v{previous} and current v{report["edition"]}.' if full!=previous else f'Inherited complete v{full} navigation snapshot from {base_date}.'
        pointer_label='existing topic pointer' if promotions==1 else 'existing topic pointers'
        detail=f'{chain} {nnew} newly cited exact terminal rule references verified individually in this edition; {promotions} {pointer_label} promoted to direct-card citations (no additional combined IDs). The full navigation was not re-enumerated for this edition. This is citation breadth, not a live check or reproduction of БЕРОН.'
        if report['incremental_delta'].get('previous_audit_was_carry_forward') is True:
            checked_edition=report['incremental_delta']['previous_source_check_edition']
            detail=f'Full v{full} navigation snapshot from {base_date}; cumulative checks through v{checked_edition}, preserved unchanged in archived v{previous}, then {nnew} newly cited exact terminal rule references verified individually in v{report["edition"]}. {promotions} {pointer_label} promoted to direct-card citations. The full navigation was not re-enumerated for this edition. This is citation breadth, not a live check or reproduction of БЕРОН.'
        if report['incremental_delta'].get('carry_forward_unchanged') is True:
            html=html.replace('Проверено спрямо публичната навигация на официалния източник на','Последна действителна проверка на официалните препратки:')
            detail=f'Full v{full} navigation snapshot from {base_date}; exact cumulative source checks through archived v{previous}, carried forward unchanged in retrieval-only v{report["edition"]}. No new source check, terminal references, pointer promotions, or full navigation enumeration. This is citation breadth, not a live check or reproduction of БЕРОН.'
        if report.get('separate_source_crosswalk'):
            cross=report['separate_source_crosswalk']
            detail=f'Full v{full} navigation baseline from {base_date}; cumulative checks through archived v{previous}, then {nnew} newly cited exact terminal rule references verified individually in v{report["edition"]}. An independent in-memory metadata-only count consistency check confirms the inherited denominators, not a new retained outline or source body. This is citation breadth, not a live check or reproduction of БЕРОН.'
            html=html.replace('<h2>Граници / Limitations</h2>',f'<h2>Separate source crosswalk / Отделен справочен указател</h2><p>{cross["reviewed_previously_uncited_terminal_ids"]} previously uncited terminal references reviewed; {cross["now_structured_card_ids"]} are now structured card citations and {cross["bridge_only_ids"]} are bridge-only evidence mappings. Bridge-only links are excluded from all counts above. <a href="SOURCE-CROSSWALK.html">Open the crosswalk</a> · <a href="{e(cross["file"])}">JSON data</a>.</p><h2>Граници / Limitations</h2>')
        if report['incremental_delta'].get('non_beron_append_unchanged') is True:
            html=html.replace('Проверено спрямо публичната навигация на официалния източник на','Последна действителна проверка на официалните препратки:')
            added=report['incremental_delta']['appended_ibl_card_count']
            actual_check=report["incremental_delta"]["previous_source_check_edition"]
            detail=f'Full v{full} navigation baseline from {base_date}; exact cumulative source checks and independent metadata observation through v{actual_check}, carried forward unchanged. v{report["edition"]} adds {added} IBL-only consultation cards; no new БЕРОН source check, metadata count check, citation IDs, pointer promotions or enumeration. The separate v{actual_check} crosswalk is inherited unchanged. This is citation breadth, not a live check or reproduction of БЕРОН.'
        if report['incremental_delta'].get('corrected_corpus_epoch') is True:
            html=html.replace('Проверено спрямо публичната навигация на официалния източник на','Последна целева проверка на новата официална препратка:')
            detail=f'Full v{full} navigation baseline from {base_date}; v{previous} historical corpus is recovered byte-for-byte before validating its audit. v{report["edition"]} has two reviewed editorial corrections, fourteen original added notes and one newly cited exact nonterminal reference (/840), individually checked. There is no new independent full-navigation count, no new terminal citation or pointer promotion. The separate v0.14.0 crosswalk is inherited unchanged. This is citation breadth, not a live check or reproduction of БЕРОН.'
        if report['incremental_delta'].get('rule_navigation_append_unchanged') is True:
            html=html.replace('Проверено спрямо публичната навигация на официалния източник на','Последна действителна целева проверка на препратка:')
            detail=f'Full v{full} navigation baseline from {base_date}; independent metadata count observation through v0.14.0 and targeted nonterminal /840 verification in archived v0.17.0 are unchanged. v{report["edition"]} adds 12 original source-reviewed case notes, including one verified official lexical example outside this audit; no new numbered rule-navigation reference, terminal citation, pointer promotion or full metadata count. The separate v0.14.0 crosswalk is inherited unchanged. This is citation breadth, not a live check or reproduction of БЕРОН.'
        if report['incremental_delta'].get('technical_review_carry_unchanged') is True:
            detail=f'Full v{full} navigation baseline from {base_date}; exact v0.18 card corpus and dated audit carried forward. Independent metadata count through v0.14.0 and targeted /840 verification in v0.17.0 remain the last such observations. v{report["edition"]} adds a separate local fact-review checklist, not new numbered rule-navigation references or a fresh count. The separate v0.14.0 crosswalk is inherited unchanged. This is citation breadth, not a live check or reproduction of БЕРОН.'
        if report['incremental_delta'].get('ledger_gap_append_unchanged') is True:
            html=html.replace('Проверено спрямо публичната навигация на официалния източник на','Последна действителна целева проверка на препратка:')
            detail=f'Full v{full} navigation baseline from {base_date}; independent metadata count through v0.14.0 and targeted /840 verification in v0.17.0 remain the last such observations. v0.19 carried forward the exact 626-note corpus; v{report["edition"]} preserves that prefix and adds 11 IBE source-reviewed case notes addressing 10 selected local checklist gaps. No new numbered rule-navigation references, pointer promotions or fresh count. The separate v0.14.0 crosswalk is inherited unchanged. This is citation breadth, not a live check or reproduction of БЕРОН.'
        if report['incremental_delta'].get('in_place_correction_epoch') is True:
            html=html.replace('Проверено спрямо публичната навигация на официалния източник на','Последна действителна целева проверка на номер на препратка:')
            detail=f'Full v{full} navigation baseline from {base_date}; independent metadata count through v0.14.0 and targeted /840 numbered-reference verification in v0.17.0 remain the last such observations. v0.21.0 inherited exact v0.20.0 knowledge; v{report["edition"]} makes two in-place corrections using existing official /491 and /540 rules. No added cards, numbered navigation IDs, pointer promotions or fresh navigation metadata count. One more card now has a primary official БЕРОН URL, not a new cited ID. The separate v0.14.0 crosswalk is inherited unchanged. See CORRECTION-EPOCH-v211.json for source conflict, current corrected records and explicitly archival restoration provenance. This is citation breadth, not a live check or reproduction of БЕРОН.'
        html=html.replace(original,e(detail))
    (Path(root)/'BERON-COVERAGE.html').write_text(html,encoding='utf-8')

if __name__=='__main__':run()
