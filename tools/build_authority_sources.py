"""Rebuild the source-family census from local authored cards only; no network."""
from pathlib import Path
import collections,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from source_authority import source_family
from beron_coverage import knowledge_edition
knowledge=knowledge_edition(ROOT)
R=ROOT/'references'
# Human-reviewed source roles and policy are a versioned configuration, not inferred permissions.
base=json.loads((R/'AUTHORITY-SOURCES.json').read_text(encoding='utf-8'))
raw=(R/'editorial-cards.json').read_bytes();cards=json.loads(raw);all_urls=[u for c in cards for u in [c['url']]+c.get('supporting_urls',[])];main=collections.Counter(source_family(x['url'])for x in cards);occ=collections.Counter(map(source_family,all_urls));unique=collections.Counter(map(source_family,set(all_urls)))
if not set(occ)<=base['families'].keys():raise ValueError('New source family needs independent authority/rights review before recording counts')
base['edition']=knowledge;base['corpus_sha256']=hashlib.sha256(raw).hexdigest();base['counts']={'cards':len(cards),'structured_main_and_supporting_occurrences':len(all_urls),'distinct_structured_urls':len(set(all_urls)),'cards_marked_descriptive':sum('descriptive' in x.get('authority','').lower()for x in cards)}
for fam,rr in base['families'].items():rr.update(main_card_urls=main[fam],structured_citation_occurrences=occ[fam],distinct_structured_urls=unique[fam])
registry=json.dumps(base,ensure_ascii=False,indent=2)+'\n'
if knowledge!=(ROOT/'VERSION').read_text(encoding='ascii').strip() and (R/'AUTHORITY-SOURCES.json').read_bytes()!=registry.encode('utf-8'):
    raise ValueError('Inherited authority registry does not rebuild byte-for-byte.')
(R/'AUTHORITY-SOURCES.json').write_text(registry,encoding='utf-8')
c=base['counts'];s=f"# Authority-first evidence policy • Slovopis v{base['edition']}\n\nUse the exact original source, not a host name, popularity, a rank or the mere presence of a word. All {c['cards']} local notes have a primary pointer to a reviewed source in the registry below. Codified БЕРОН and applicable official acts retain priority in their scope; descriptive academic, educational and professional sources do not certify correctness. This inventory counts {c['structured_main_and_supporting_occurrences']} main/support URLs ({c['distinct_structured_urls']} distinct); {c['cards_marked_descriptive']} notes explicitly label descriptive material. These are counts of local metadata, not the number of complete official rules or a linguistic accuracy score.\n\n| Source family | Main links | All occurrences | Distinct URLs | Role |\n| --- | ---: | ---: | ---: | --- |\n"
for fam,rr in base['families'].items():s+=f"| [{rr['label_bg']}]({rr['primary_landing_url']}) · `{fam}` | {rr['main_card_urls']} | {rr['structured_citation_occurrences']} | {rr['distinct_structured_urls']} | {rr['evidential_role']} |\n"
s+='\n## When sources disagree\n\n'+'\n'.join(f'- {v}'for v in base['policy'])+'\n\n`bg_ask` (including optional E5 and fielded modes) returns advisory `assessment.evidence[].source_family` as an additive URL-family locator, preserving prior `source_kind` and all context/no-edit flags. The browser shows a source-family label. Neither source family nor a high match rank makes an input grammatical. Exact sources from these families were checked for selected original factual notes; no complete source or protected editorial text is reproduced. Machine-readable count registry: [AUTHORITY-SOURCES.json](AUTHORITY-SOURCES.json). The incomplete official data request is separate.\n'
(R/'AUTHORITY-SOURCES.md').write_text(s,encoding='utf-8')
