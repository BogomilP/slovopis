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
 root=Path(root);edition=knowledge_edition(root);R=root/'references';raw={f:(R/f).read_bytes() for f in FILES};digest={f:_sha(b)for f,b in raw.items()};d={f:json.loads(b)for f,b in raw.items()}
 if edition!='0.20.0' or digest['FACT-REVIEW-CHECKS.json']!=CHECKS_SHA or digest['editorial-cards.json']!=CARDS_SHA:raise ValueError('Unreviewed fact-checklist edition or corpus; regenerate through a reviewed release.')
 cards=d['editorial-cards.json'];byid={c['id']:c for c in cards};scope=d['LANGUAGE-COVERAGE.json'];authority=d['AUTHORITY-SOURCES.json'];audit=load_audit(root);cross=d['BERON-SOURCE-CROSSWALK.json'];checklist=d['FACT-REVIEW-CHECKS.json'];m=audit['metrics']
 if len(cards)!=len(byid) or len(cards)!=637 or authority['corpus_sha256']!=CARDS_SHA or authority['counts']['cards']!=637 or scope['edition']!=edition or audit['edition']!=edition or checklist['baseline_edition']!='0.19.0':raise ValueError('Coverage inputs are stale')
 closure,domains=_validate_closure(R,d,digest,cards,checklist)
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
 return {'schema_version':1,'edition':edition,'baseline_edition':'0.19.0','reviewed_date':checklist['reviewed_date'],'status':checklist['status'],'method':checklist['method'],'official_factual_completeness_measured':False,'official_total_fact_denominator':None,'automatic_edit_authorized':False,'normative_correctness_assessed':False,'requires_context_verification':True,'new_numbered_navigation_source_check':False,'input_sha256':digest,'status_definitions':STATES,'counts':{'original_notes':len(cards),'scoped_notes':sum(bool(x['scopes'])for x in inventory),'orientation_notes':sum(not x['scopes']for x in inventory),'descriptive_notes':authority['counts']['cards_marked_descriptive'],'topics':len(d['TOPICS.json']),'themes':len(themes),'review_checks':len(seen),'check_statuses':expected,'structured_source_occurrences':authority['counts']['structured_main_and_supporting_occurrences'],'distinct_structured_source_urls':authority['counts']['distinct_structured_urls']},'navigation_summary':{'source':audit['source'],'full_navigation_baseline_utc':audit['source_navigation_snapshot_checked_utc'],'last_targeted_numbered_check_utc':audit['checked_utc'],'last_targeted_numbered_check_edition':'0.17.0','last_independent_metadata_count_edition':'0.14.0','observed_navigation':m['navigation_nodes'],'structured_navigation':m['cited_cards_or_topics_ids'],'observed_content':m['content_nodes'],'structured_content':m['cited_content_ids'],'observed_terminal':m['leaf_nodes'],'structured_terminal':m['cited_leaf_ids'],'bridge_only_terminal':len(bridge_ids),'uncited_navigation':m['navigation_nodes']-m['cited_cards_or_topics_ids'],'uncited_nonterminal_navigation':sum(x['uncited_nonterminal_navigation']for x in navigation),'uncited_content':m['content_nodes']-m['cited_content_ids'],'uncited_navigation_only':sum(x['uncited_navigation_only']for x in navigation),'terminal_structured_or_bridge':m['cited_leaf_ids']+len(bridge_ids),'interpretation':'Dated publisher navigation observations and existing locally reviewed bridges. All observed terminal destinations have a structured locator or selective bridge, but neither a locator nor a bridge establishes complete individual rule facts or exceptions.'},'official_data_offline':audit['official_data_offline'],'navigation_roots':navigation,'authority_families':authority['families'],'themes':themes,'inventory':inventory,'closure':closure,'authority_domains':domains,'closure_summary':{'prior_source_checked_gap_count':10,'closed_selected_checks':10,'new_original_notes':11,'unresolved_related_or_external_checks':27,'interpretation':'All ten previously recorded source-checked local questions now have explicit scoped notes. Remaining 27 are uncertain, related-only or missing an official external dataset. Not a complete official fact census.'},'limitations':['The checklist counts named local review questions, not all official rule atoms or a percent of Bulgarian-language knowledge. A topic can contain multiple rules, exceptions, and productive lexical instances.','The ten v0.19 source-checked gaps are now explicitly addressed by scoped original notes; this closes a local review queue, not all official grammar. Publisher morphology counts, historical research and bundled descriptive data have different units.','Related and uncertain entries do not warrant corrections. The current reference cannot establish correctness from a match, source label, or absence.','No whole official dictionary, pronunciation archive, editorial body, official full rule inventory or unlicensed dataset is reconstructed. The actual complete authoritative fact denominator is unknown.']}
def validate_matrix(matrix,root=ROOT):
 if matrix!=make_matrix(root):raise ValueError('Fact-coverage matrix differs from the exact reviewed inputs')
 return matrix
@lru_cache(maxsize=1)
def _load_matrix_cached():return validate_matrix(json.loads((ROOT/'references/FACT-COVERAGE.json').read_bytes()))
def load_matrix():
 # Keep the prior cached behavior, but never let a warm feature-only process
 # bypass the exact release-scope pins if any inherited input changes.
 knowledge_edition(ROOT)
 return _load_matrix_cached()
def _norm(x):return unicodedata.normalize('NFC',x).casefold().strip().rstrip('/')
def lookup(query=''):
 if not isinstance(query,str) or len(query)>512 or '\x00' in query:raise ValueError('query must be UTF-8 of at most 512 characters')
 try:query.encode('utf-8')
 except UnicodeError:raise ValueError('query contains invalid Unicode')
 x=load_matrix();q=_norm(query);themes=x['themes'];inventory=x['inventory'];checks=[c for t in themes for c in t['checks']]
 meta={k:v for k,v in x.items()if k not in ('themes','inventory','navigation_roots','authority_families','closure','authority_domains')}
 if not q or q=='themes':items=themes;kind='themes'
 elif q=='inventory':items=inventory;kind='inventory'
 elif q=='navigation':items=x['navigation_roots'];kind='navigation'
 elif q=='closure':items=x['closure'];kind='closure'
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
 return {'query':query,'selection':kind,'results':items,'metadata_scope':'Finite local evidence/audit metadata; not proof of full rule coverage.',**meta}
