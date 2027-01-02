"""Finite local evidence checklist, separate from publisher navigation or a complete rule ledger."""
from pathlib import Path
import hashlib,json,unicodedata
from collections import Counter,defaultdict
from functools import lru_cache
from source_authority import source_family
from beron_coverage import load_audit,reference_ids,knowledge_edition
ROOT=Path(__file__).resolve().parents[1]
CHECKS_SHA='62fe9cf4ae82093919496d81431e47fc046283535b28306d8c1bbb4ea1d7b8df'
CARDS_SHA='c2657809d9dd0094ced11a956a252d87fb835506c7e9f4a2ef544d45e1d6f760'
V211_CARDS_SHA='21dc0b8e02818ecfbb347f20b6202251c27da64bbbcf8e2de236b24eac5ef7f8'
V211_LEDGER_SHA='25664af6d3227f644461b9b262b5329dbebc20845cbbf18b2d7c325587eb568d'
V200_MATRIX_SHA='e293acb534ce8ba1538375e2706604b6f3aeb4007a73d5fb84541aa677583deb'
V211_LEDGER='CORRECTION-EPOCH-v211.json'
V211_HISTORICAL_ARCHIVE='HISTORICAL-RESTORE-v211.json.gz'
V211_HISTORICAL_ARCHIVE_SHA='6f56a1f2c801a5619689f47fa38102753513d89b139e481c96b33b61790610d1'
V211_INPUTS={'LANGUAGE-COVERAGE.json':'4ac48e21085488b0be685163d7b05c4a8e3f4c9dab3b0fcaa2a47bc95e2cf409','AUTHORITY-SOURCES.json':'b565c9efc0cad2244899b5390cec36b8982c5e070009936cb2eb13e43aeaeba7','BERON-COVERAGE.json':'242fdbadcdbc60b0662e014d7ac8716ee0787e67289681ae7e2fae232e7be644'}
STATES={'explicit_selected_fact':'A local original note explicitly addresses this selected scoped distinction; not every exception.',
        'related_only':'Linked context or a related local distinction; exact question not independently resolved here.',
        'source_checked_gap':'Targeted authoritative source checks identify a concrete fact/case not explicitly served by the current original cards. Candidate for independent authoring and validation, not a local verdict.',
        'uncertain':'Specific remaining question/exception needs source and context adjudication; no normative answer asserted.',
        'external_dataset_missing':'Required official bulk resource is not bundled or established reusable; separate from individual rule coverage.'}
FILES=('editorial-cards.json','TOPICS.json','LANGUAGE-COVERAGE.json','AUTHORITY-SOURCES.json','BERON-COVERAGE.json','BERON-SOURCE-CROSSWALK.json','FACT-REVIEW-CHECKS.json','FACT-CLOSURE-v200.json','MORPHOSYNTAX-AUTHORITY-AUDIT.json','V200-EDITORIAL-REVIEW.json')
def _sha(b):return hashlib.sha256(b).hexdigest()
PINNED={'FACT-CLOSURE-v200.json':'0a2bd38f21428814963f3887daff40b68422942ed6d169c5e3a517c10a47e8f4',
 'MORPHOSYNTAX-AUTHORITY-AUDIT.json':'577396212e96e23169c91680f3edbca5285c0480fdac41a499cf481627697d5d',
 'V200-EDITORIAL-REVIEW.json':'ca58ad6d1400b45a1d19096e42f01ffe076f3deb51fe6f76c148429428d566a6',
 'FACT-REVIEW-CHECKS-v190.json':'361fbd90eaf9a44dd8b276d658e0bd99c94ac8625366cad607a21ef50ff1bab5',
 'FACT-COVERAGE-v190.json':'3dd781187203524e8d1ef1da6597c8ac5f32f5c4e74d0cec084ac58334bb9a29'}
