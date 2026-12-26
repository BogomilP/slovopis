# Changelog

## [0.7.0] - 2026-12-26
- Added 27 independently authored, source-linked practical writing notes: 13 orthography (ю, щ, дз; selected hyphenation and abbreviation decisions) and 14 capitalization (selected names, foreign particles, product/idiom usage, letters and numbered names). 394 cards total; all 367 previous notes and 31 topic pointers preserved, and all nine licensed source supplements and lexical shards unchanged. Orthography scope now 65 and capitalization 38 notes; 73 formatting/9 dialogue notes unchanged.
- Added dated aggregate-only public БЕРОН citation audit: 339 distinct navigation IDs, 204 cited across cards and topic pointers (+23 vs v0.6.0), 200/321 citations to content-bearing nodes, 184/266 leaf links; all structured source IDs verified in the public navigation. These are citation counts, not extraction, factual completeness or accuracy. The official publisher separately reports approximately 2.4 million forms and 746 inflection types; full official lexicon, rule pages, pronunciation audio, type membership, exception notes and Q&A remain unbundled.
- Added explicit read-only `bg_beron_coverage` MCP tool (22 default), CLI `beron-coverage` and a locally generated standalone `BERON-COVERAGE.html` linked from START. Report inputs are hash-bound to the canonical card/topic corpus; mismatching data or counts fail closed. Rebuilt 189-page human guide, 532 exact link annotations, all 394 card IDs and their source links verified.
- Fresh independently frozen 23-positive/4-negative retrieval: deterministic acceptable top1/3/5 14/19/20, optional fused 17/20/21; both rejected 3/4 unrelated. On repeated v0.6 questions the deterministic top-3 declined by one; fused unchanged. On the repeated v0.5 set deterministic top-3 gained one and top-5 lost one; fused top-3 and top-5 each lost one. No post-test tuning or general correctness claim.
- Optional version-bound local E5 update: 425 documents/850 passage views, verified separate 1.21 MB vector archive reuses old immutable weights in a new pack directory. 92/92 unit/protocol tests passed with optional verified inputs; 25/25 citation-audit browser checks, 23/23 existing core, 32/32 prior valency, and all 80 frozen CLI/browser rank comparisons agreed. No new external inference, official database reconstruction or production automatic correction/stress aid.

## [0.6.0] - 2026-12-26
- Added the exact source-licensed CLaDA 2020 Bulgarian Valency Frame Lexicon (BVFL, © 2020 BulTreeBank Group / IICT–BAS, CC BY 3.0). All 9,574 source frame-description rows preserved: 1,895 source lemma strings, 3,369 nonempty lemma+gloss groups, 9,447 distinct main-frame trees, 196 distinct WordNet keys, and all mixed/nested frame markup. Source archive license, exact provenance, transforms and checksums documented; no official БЕРОН content or administrative contacts bundled.
- Added `bg_valency` (21 default read-only MCP tools), JSON CLI `valency` and an offline browser mode with source-linked original frame trees, exact lemma/explicit reflexive alias/WordNet matching, optional preposition/gloss filters, pagination and explicit no-match limitations. It is descriptive, not a normative grammar tool, obligatory complement list or automatic corrector. Verified actual source/CLI/browser data parity, 13 full browser query/filter parity cases, corrupted-source rejection, and prior API compatibility.
- Added 21 independently authored source-anchored syntax notes (13 practical consultations, eight descriptive research notes), for 367 cards total (all 346 previous notes preserved), 31 topic pointers, eight thematic groups, grammar scope 87→108, 73 formatting/9 dialogue cards unchanged. Ranked cards and human guide preserve consultation versus research authority. PDF now 175 pages, 493 link annotations, all card IDs and their source links verified.
- New frozen independent 21-positive/4-negative syntax retrieval sample: deterministic top1/3/5 10/12/14, optional local E5 fusion 13/15/16, both 4/4 unrelated rejected. On the repeated v0.5 sample deterministic top-five 14/24 versus prior 15/24; fused unchanged 18/24. Report author-designed smoke checks separately. No automatic grammar/stress checker, protected official rulebook, full official lexicon, or universal answer accuracy claim.
- Optional version-bound local E5 vectors: 398 documents/796 passage views; reuse unchanged model/tokenizer via separate verified 1.13 MB vector update in a new directory. No download or global installation during query. All 87 unit/protocol tests passed with optional local source/model inputs (81 pass +6 optional skips in base-only environment). Offline browser acceptance 32/32 valency checks and 23/23 core checks, all 53 ranked browser/CLI comparisons equal. Previous source datasets and release history retained.

