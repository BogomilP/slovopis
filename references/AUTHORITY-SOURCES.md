# Authority-first evidence policy • Slovopis v0.15.0

Use the exact original source, not a host name, popularity, a rank or the mere presence of a word. All 582 local notes have a primary pointer to a БЕРОН, IBE–BAS or the specific State Gazette source. This inventory counts 752 main/support URLs (510 distinct); 37 notes explicitly label descriptive material. These are counts of local metadata, not the number of complete official rules or a linguistic accuracy score.

| Source family | Main links | All occurrences | Distinct URLs | Role |
| --- | ---: | ---: | ---: | --- |
| [БЕРОН — кодифицирана справка](https://beron.mon.bg/rechnik/0) · `beron_codified_reference` | 382 | 459 | 262 | Consult the exact codified spelling/punctuation page and its conditions; a local pointer is not the official source text or applicability determination. |
| [БЕРОН — предговор и обхват](https://beron.mon.bg/rechnik/0) · `beron_preface` | 1 | 1 | 1 | Publication and scope context, not a particular mandatory rule. |
| [БЕРОН — официална словникова справка](https://beron.mon.bg/) · `beron_lexical_reference` | 0 | 2 | 2 | Verify the particular spelling/inflection in the official lexical entry, not through community morphology. |
| [БЕРОН — информация за проекта](https://beron.mon.bg/beron) · `beron_project_reference` | 1 | 1 | 1 | Project provenance and official scale, not a particular grammar rule. |
| [ИБЕ–БАН — Езикови справки](https://ibl.bas.bg/ezikovispravki/) · `ibe_consultation` | 106 | 175 | 149 | Specialist case consultation: compare the particular context and current codified rule; not every response generalizes to all contexts. |
| [ИБЕ–БАН — Написаното остава. Пиши правилно!](https://ibl.bas.bg/pishi_pravilno/) · `ibe_explainer` | 76 | 86 | 72 | Specialist explanatory article: practical context and distinctions; separate from formal rulebook text. |
| [ИБЕ–БАН — Речник на българския език](https://ibl.bas.bg/rbe/) · `ibe_lexical_reference` | 5 | 13 | 8 | Academic lexicography for meaning, inflection evidence and register. Its historical, dialectal and colloquial entries are not automatically contemporary norms. |
| [ИБЕ–БАН — научни публикации, наблюдения или други материали](https://ibl.bas.bg/) · `ibe_research_or_other` | 10 | 14 | 14 | Check exact paper/edition and whether observation is descriptive; not a mandatory rule just because of institutional affiliation. |
| [Държавен вестник — Закон за транслитерацията](https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16943) · `state_transliteration_act` | 1 | 1 | 1 | Specific statutory mapping (articles 4–6), not general grammar or individual document/name certification. |

## When sources disagree

- For codified spelling/punctuation and official lexical forms, prefer current exact БЕРОН page or official dictionary; consider IBE consultations and explanatory articles for applicable contexts and variants.
- For a case about meaning, distinguish the current standard, lexical register and historical/descriptive evidence; other primary scholarship and verified secondary sources may help compare uses.
- For a narrow legal standard, use the relevant statutory text and actual jurisdiction/effective version.
- If sources differ, compare edition, exact facts and conditions. Do not invent a resolution, automatically rewrite, or treat a ranking score or URL family as proof of correctness. Ask for context when needed.
- Open corpora, lexicons, model outputs and frequency are independently licensed descriptive resources, never a normative authority by themselves.
- This is a count of existing local citations, not a full list of official pages, not an extract, authority score, or current comprehensive coverage. The v0.14 BERON citation snapshot and crosswalk are inherited unchanged.

`bg_ask` (including optional E5 and fielded modes) returns advisory `assessment.evidence[].source_family` as an additive URL-family locator, preserving prior `source_kind` and all context/no-edit flags. The browser shows a source-family label. Neither source family nor a high match rank makes an input grammatical. Exact sources from these families were checked for selected original factual notes; no complete source or protected editorial text is reproduced. Machine-readable count registry: [AUTHORITY-SOURCES.json](AUTHORITY-SOURCES.json). The incomplete official data request is separate.
