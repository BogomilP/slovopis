# Authority-first evidence policy • Slovopis v0.21.1

Use the exact original source, not a host name, popularity, a rank or the mere presence of a word. All 637 local notes have a primary pointer to a БЕРОН, IBE–BAS or the specific State Gazette source. This inventory counts 841 main/support URLs (585 distinct); 39 notes explicitly label descriptive material. These are counts of local metadata, not the number of complete official rules or a linguistic accuracy score.

| Source family | Main links | All occurrences | Distinct URLs | Role |
| --- | ---: | ---: | ---: | --- |
| [БЕРОН — кодифицирана справка](https://beron.mon.bg/rechnik/0) · `beron_codified_reference` | 383 | 472 | 263 | Consult the exact codified spelling/punctuation page and its conditions; a local pointer is not the official source text or applicability determination. |
| [БЕРОН — предговор и обхват](https://beron.mon.bg/rechnik/0) · `beron_preface` | 1 | 1 | 1 | Publication and scope context, not a particular mandatory rule. |
| [БЕРОН — официална словникова справка](https://beron.mon.bg/) · `beron_lexical_reference` | 1 | 3 | 2 | Verify the particular spelling/inflection in the official lexical entry, not through community morphology. |
| [БЕРОН — информация за проекта](https://beron.mon.bg/beron) · `beron_project_reference` | 1 | 1 | 1 | Project provenance and official scale, not a particular grammar rule. |
| [ИБЕ–БАН — Езикови справки](https://ibl.bas.bg/ezikovispravki/) · `ibe_consultation` | 142 | 229 | 203 | Specialist case consultation: compare the particular context and current codified rule; not every response generalizes to all contexts. |
| [ИБЕ–БАН — Написаното остава. Пиши правилно!](https://ibl.bas.bg/pishi_pravilno/) · `ibe_explainer` | 93 | 104 | 89 | Specialist explanatory article: practical context and distinctions; separate from formal rulebook text. |
| [ИБЕ–БАН — Речник на българския език](https://ibl.bas.bg/rbe/) · `ibe_lexical_reference` | 5 | 13 | 8 | Academic lexicography for meaning, inflection evidence and register. Its historical, dialectal and colloquial entries are not automatically contemporary norms. |
| [ИБЕ–БАН — научни публикации, наблюдения или други материали](https://ibl.bas.bg/) · `ibe_research_or_other` | 10 | 15 | 15 | Check exact paper/edition and whether observation is descriptive; not a mandatory rule just because of institutional affiliation. |
| [Държавен вестник — Закон за транслитерацията](https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16943) · `state_transliteration_act` | 1 | 1 | 1 | Specific statutory mapping (articles 4–6), not general grammar or individual document/name certification. |
| [BIPM — Международна система единици (SI)](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) · `bipm_si_quantity_standard` | 0 | 1 | 1 | Exact SI Brochure 9th edition, v4.01 June 2026 §5.4.7: technical quantity notation only, not Bulgarian normative orthography or an instruction to rewrite ordinary prose. CC BY 4.0; only independently summarized factual condition is retained. |
| [Български език — конкретна научна справка на ИБЕ–БАН](https://www.balgarskiezik.eu/4-2019/10-Ez-kultura_BG_str.%20169-171.pdf#page=2) · `ibe_bulgarian_language_journal_research` | 0 | 1 | 1 | Exact reviewed Kuneva (2019), p.170; scholarly clarification of nested agreeing modifier, subordinate to Ministry БЕРОН codified §§19.2.3.2–3. No host-wide trust or separate normative verdict. |

## When sources disagree

- For standard Bulgarian, the exact Ministry of Education БЕРОН codified rule or official lexical entry takes precedence. IBE consultations may clarify its applicable context and variants; scholarly and explanatory material supports interpretation, never overrides the codified rule.
- For a case about meaning, distinguish the current standard, lexical register and historical/descriptive evidence; other primary scholarship and verified secondary sources may help compare uses.
- For a narrow legal standard, use the relevant statutory text and actual jurisdiction/effective version.
- If sources differ, compare edition, exact facts and conditions. When codified Ministry/БЕРОН scope and an explainer conflict, follow the codified scope and report the conflict; do not invent a resolution, automatically rewrite, or treat rank or URL family as proof of correctness. Ask for context when needed.
- Open corpora, lexicons, model outputs and frequency are independently licensed descriptive resources, never a normative authority by themselves.
- This is a count of existing local citations, not a full list of official pages, not an extract, authority score, or comprehensive coverage. The v0.14 full navigation topology and crosswalk are inherited, plus a separately checked /840 target.
- For quantity notation in a document explicitly following SI, apply the exact BIPM technical guidance for percent spacing; in ordinary Bulgarian prose use the exact IBE consultation. Distinguish the convention from normative grammatical authority and do not mechanically change an existing quotation or unknown register.

`bg_ask` (including optional E5 and fielded modes) returns advisory `assessment.evidence[].source_family` as an additive URL-family locator, preserving prior `source_kind` and all context/no-edit flags. The browser shows a source-family label. Neither source family nor a high match rank makes an input grammatical. Exact sources from these families were checked for selected original factual notes; no complete source or protected editorial text is reproduced. Machine-readable count registry: [AUTHORITY-SOURCES.json](AUTHORITY-SOURCES.json). The incomplete official data request is separate.