## [0.5.0] - 2026-12-26
- Added 48 independently authored and source-reviewed grammar and lexical-usage notes (29 grammar + 19 usage): 346 original cards, 31 topic pointers, eight thematic scope groups. The 73-card formatting desk and nine direct-speech cards are preserved.
- Added separate historical IATE 2019 BG/EN literal-term evidence under COM_REUSE: 37,036 Bulgarian-centred concepts, including 36,249 bilingual; 45,561 Bulgarian and 58,271 English source term rows with original concept IDs and available raw metadata. Not current legal terminology or a normative dictionary.
- Added `bg_iate_terms` and `bg_coverage`, bringing default MCP tools to 20; browser/CLI coverage gaps and source lookup now include the usage group and exact supporting reference URLs. Stats retain source-specific licenses.
- Added pinned, answer-key-blind BulMMLU reference-coverage diagnostics (118 source rows; questions/choices/key excluded from distribution). Separate original mapping and later preregistered coverage extensions measure only evidence retrieval, not multiple-choice answer accuracy. The test corpus is never ingested into retrieval. Expanded predeclared map: 25 direct/57 partial/35 unsupported/1 ambiguous; repeated direct top-five 25/25 deterministic vs 23/25 optional E5. Partial retrieval remains weak; not answer accuracy.
- Rebuilt the 165-page PDF and optional version-bound local E5 vectors. Existing pinned model/tokenizer may be reused in a new pack directory with the verified small vector update; no new model download at query time or automatic integration. Fresh 24-positive/4-negative natural-language sample: default top-three 11/24, optional fused 17/24; both rejected 3/4 unrelated. Still heuristic, not authoritative correction.

## [0.4.0] - 2026-12-26
- Added 16 independently written, source-reviewed notes on line breaks, foreign-name transcription and specific punctuation boundaries: 298 original cards, 29 topic pointers in total.
- Added filtered aggregate-only Bulgarian Sense-Annotated Corpus attestations (25,540 distinct rows; no passages, authors/documents or annotation-system metadata) under CC BY-SA 4.0.
- Added EuroVoc 4.24 Bulgarian and English controlled-term labels and exact concept relations (7,536 concepts, 27,880 labels), under the European Commission reuse notice COM_REUSE. Distinct from a normative dictionary or legal translation.
- Added `bg_sense_context` and `bg_terminology`, now 18 default MCP tools, with matching offline CLI and browser lookup. The private import tool remains explicitly opt-in.
- Retained separate source licenses, exact hashes, deterministic rebuilding, old tags and fixed formatting scope. No official corpus copy or automatic app migration.
- Added optional E5 AVX2 local CPU model pack configuration for `bg_ask`; separate pinned MIT weights/dependencies, no runtime downloads, verified fallback. New independent targeted test: 17/30 acceptable top-one and 25/30 top-three with E5, compared with 10/30 and 16/30 default; both reject all six unrelated questions. No general accuracy guarantee.

## [0.3.0] - 2026-12-26
- Added 174 independently authored and source-linked notes: 282 total. Expanded orthography, grammar, punctuation, capitalization, compounds and names; retained the 73-note text-formatting desk.
- Added aggregate section aliases (`orthography`, `grammar`, `punctuation`, `capitalization`, `compounds`, `names`, `formatting`) and broadened English/Bulgarian intent search.
- Added source-separated MULTEXT-East Bulgarian v4 (55,199 unique analyses) and Apertium finite entries (93,226 unique analyses), with raw tags, partial feature decoding, restricted direction handling and original provenance.
- Added morphology and statutory transliteration operations, bringing the default MCP tool count to 16. The optional private-document tool remains disabled by default.
- Expanded the PDF (134 pages), local browser, data manifest, rebuilding instructions and source roadmap. The official БЕРОН corpus is not bundled.
- Added cautiously calibrated query abstention and new domain cues, retaining independently frozen evaluations, regression reports and tested hashes. Exact unseen intended-card top-three retrieval is 12/20; this remains a heuristic search, not a perfect semantic oracle. All 38 unit/protocol tests and 46 browser/CLI ranking parity checks passed.

## [0.2.0] - 2026-12-26
- Added 64 independent original formatting cards: 108 total. Cross-reference all 30 destinations linked from official section 3080 plus five deeper pages, returning 73 relevant local notes from a single section lookup.
- Added bilingual formatting context routing, preserving 24-dimensional latent search and original evidence; additional search evaluation and explicit coverage gaps.
- Added pinned and independently licensed LibreOffice spelling/suffix rules, hyphenation, Bulgarian thesaurus; BTB-WN Bulgarian lemmas/definitions (example sentences omitted); and FrequencyWords 2018 aggregate token counts. Data and wrappers stay separately licensed.
- Added six source-labeled read-only CLI/MCP capabilities, 14 default tools total; original tools and default private-data isolation preserved. Added browser-only `Lexicon.html` and updated PDF field guide.
- Added supplemental source hashes, deterministic browser-wrapper builds, updated tests and a template request for a licensed official structured export. No official content mirror or automatic migration of consuming applications.

## [0.1.1] - 2026-12-26
- Adopted the project name **Slovopis / Словопис**.
- Added a self-hosted illustrated README, a contribution guide and portable Windows integration notes.
- Embedded the DejaVu font permission notice in the field guide and included it in the source tree and preserved source-specific attribution and license notices.
- Same linguistic datasets, retrieval algorithms, tagged MCP protocol support and 21-page field guide as 0.1.0.


## [0.1.0] - 2026-12-26
- First portable Bulgarian writing reference: offline HTML reader, original rule cards, topic mapping, lexical data and provenance.
- Natural-language intent lookup alongside exact word, form and section search.
- Offline Python CLI and read-only standard MCP stdio adapter; client-config templates.
- Local document import with provenance and no fetching; imported-document MCP access is opt-in.
- Versioned sources and dataset checksums, tests and reproducible-build notes; separate third-party dataset attribution/licenses.
- No complete reproduction of the official БЕРОН dictionary or editorial corpus is claimed.