def _validate_closure(R,d,digest,cards,checklist):
 for k,h in PINNED.items():
  if _sha((R/k).read_bytes())!=h:raise ValueError('Pinned closure or independent authority evidence differs: '+k)
 previous=json.loads((R/'FACT-REVIEW-CHECKS-v190.json').read_bytes());matrix=json.loads((R/'FACT-COVERAGE-v190.json').read_bytes())
 closure=d['FACT-CLOSURE-v200.json'];editorial=d['V200-EDITORIAL-REVIEW.json'];domains=d['MORPHOSYNTAX-AUTHORITY-AUDIT.json']
 canon=lambda rows:(json.dumps(rows,ensure_ascii=False,indent=2)+'\n').encode()
 flatten=lambda x:{c['id']:c for t in x['themes']for c in t['checks']}
 old,new=flatten(previous),flatten(checklist);rows=closure['closed_selected_checks'];ids={r['check_id']for r in rows}
 if (set(old)!=set(new) or len(old)!=102 or len(rows)!=10 or len(ids)!=10
  or ids!={i for i,c in old.items()if c['status']=='source_checked_gap'}
  or ids!={i for i in old if old[i]!=new[i]}
  or closure['schema_version']!=1 or closure['edition']!='0.20.0' or closure['prior_edition']!='0.19.0'
  or closure['prior_card_count']!=626 or closure['current_card_count']!=637 or closure['prior_corpus_sha256']!=_sha(canon(cards[:626]))
  or closure['current_corpus_sha256']!=CARDS_SHA or closure['prior_checklist_sha256']!=PINNED['FACT-REVIEW-CHECKS-v190.json']
  or closure['current_checklist_sha256']!=CHECKS_SHA or closure['prior_matrix_sha256']!=PINNED['FACT-COVERAGE-v190.json']
  or closure['editorial_review_sha256']!=PINNED['V200-EDITORIAL-REVIEW.json'] or matrix['edition']!='0.19.0'
  or matrix['counts']['check_statuses']!={'explicit_selected_fact':65,'related_only':5,'source_checked_gap':10,'uncertain':19,'external_dataset_missing':3}
  or closure['appended_card_ids']!=[c['id']for c in cards[626:]]):raise ValueError('Exact prior selected-check closure differs')
 byid={c['id']:c for c in cards};allnew=[]
 for z in rows:
  i=z['check_id'];a,b=old[i],new[i];newids=z['new_card_ids'];allnew.extend(newids)
  urls=list(dict.fromkeys(u for ident in newids for u in [byid[ident]['url'],*byid[ident].get('supporting_urls',[])]))
  if (z['prior_check']!=a or z['current_check']!=b or b['status']!='explicit_selected_fact'
   or b['card_ids']!=a['card_ids']+newids or b['additional_source_urls']!=a['additional_source_urls']
   or set(z['exact_new_source_urls'])!=set(urls) or set(urls)!=set(a['additional_source_urls'])
   or newids!=[c['card_id']for c in editorial['notes']if c['check_id']==i]):raise ValueError('Unreviewed case closure: '+i)
 if sorted(allnew)!=sorted(closure['appended_card_ids']) or len(set(allnew))!=11:raise ValueError('Closure card membership differs')
 if domains['edition']!='0.20.0' or [x['id']for x in domains['domains']]!=['official-inflection-types','grammatical-dictionary-2025','verb-types-study-2024','independent-local-morphology','syntax-and-valency','normative-rule-fact-inventory']:raise ValueError('Authority domain inventory differs')
 m=json.loads((R.parent/'data/manifest.json').read_bytes());a,b,c,dom,sy,facts=domains['domains'];su=m['supplements'];st=m['stats'];sources=dom['sources']
 counts=[(st['unimorph_rows'],st['unimorph_lemmas']),(su['multext-bg']['unique_rows'],su['multext-bg']['unique_raw_lemma_strings']),(su['apertium-bg']['unique_finite_rows'],su['apertium-bg']['unique_source_lexical_strings']),(st['wiktionary_form_rows'],st['wiktionary_headword_strings'])]
 actual=[(x['count'],x[next(k for k in x if k.startswith('distinct_'))])for x in sources]
 if actual!=counts or sy['local_independent_bvfl_frame_description_rows']!=su['bvfl']['frame_description_rows'] or sy['local_independent_bvfl_source_lemma_strings']!=su['bvfl']['distinct_source_lemma_strings'] or a['complete_official_type_assignments_bundled'] or a['complete_official_paradigm_export_bundled'] or b['rights_basis']['redistributed'] or b['rights_basis']['reuse_license_verified'] or b['final_edition_inflection_type_total_verified'] is not None or c['final_2025_verb_type_total_verified'] is not None or sy['published_complete_syntax_denominator_verified'] is not None or facts['official_total_fact_denominator'] is not None or facts['official_factual_completeness_measured']:raise ValueError('Independent morphology/authority provenance differs')
 return rows,domains['domains']
def make_matrix(root=ROOT):
 root=Path(root);edition=knowledge_edition(root)
 if edition=='0.21.3':return _make_v213_fact_matrix(root)
 if edition=='0.21.2':return _make_v212_fact_matrix(root)
 return _make_legacy_matrix(root,edition)


