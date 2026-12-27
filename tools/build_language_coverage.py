"""Generate broad thematic coverage registry from independently reviewed source cards."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parents[1];R=P/'references';D=P/'data'
def load(n):return json.loads((R/n).read_text(encoding='utf-8'))
sys.path.insert(0,str(P/'scripts'))
from source_crosswalk import compile_crosswalk
from beron_coverage import knowledge_edition
release=(P/'VERSION').read_text(encoding='ascii').strip()
knowledge=knowledge_edition(P)
source=load('COVERAGE-AREAS.json')
cards={x['id']:x for x in load('editorial-cards.json')}
groups={}; sections={}
for key,group in source['groups'].items():
    areas=[]; ids=[]; newids=[]; urls=[]
    for a in group['areas']:
        seen=list(dict.fromkeys(a['new_card_ids']+a['existing_card_ids']))
        assert all(i in cards for i in seen), (key,seen)
        refs=list(dict.fromkeys(a['verified_reference_urls']+[cards[i]['url'] for i in seen]+[u for i in seen for u in cards[i].get('supporting_urls',[])]))
        assert all(isinstance(u,str) and u.startswith('https://') for u in refs),(key,refs)
        areas.append(dict(a,card_ids=seen,count=len(seen),verified_reference_urls=refs))
        ids.extend(seen);newids.extend(a['new_card_ids']);urls.extend(refs)
    ids=list(dict.fromkeys(ids));newids=list(dict.fromkeys(newids));urls=list(dict.fromkeys(urls))
    entry={'label':group['label'],'card_ids':ids,'count':len(ids),'new_card_count':len(newids),'verified_reference_urls':urls,'areas':areas,'scope':'Original independent reference notes. Topic coverage is not official completeness.'}
    groups[key]=entry
    for alias in [key,*group.get('aggregate_section_ids',[])]:
        assert alias not in sections
        sections[alias]={'group':key,'card_ids':ids,'count':len(ids),'scope':entry['scope']}
result={'edition':source['edition'],'status':source['scope'],'groups':groups,'sections':sections,'unique_new_card_count':len({i for g in groups.values() for a in g['areas'] for i in a['new_card_ids']})}
crosswalk_path=R/'BERON-SOURCE-CROSSWALK.json'
if crosswalk_path.is_file():
    result['source_crosswalk']=compile_crosswalk(load('BERON-SOURCE-CROSSWALK.json'),cards,groups)
registry=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
wrapper='BGLOAD("language-scope",'+json.dumps(result,ensure_ascii=False,separators=(',',':'))+');\n'
if release!=knowledge:
    if source['edition']!=knowledge or (R/'LANGUAGE-COVERAGE.json').read_bytes()!=registry.encode('utf-8') or (D/'language-scope.js').read_bytes()!=wrapper.encode('utf-8'):
        raise ValueError('Inherited knowledge scope does not rebuild byte-for-byte.')
    # The feature release owns its manifest/stats separately; no rewrite here.
    print('Inherited knowledge scope reproducible:',knowledge)
    sys.exit(0)
(R/'LANGUAGE-COVERAGE.json').write_text(registry,encoding='utf-8')
(D/'language-scope.js').write_text(wrapper,encoding='utf-8')
# Keep the release and browser stats in sync as editorial or supplemental inputs evolve.
manifest=json.loads((D/'manifest.json').read_text(encoding='utf-8'))
manifest['version']=(P/'VERSION').read_text(encoding='utf-8').strip()
manifest['stats'].update(original_cards=len(cards),topic_map_entries=len(load('TOPICS.json')),general_new_cards=result['unique_new_card_count'],language_scope_groups=len(groups))
manifest['language_coverage_manifest']='references/LANGUAGE-COVERAGE.json'
manifest['language_scopes']={k:{'cards':v['count'],'new_cards':v['new_card_count'],'reference_urls':len(v['verified_reference_urls'])} for k,v in groups.items()}
manifest['supplements']={s['id']:s['counts'] for s in json.loads((D/'supplements'/'manifest.json').read_text(encoding='utf-8'))['sources']}
(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(D/'stats.js').write_text('BGLOAD("stats",'+json.dumps(manifest,ensure_ascii=False,separators=(',',':'))+');\n',encoding='utf-8')
print([(k,g['count'],g['new_card_count']) for k,g in groups.items()])