def _make_legacy_matrix(root,edition,historical_raw=None,historical_audit=None,historical_epoch='0.21.2'):
 R=root/'references';corrected=edition=='0.21.1'
 files=FILES+((V211_LEDGER,'FACT-COVERAGE-v200.json','FACT-REVIEW-CHECKS-v200.json') if corrected else ())
 if historical_raw is None:
  if historical_audit is not None:raise ValueError('Historical audit without exact historical inputs')
  raw={f:(R/f).read_bytes() for f in files}
 else:
  if (edition!='0.21.1' or historical_epoch not in ('0.21.2','0.21.3')
   or knowledge_edition(root)!=historical_epoch or set(historical_raw)!=set(files)
   or historical_audit is None or historical_audit!=json.loads(historical_raw['BERON-COVERAGE.json'])
   or _sha(historical_raw['BERON-COVERAGE.json'])!=V211_INPUTS['BERON-COVERAGE.json']):raise ValueError('Invalid exact historical fact replay inputs')
  raw=historical_raw
 digest={f:_sha(b)for f,b in raw.items()};d={f:json.loads(b)for f,b in raw.items()}
 current_sha=V211_CARDS_SHA if corrected else CARDS_SHA
 if edition not in ('0.20.0','0.21.1') or digest['FACT-REVIEW-CHECKS.json']!=CHECKS_SHA or digest['editorial-cards.json']!=current_sha:raise ValueError('Unreviewed fact-checklist edition or corpus; regenerate through a reviewed release.')
 cards=d['editorial-cards.json'];byid={c['id']:c for c in cards};scope=d['LANGUAGE-COVERAGE.json'];authority=d['AUTHORITY-SOURCES.json'];audit=load_audit(root) if historical_audit is None else historical_audit;cross=d['BERON-SOURCE-CROSSWALK.json'];checklist=d['FACT-REVIEW-CHECKS.json'];m=audit['metrics']
 if len(cards)!=len(byid) or len(cards)!=637 or authority['corpus_sha256']!=current_sha or authority['counts']['cards']!=637 or scope['edition']!=edition or audit['edition']!=edition or checklist['baseline_edition']!='0.19.0':raise ValueError('Coverage inputs are stale')
 prior_cards=cards;errata=[]
 if corrected:
  from beron_coverage import restore_v211_previous_cards
  if any(digest[k]!=h for k,h in V211_INPUTS.items()):raise ValueError('Corrected scope, authority or navigation source metadata differs')
  if digest[V211_LEDGER]!=V211_LEDGER_SHA or digest['FACT-COVERAGE-v200.json']!=V200_MATRIX_SHA or digest['FACT-REVIEW-CHECKS-v200.json']!=CHECKS_SHA:raise ValueError('Correction ledger or historical fact snapshot differs')
  digest[V211_HISTORICAL_ARCHIVE]=_sha((R/V211_HISTORICAL_ARCHIVE).read_bytes())
  if digest[V211_HISTORICAL_ARCHIVE]!=V211_HISTORICAL_ARCHIVE_SHA:raise ValueError('Historical correction archive differs')
  prior_cards=restore_v211_previous_cards(cards,R)
  canon=lambda rows:(json.dumps(rows,ensure_ascii=False,indent=2)+'\n').encode()
  if _sha(canon(prior_cards))!=CARDS_SHA:raise ValueError('Restored v0.20 closure corpus differs')
  change=d[V211_LEDGER];errata=change['replacements'];archive=d['FACT-COVERAGE-v200.json']
  historical_record_sha=lambda r:_sha(json.dumps(r,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode())
  historical_archive={'path':'references/'+V211_HISTORICAL_ARCHIVE,'sha256':V211_HISTORICAL_ARCHIVE_SHA,'normative_current_guidance':False,'ordinary_lookup_returns_old_bodies':False}
  if change['historical_restore_archive']!=historical_archive or [r['index']for r in errata]!=[170,501] or any(r['corrected_record']!=cards[r['index']] or 'prior_record' in r or r['prior_record_sha256']!=historical_record_sha(prior_cards[r['index']]) or r['historical_record_archive']!=historical_archive['path'] for r in errata) or archive['counts']['original_notes']!=637 or archive['counts']['review_checks']!=102:raise ValueError('Exact reviewed correction records differ')
 closure,domains=_validate_closure(R,d,digest,prior_cards,checklist)
 if corrected and closure!=archive['closure']:raise ValueError('Correction epoch must preserve all ten historical closures')
 sc=defaultdict(list)
 for key,g in scope['groups'].items():
  for ident in g['card_ids']:
   if ident not in byid:raise ValueError('Invalid scope card ID')
   sc[ident].append(key)
 inventory=[{'kind':'original_note','id':c['id'],'title_bg':c['title'],'scopes':sc[c['id']],'source_family':source_family(c['url']),'primary_url':c['url'],'supporting_urls':c.get('supporting_urls',[]),'descriptive_scope':'descriptive' in c.get('authority','').lower(),'numbered_beron_reference_ids':sorted(reference_ids([c])),'evidence_depth':'independent_note_not_full_source'}for c in cards]
 if {x['id']for x in inventory if not x['scopes']}!={'preface','citation','home'} or any(x['source_family']=='unclassified'for x in inventory):raise ValueError('Scope inventory differs')
 roots={x['root_id']:x for x in audit['items']};bridge=[x for x in cross['rows']if x['status']!='new_note'];structured=reference_ids(cards)|reference_ids(d['TOPICS.json']);bridge_ids={x['source_id']for x in bridge}
 if len(structured)!=m['cited_cards_or_topics_ids'] or len(bridge_ids)!=20 or bridge_ids&structured:raise ValueError('Bridge/citation inventory differs')
 bridge_by=Counter(max(k for k in roots if k<=i)for i in bridge_ids);navigation=[]
 for rid,x in roots.items():
  missing_terminal=x['leaf_nodes']-x['cited_leaf_ids'];missing_nav=x['navigation_nodes']-x['cited_cards_or_topics_ids'];missing_content=x['content_nodes']-x['cited_content_ids']
  if bridge_by[rid]!=missing_terminal:raise ValueError('Bridge counts do not account for terminal deficit in the inherited root intervals')
  navigation.append({'root_id':rid,'source_url':x['source_url'],'label_bg':x['label_bg'],'label_en':x['label_en'],'observed_navigation':x['navigation_nodes'],'structured_navigation':x['cited_cards_or_topics_ids'],'observed_content':x['content_nodes'],'structured_content':x['cited_content_ids'],'observed_terminal':x['leaf_nodes'],'structured_terminal':x['cited_leaf_ids'],'bridge_only_terminal':bridge_by[rid],'uncited_navigation':missing_nav,'uncited_content':missing_content,'uncited_nonterminal_navigation':missing_nav-missing_terminal,'uncited_navigation_only':missing_nav-missing_content,'bridge_only_source_ids':sorted(i for i in bridge_ids if max(k for k in roots if k<=i)==rid)})
 themes=[];seen=set();counts=Counter();themeids=set()
 for theme in checklist['themes']:
  if theme['id'] in themeids or theme['scope'] not in scope['groups']:raise ValueError('Duplicate or invalid review theme')
  themeids.add(theme['id']);checks=[]
  for c in theme['checks']:
   state=c['status'];ids=c['card_ids'];additional=c['additional_source_urls'];i=c['id']
   if i in seen or state not in STATES or not c['question_bg'].strip() or len(set(ids))!=len(ids) or not set(ids)<=byid.keys() or (state in ('explicit_selected_fact','related_only','source_checked_gap') and not ids) or (state=='source_checked_gap' and not additional) or any(source_family(u)=='unclassified'for u in additional):raise ValueError('Malformed or unsupported review check: '+i)
   seen.add(i);counts[state]+=1
   refs=list(dict.fromkeys(u for ident in ids for u in [byid[ident]['url'],*byid[ident].get('supporting_urls',[])]))
   checks.append({'kind':'review_check','theme_id':theme['id'],'scope':theme['scope'],**c,'local_note_source_urls':refs,'depth_notice':STATES[state]})
  themes.append({'kind':'review_theme','id':theme['id'],'scope':theme['scope'],'title_bg':theme['title_bg'],'checks':checks,'check_statuses':dict(Counter(c['status']for c in checks))})
 expected={'explicit_selected_fact':75,'related_only':5,'source_checked_gap':0,'uncertain':19,'external_dataset_missing':3}
 if len(themes)!=34 or {k:counts[k]for k in STATES}!=expected or len(seen)!=102:raise ValueError('Unreviewed checklist state inventory')
 matrix={'schema_version':1,'edition':edition,'baseline_edition':'0.20.0' if corrected else '0.19.0','reviewed_date':checklist['reviewed_date'],'status':checklist['status'],'method':checklist['method'],'official_factual_completeness_measured':False,'official_total_fact_denominator':None,'automatic_edit_authorized':False,'normative_correctness_assessed':False,'requires_context_verification':True,'new_numbered_navigation_source_check':False,'input_sha256':digest,'status_definitions':STATES,'counts':{'original_notes':len(cards),'scoped_notes':sum(bool(x['scopes'])for x in inventory),'orientation_notes':sum(not x['scopes']for x in inventory),'descriptive_notes':authority['counts']['cards_marked_descriptive'],'topics':len(d['TOPICS.json']),'themes':len(themes),'review_checks':len(seen),'check_statuses':expected,'structured_source_occurrences':authority['counts']['structured_main_and_supporting_occurrences'],'distinct_structured_source_urls':authority['counts']['distinct_structured_urls']},'navigation_summary':{'source':audit['source'],'full_navigation_baseline_utc':audit['source_navigation_snapshot_checked_utc'],'last_targeted_numbered_check_utc':audit['checked_utc'],'last_targeted_numbered_check_edition':'0.17.0','last_independent_metadata_count_edition':'0.14.0','observed_navigation':m['navigation_nodes'],'structured_navigation':m['cited_cards_or_topics_ids'],'observed_content':m['content_nodes'],'structured_content':m['cited_content_ids'],'observed_terminal':m['leaf_nodes'],'structured_terminal':m['cited_leaf_ids'],'bridge_only_terminal':len(bridge_ids),'uncited_navigation':m['navigation_nodes']-m['cited_cards_or_topics_ids'],'uncited_nonterminal_navigation':sum(x['uncited_nonterminal_navigation']for x in navigation),'uncited_content':m['content_nodes']-m['cited_content_ids'],'uncited_navigation_only':sum(x['uncited_navigation_only']for x in navigation),'terminal_structured_or_bridge':m['cited_leaf_ids']+len(bridge_ids),'interpretation':'Dated publisher navigation observations and existing locally reviewed bridges. All observed terminal destinations have a structured locator or selective bridge, but neither a locator nor a bridge establishes complete individual rule facts or exceptions.'},'official_data_offline':audit['official_data_offline'],'navigation_roots':navigation,'authority_families':authority['families'],'themes':themes,'inventory':inventory,'closure':closure,'authority_domains':domains,'closure_summary':{'prior_source_checked_gap_count':10,'closed_selected_checks':10,'new_original_notes':11,'unresolved_related_or_external_checks':27,'interpretation':'All ten previously recorded source-checked local questions now have explicit scoped notes. Remaining 27 are uncertain, related-only or missing an official external dataset. Not a complete official fact census.'},'limitations':['The checklist counts named local review questions, not all official rule atoms or a percent of Bulgarian-language knowledge. A topic can contain multiple rules, exceptions, and productive lexical instances.','The ten v0.19 source-checked gaps are now explicitly addressed by scoped original notes; this closes a local review queue, not all official grammar. Publisher morphology counts, historical research and bundled descriptive data have different units.','Related and uncertain entries do not warrant corrections. The current reference cannot establish correctness from a match, source label, or absence.','No whole official dictionary, pronunciation archive, editorial body, official full rule inventory or unlicensed dataset is reconstructed. The actual complete authoritative fact denominator is unknown.']}
 if corrected:
  matrix['errata']=errata
  matrix['correction_summary']={'prior_release':'0.21.0','prior_knowledge_edition':'0.20.0','in_place_corrections':len(errata),'new_original_notes':0,'new_check_closures':0,'historical_restore_archive':historical_archive,'source_precedence':'Official Ministry/БЕРОН codified rules precede consultation clarification and scholarly commentary. Conflicts are expressly identified, not normative support.','interpretation':'Two corrections retain the same 637 note IDs, 102 parent checks and ten historical closures. Not a new completeness measurement or authorization to edit text.'}
 return matrix
# Exact draft source-note append. The final matrix hash remains unset until ordinary generation and review.
_V212_FACT_LEDGER='FACT-SOURCE-NOTE-APPEND-v212.json'
_V212_FACT_LEDGER_SHA='44b29f1e984572ed07380a3cced08bf0054c894b8bad983c79d9c4afc2349955'
_V212_FACT_MATRIX_SHA='45abe4cb535ab9e67f52d4be5805706a63fec6dd2c4459ece1601fd07c629a81'
_V212_FACT_PRIOR_MATRIX_SHA='a71301d89610fc5511f2b651754ec630d57878b871362d2fd5edb2103c0ae2c6'
_V212_FACT_SCOPE_SHA='f7a9bf27a26c33ff5be03bbd0440c8aeaa921aef871b2c5853d1e62273ba25e1'
_V212_FACT_AUTHORITY_SHA='37fa65d1aefa52fe4143384141576e321944e88cf6a26e107acecd18e22aadf4'


def _make_v212_fact_matrix(root,historical_inputs=None,historical_audit=None):
 from beron_coverage import _canonical, _V212_CORPUS_SHA, _V212_SUFFIX_SHA, _V212_LEDGER_SHA, _V212_AUDIT_SHA
 R=root/'references'
 if historical_inputs is None:
  if knowledge_edition(root)!='0.21.2' or historical_audit is not None:raise ValueError('Invalid source-note fact append edition')
  audit=load_audit(root)  # verifies exact new BERON report and unchanged recursive predecessor first
 else:
  if (knowledge_edition(root)!='0.21.3' or set(historical_inputs)!={'editorial-cards.json','LANGUAGE-COVERAGE.json','AUTHORITY-SOURCES.json','BERON-COVERAGE.json','data/manifest.json'}
   or historical_audit is None or historical_audit!=json.loads(historical_inputs['BERON-COVERAGE.json'])):raise ValueError('Invalid exact historical v212 fact replay')
  audit=historical_audit
 legacy_files=FILES+(V211_LEDGER,'FACT-COVERAGE-v200.json','FACT-REVIEW-CHECKS-v200.json')
 archive_names={'LANGUAGE-COVERAGE.json':'LANGUAGE-COVERAGE-v211.json','AUTHORITY-SOURCES.json':'AUTHORITY-SOURCES-v211.json','BERON-COVERAGE.json':'BERON-COVERAGE-v211.json'}
 extra=('FACT-COVERAGE-v211.json',*archive_names.values(),'REVIEWED-SOURCE-NOTE-APPEND-v212.json',_V212_FACT_LEDGER)
 raw={f:(R/f).read_bytes() for f in legacy_files+extra}
 if historical_inputs is not None:
  for f in ('editorial-cards.json','LANGUAGE-COVERAGE.json','AUTHORITY-SOURCES.json','BERON-COVERAGE.json'):raw[f]=historical_inputs[f]
 digest={f:_sha(b)for f,b in raw.items()};d={f:json.loads(b)for f,b in raw.items()}
 ledger=d[_V212_FACT_LEDGER];cards=d['editorial-cards.json'];prior=cards[:637];suffix=cards[637:]
 if (digest[_V212_FACT_LEDGER]!=_V212_FACT_LEDGER_SHA or ledger['edition']!='0.21.2' or ledger['previous_edition']!='0.21.1'
  or digest['FACT-COVERAGE-v211.json']!=_V212_FACT_PRIOR_MATRIX_SHA
  or digest['editorial-cards.json']!=_V212_CORPUS_SHA or _sha(_canonical(prior))!=V211_CARDS_SHA
  or _sha(_canonical(suffix))!=_V212_SUFFIX_SHA or len(cards)!=667 or len({c['id']for c in cards})!=667
  or [c['id']for c in suffix]!=ledger['appended_card_ids']
  or digest['LANGUAGE-COVERAGE.json']!=_V212_FACT_SCOPE_SHA or digest['AUTHORITY-SOURCES.json']!=_V212_FACT_AUTHORITY_SHA
  or digest['BERON-COVERAGE.json']!=_V212_AUDIT_SHA or digest['REVIEWED-SOURCE-NOTE-APPEND-v212.json']!=_V212_LEDGER_SHA
  or digest['FACT-REVIEW-CHECKS.json']!=CHECKS_SHA):raise ValueError('Exact reviewed fact append pins differ')
 for f,expected in ledger['current_inputs'].items():
  actual=_sha((root/f).read_bytes() if historical_inputs is None else historical_inputs[f])if f=='data/manifest.json'else digest[f]
  if actual!=expected:raise ValueError('Fact append current input differs: '+f)
 if any(digest[archive]!=V211_INPUTS[name]for name,archive in archive_names.items()):
  raise ValueError('Fact append exact v0.21.1 predecessor inputs differ')
 replay={f:raw[f]for f in legacy_files}
 replay['editorial-cards.json']=_canonical(prior)
 for name,archive in archive_names.items():replay[name]=raw[archive]
 historical=_make_legacy_matrix(root,'0.21.1',replay,d['BERON-COVERAGE-v211.json'],historical_epoch='0.21.2' if historical_inputs is None else '0.21.3')
 if (historical!=d['FACT-COVERAGE-v211.json'] or historical['counts']['review_checks']!=102
  or len(historical['closure'])!=10):raise ValueError('Fact append historical matrix replay differs')
 scope=d['LANGUAGE-COVERAGE.json'];authority=d['AUTHORITY-SOURCES.json'];byid={c['id']:c for c in cards};sc=defaultdict(list)
 if (scope['edition']!='0.21.2' or authority['edition']!='0.21.2' or audit['edition']!='0.21.2'
  or authority['corpus_sha256']!=_V212_CORPUS_SHA):raise ValueError('Fact append generated scope or authority stale')
 for k,g in scope['groups'].items():
  for ident in g['card_ids']:
   if ident not in byid:raise ValueError('Invalid fact append scope ID')
   sc[ident].append(k)
 inventory=[{'kind':'original_note','id':c['id'],'title_bg':c['title'],'scopes':sc[c['id']],'source_family':source_family(c['url']),'primary_url':c['url'],'supporting_urls':c.get('supporting_urls',[]),'descriptive_scope':'descriptive' in c.get('authority','').lower(),'numbered_beron_reference_ids':sorted(reference_ids([c])),'evidence_depth':'independent_note_not_full_source'}for c in cards]
 if (inventory[:637]!=historical['inventory'] or any(x['scopes']!=['grammar']for x in inventory[637:])
  or any(x['source_family']=='unclassified'for x in inventory)):raise ValueError('Fact append scope or historical inventory differs')
 urls=[u for c in cards for u in [c['url'],*c.get('supporting_urls',[])]]
 if (authority['counts']!={'cards':667,'structured_main_and_supporting_occurrences':len(urls),'distinct_structured_urls':len(set(urls)),'cards_marked_descriptive':sum(x['descriptive_scope']for x in inventory)}
  or any(source_family(u)=='unclassified'for u in urls)):raise ValueError('Fact append authority census differs')
 counts=dict(historical['counts'],original_notes=len(cards),scoped_notes=sum(bool(x['scopes'])for x in inventory),orientation_notes=sum(not x['scopes']for x in inventory),descriptive_notes=authority['counts']['cards_marked_descriptive'],structured_source_occurrences=authority['counts']['structured_main_and_supporting_occurrences'],distinct_structured_source_urls=authority['counts']['distinct_structured_urls'])
 if counts!=ledger['expected_counts']:raise ValueError('Fact append exact inventory counts differ')
 digest[V211_HISTORICAL_ARCHIVE]=_sha((R/V211_HISTORICAL_ARCHIVE).read_bytes())
 if digest[V211_HISTORICAL_ARCHIVE]!=V211_HISTORICAL_ARCHIVE_SHA:raise ValueError('Fact append inherited restoration archive differs')
 digest['data/manifest.json']=ledger['current_inputs']['data/manifest.json']
 return dict(historical,edition='0.21.2',baseline_edition='0.21.1',input_sha256=digest,counts=counts,authority_families=authority['families'],inventory=inventory,source_note_append_summary={'prior_edition':'0.21.1','source_snapshot':ledger['source_snapshot'],'new_original_notes':30,'new_review_questions':0,'new_check_closures':0,'retained_review_questions':102,'retained_historical_closures':10,'new_numbered_navigation_source_check':False,'official_factual_completeness_measured':False,'automatic_edit_authorized':False,'interpretation':'Thirty independently source-reviewed ordinary notes extend the local inventory. The 102 selected historical questions and ten historical closures are preserved without reassessment or new closure claims; the overall authoritative fact denominator remains unknown.'})


_V213_FACT_LEDGER='FACT-CARDINAL-CORRECTION-v213.json'
_V213_FACT_LEDGER_SHA='f8141ae9d4919889e72fdee4c7cba458ab0d1bc99c7cab34bde9483ac41ca998'
_V213_FACT_MATRIX_SHA='ad8b6dac4261cfbea4bff27ab6de5fe2268c25ffd6c134a5099e2579f0afdda6'  # pin only after actual generation and independent artifact review


def _make_v213_fact_matrix(root):
 from beron_coverage import _canonical,restore_v213_previous_cards,_V212_CORPUS_SHA,_V212_SUFFIX_SHA
 R=root/'references'
 if knowledge_edition(root)!='0.21.3':raise ValueError('Invalid cardinal fact correction edition')
 audit=load_audit(root)  # exact v213 and recursive v212 BERON lineage verified first
 ledger_raw=(R/_V213_FACT_LEDGER).read_bytes()
 if _sha(ledger_raw)!=_V213_FACT_LEDGER_SHA:raise ValueError('Cardinal fact correction ledger differs')
 ledger=json.loads(ledger_raw)
 if (ledger['schema_version']!=1 or ledger['edition']!='0.21.3' or ledger['previous_edition']!='0.21.2'
  or ledger['previous_matrix']!='references/FACT-COVERAGE-v212.json' or ledger['new_original_notes']!=0
  or ledger['new_review_questions']!=0 or ledger['new_check_closures']!=0
  or ledger['retained_review_questions']!=102 or ledger['retained_historical_closures']!=10
  or ledger['official_factual_completeness_measured'] or ledger['automatic_edit_authorized']):raise ValueError('Cardinal fact correction scope differs')
 archives={f:(R/f).read_bytes() for f in ledger['previous_inputs']}
 current={f:((root/f)if f=='data/manifest.json'else(R/f)).read_bytes() for f in ledger['current_inputs']}
 if ({f:_sha(b)for f,b in archives.items()}!=ledger['previous_inputs'] or {f:_sha(b)for f,b in current.items()}!=ledger['current_inputs']
  or _sha(archives['FACT-COVERAGE-v212.json'])!=_V212_FACT_MATRIX_SHA):raise ValueError('Cardinal fact correction current or historical input differs')
 cards=json.loads(current['editorial-cards.json']);prior=restore_v213_previous_cards(cards,R)
 if (_sha(_canonical(prior))!=_V212_CORPUS_SHA or _sha(_canonical(cards[637:]))!=_V212_SUFFIX_SHA
  or len(cards)!=667 or [x['id']for x in cards]!=[x['id']for x in prior]):raise ValueError('Cardinal fact correction corpus lineage differs')
 replay={'editorial-cards.json':_canonical(prior),'LANGUAGE-COVERAGE.json':archives['LANGUAGE-COVERAGE-v212.json'],
  'AUTHORITY-SOURCES.json':archives['AUTHORITY-SOURCES-v212.json'],'BERON-COVERAGE.json':archives['BERON-COVERAGE-v212.json'],
  'data/manifest.json':archives['DATA-MANIFEST-v212.json']}
 historical=_make_v212_fact_matrix(root,replay,json.loads(archives['BERON-COVERAGE-v212.json']))
 if (historical!=json.loads(archives['FACT-COVERAGE-v212.json']) or historical['counts']['review_checks']!=102
  or len(historical['closure'])!=10 or len(historical['inventory'])!=667 or len(historical['errata'])!=2):raise ValueError('Exact historical v212 fact matrix replay differs')
 scope=json.loads(current['LANGUAGE-COVERAGE.json']);authority=json.loads(current['AUTHORITY-SOURCES.json']);old_scope=json.loads(archives['LANGUAGE-COVERAGE-v212.json'])
 if (scope['edition']!='0.21.3' or authority['edition']!='0.21.3' or audit['edition']!='0.21.3'
  or authority['corpus_sha256']!=_sha(current['editorial-cards.json']) or scope['sections']!=old_scope['sections']
  or scope['source_crosswalk']!=old_scope['source_crosswalk'] or scope['groups'].keys()!=old_scope['groups'].keys()):raise ValueError('Cardinal fact correction generated scope/authority differs')
 sc=defaultdict(list);byid={c['id']:c for c in cards}
 for k,g in scope['groups'].items():
  if g['card_ids']!=old_scope['groups'][k]['card_ids']:raise ValueError('Cardinal fact correction scope membership differs')
  for ident in g['card_ids']:
   if ident not in byid:raise ValueError('Invalid cardinal correction scope ID')
   sc[ident].append(k)
 inventory=[{'kind':'original_note','id':c['id'],'title_bg':c['title'],'scopes':sc[c['id']],'source_family':source_family(c['url']),'primary_url':c['url'],'supporting_urls':c.get('supporting_urls',[]),'descriptive_scope':'descriptive' in c.get('authority','').lower(),'numbered_beron_reference_ids':sorted(reference_ids([c])),'evidence_depth':'independent_note_not_full_source'}for c in cards]
 idx=ledger['corrected_card_index'];ident=ledger['corrected_card_id'];old_inventory=historical['inventory']
 if (idx!=300 or ident!='gram-v050-cardinal-definite' or inventory[idx]['id']!=ident or old_inventory[idx]['id']!=ident
  or [i for i,(a,b) in enumerate(zip(old_inventory,inventory))if a!=b]!=[idx]
  or any(inventory[idx][k]!=old_inventory[idx][k]for k in inventory[idx]if k not in ('source_family','primary_url','supporting_urls'))):raise ValueError('Cardinal fact correction inventory delta differs')
 urls=[u for c in cards for u in [c['url'],*c.get('supporting_urls',[])]]
 if (authority['counts']!={'cards':667,'structured_main_and_supporting_occurrences':len(urls),'distinct_structured_urls':len(set(urls)),'cards_marked_descriptive':sum(x['descriptive_scope']for x in inventory)}
  or any(source_family(u)=='unclassified'for u in urls)):raise ValueError('Cardinal fact correction authority census differs')
 counts=dict(historical['counts'],original_notes=len(cards),scoped_notes=sum(bool(x['scopes'])for x in inventory),orientation_notes=sum(not x['scopes']for x in inventory),descriptive_notes=authority['counts']['cards_marked_descriptive'],structured_source_occurrences=authority['counts']['structured_main_and_supporting_occurrences'],distinct_structured_source_urls=authority['counts']['distinct_structured_urls'])
 if counts!=ledger['expected_counts']:raise ValueError('Cardinal fact correction exact counts differ')
 correction=json.loads(current['CORRECTION-EPOCH-v213.json'])['replacements']
 if len(correction)!=1 or correction[0]['id']!=ident or correction[0]['corrected_record']!=cards[idx] or 'primary_official_source' in correction[0]:raise ValueError('Cardinal erratum evidence differs')
 digest=dict(historical['input_sha256'],**{f:_sha(b)for f,b in current.items()},**{f:_sha(b)for f,b in archives.items()},**{_V213_FACT_LEDGER:_sha(ledger_raw)})
 return dict(historical,edition='0.21.3',baseline_edition='0.21.2',input_sha256=digest,counts=counts,authority_families=authority['families'],inventory=inventory,errata=historical['errata']+correction,cardinal_correction_summary={'prior_edition':'0.21.2','corrected_card_id':ident,'in_place_corrections':1,'new_original_notes':0,'new_review_questions':0,'new_check_closures':0,'retained_review_questions':102,'retained_historical_closures':10,'source_role':'IBE explanatory article corroborated by scholarly and case-specific IBE consultation; not an invented official rule locator.','historical_restore_archive':'references/HISTORICAL-RESTORE-v213.json.gz','interpretation':'A single material erratum retains the same 667 note IDs, 102 selected questions and ten historical closures. No new measure of official factual completeness; prior append and correction evidence are historical.'})


def validate_matrix(matrix,root=ROOT):
 if knowledge_edition(root)=='0.21.3':
  if _V213_FACT_MATRIX_SHA is None or _sha((Path(root)/'references'/'FACT-COVERAGE.json').read_bytes())!=_V213_FACT_MATRIX_SHA:raise ValueError('Draft cardinal correction matrix has not received its exact artifact pin')
 if knowledge_edition(root)=='0.21.2':
  if _V212_FACT_MATRIX_SHA is None or _sha((Path(root)/'references'/'FACT-COVERAGE.json').read_bytes())!=_V212_FACT_MATRIX_SHA:raise ValueError('Draft fact append matrix has not received its exact artifact pin')
 if matrix!=make_matrix(root):raise ValueError('Fact-coverage matrix differs from the exact reviewed inputs')
 return matrix
@lru_cache(maxsize=1)
def _load_matrix_cached():return validate_matrix(json.loads((ROOT/'references/FACT-COVERAGE.json').read_bytes()))
def load_matrix():
 # Keep the prior cached behavior, but never let a warm feature-only process
 # bypass the exact release-scope pins if any inherited input changes.
 edition=knowledge_edition(ROOT)
 if edition in ('0.21.1','0.21.2','0.21.3'):return validate_matrix(json.loads((ROOT/'references/FACT-COVERAGE.json').read_bytes()))
 return _load_matrix_cached()
def _norm(x):return unicodedata.normalize('NFC',x).casefold().strip().rstrip('/')
def lookup(query=''):
 if not isinstance(query,str) or len(query)>512 or '\x00' in query:raise ValueError('query must be UTF-8 of at most 512 characters')
 try:query.encode('utf-8')
 except UnicodeError:raise ValueError('query contains invalid Unicode')
 x=load_matrix();q=_norm(query);themes=x['themes'];inventory=x['inventory'];checks=[c for t in themes for c in t['checks']]
 meta={k:v for k,v in x.items()if k not in ('themes','inventory','navigation_roots','authority_families','closure','authority_domains','errata')}
 if not q or q=='themes':items=themes;kind='themes'
 elif q=='inventory':items=inventory;kind='inventory'
 elif q=='navigation':items=x['navigation_roots'];kind='navigation'
 elif q=='closure':items=x['closure'];kind='closure'
 elif q=='errata' and 'errata' in x:items=x['errata'];kind='errata'
 elif q.startswith('erratum:') and 'errata' in x:items=[];kind='exact_erratum'
 elif q=='authority':items=x['authority_domains'];kind='authority'
 elif q=='morphology':items=x['authority_domains'][:4];kind='morphology'
 elif q=='syntax':items=[z for z in x['authority_domains'] if z['id']=='syntax-and-valency'];kind='syntax'
 elif q=='gaps':items=[c for c in checks if c['status']!='explicit_selected_fact'];kind='gaps'
 elif q.startswith('status:'):items=[c for c in checks if c['status']==q[7:]];kind='status'
 elif q.startswith('scope:'):items=[t for t in themes if t['scope']==q[6:]];kind='scope'
 elif any(q==_norm(c['id']) for c in inventory):items=[c for c in inventory if q==_norm(c['id'])];kind='exact_card'
 elif any(q==_norm(t['id']) for t in themes):items=[t for t in themes if q==_norm(t['id'])];kind='exact_theme'
 elif any(q==_norm(c['id']) for c in checks):items=[c for c in checks if q==_norm(c['id'])];kind='exact_check'
 elif q.startswith('https://'):
  items=[c for c in checks if any(q==_norm(u)for u in c['local_note_source_urls']+c['additional_source_urls'])];items.extend(c for c in inventory if any(q==_norm(u)for u in [c['primary_url'],*c['supporting_urls']]));kind='exact_source'
 else:items=[t for t in themes if q in _norm(t['title_bg']) or any(q in _norm(c['question_bg'])for c in t['checks'])];kind='literal_theme_or_question'
 # Only matching corrected IDs or exact reviewed source locators gain a separate
 # correction-evidence record. Superseded conflict evidence is never a current locator.
 if kind in ('exact_card','exact_source','exact_erratum'):
  for r in x.get('errata',[]):
   role=None
   if kind=='exact_erratum' and q=='erratum:'+_norm(r['id']):role='exact_erratum'
   elif kind=='exact_card' and q==_norm(r['id']):role='corrected_card'
   elif kind=='exact_source':
    if q==_norm(r.get('historical_conflict',{}).get('url','')):role='historical_conflict_not_support'
    elif r.get('primary_official_source') and q==_norm(r['primary_official_source']):role='current_official_source'
    elif r.get('primary_source',{}).get('url') and q==_norm(r['primary_source']['url']):role='current_primary_explainer'
    elif any(q==_norm(u) for u in r['corrected_record'].get('supporting_urls',[])):role='current_supporting_source'
   if role:items.append({'kind':'correction_evidence','id':'erratum:'+r['id'],'card_id':r['id'],'match_role':role,'source_role':role,'historical_conflict_is_normative_support':False,'correction':r})
 return {'query':query,'selection':kind,'results':items,'metadata_scope':'Finite local evidence/audit metadata; not proof of full rule coverage.',**meta}
