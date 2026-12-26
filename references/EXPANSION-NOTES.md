# 0.14.0 — scope and road to a comprehensive reference

## Why focus on text formatting?
The retained 0.2.0 formatting work makes the official [БЕРОН text-formatting landing page](https://beron.mon.bg/rechnik/3080) navigable offline through independently authored guidance. `section 3080` and `bg_section {"query":"3080"}` return all 73 local cards in its mapped scope, first the overview. The official landing page links 30 destinations; the project maps each of these plus five further rule pages. [FORMATTING-COVERAGE.json](FORMATTING-COVERAGE.json) gives exact mapping, card IDs and counts. Text-formatting authors' choice of paragraphing, editorial house style and type conventions are not all prescriptions; the notes identify particular circumstances and preserve examples. `Lexicon.html` is a separate offline view of the new open lexical evidence. `START.html` still provides all old and new editorial cards.

| Area | Local coverage in 0.3.0 | Still needed for a complete authoritative corpus |
| --- | --- | --- |
| Formatting and typography | Headings, subtitles, epigraphs, structural parts, paragraphs, lists, graphics/table/caption text, quotation and editorial changes, bibliography, direct and semi-direct speech, plays/scripts, multiple-choice tests, mixed punctuation and footnotes | Official wording, complete individual subrules, edge cases and original examples |
| Orthography | Expanded original spelling, names, capitalization and compounds notes; open spelling stem and suffix evidence; existing Wiktionary/UniMorph | Entire official spelling-rule taxonomy, normative lemmata and exceptions |
| Inflections | Open stem/suffix possibilities, independently tagged paradigms, MULTEXT-East and direction-aware Apertium finite entries; reverse-form lookup | All official inflection classes, variants, homonyms, full generated forms |
| Pronunciation | 52,130 Wiktionary records with IPA | Complete official stresses, standard pronunciation and audio |
| Semantics | English glosses, reverse-definition cues, BTB-WN native Bulgarian definitions, LibreOffice synonym groups | Comprehensive licensed Bulgarian explanatory, dialect, idiom, technical and terminological resources |
| Usage | Historical subtitle token frequency and lexical examples composed for editorial notes | Balanced contemporary/genre corpora, source-specific evidence, verified concordances and official daily Q&A |

## Why not the complete official database yet?
A [project description](https://ibl.bas.bg/beron-balgarski-ezikovi-resursi-onlayn/) is not a data license. The 2024 [September](https://pitay.government.bg/application/11486/view) and [November](https://pitai.government.bg/application/12062/view) Ministry decisions respectively reported dynamic forms rather than one complete static file and an intended REST interface. No current documented public endpoint, official static dataset, or terms authorizing wholesale offline redistribution could be verified. See [Bulgarian request template](REQUEST-BG.md). An authorized structured official export is the decisive missing ingredient. The rights/source of each additional field (including database rights, audio, examples, diagrams) need their own checks. Even complete БЕРОН would not constitute every linguistic resource in existence.

The first practical expansions are intentionally independent datasets, reported with visible source labels. MIT adapters do not relicense third-party data. The `data/supplements/` directories keep independently licensed copies and browser wrappers separated; the existing CC-derived data stays under its own licenses. Do not mix or flatten the sources into a misleading official dictionary. The language reference has no autonomous editing permission, no remote access and no private-document exposure by default. Keep an existing application's pinned version until its maintainers independently review updates and safely migrate.

The 0.3.0 editorial expansion contains 282 total original notes (174 added). Aggregate aliases let an agent browse `orthography`, `grammar`, `punctuation`, `capitalization`, `compounds`, `names` and `formatting` without knowing a section number. The new morphology datasets provide distinct evidence for actual stored forms and direction-limited generation; they do not supply official paradigms. Statutory transliteration is a deterministic aid, not translation or legal certification. The remaining coverage and license gates are recorded in [SOURCE-ROADMAP.md](../SOURCE-ROADMAP.md).

## 0.4.0 update
Added selected line-break, foreign-name transcription and punctuation cases: 298 original notes. BulSemCor aggregate-only source counts provide sense ID leads, not dictionary senses or corpus passages; EuroVoc supplies BG/EN labels and concept distinctions for EU terminology. Exact official БЕРОН dictionary, complete inflections/audio and original rulebook remain outside the offline package. Data rights and independent scope are intentionally preserved.

## 0.5.0 validation-first expansion

Independently authored additional notes cover grammar and lexical usage gaps; source evidence distinguishes official language consultation and descriptive linguistic accounts. A deeper broad thematic gap matrix is exposed by `coverage` / `bg_coverage`. Historical IATE specialist labels strengthen terminology lookup, not normative grammar. The official BulMMLU test is isolated from retrieval and used for rule-evidence diagnostics; benchmark question/choice/answer content is excluded. Its clustered cases expose important gaps and show a small natural-question semantic improvement should not be generalized to all test formats. A complete authorized official БЕРОН export, pronunciation recordings, full official paradigms, lexical exceptions and usage rulings remain missing.

## 0.6.0 source-verified verb constructions

The CLaDA 2020 BVFL contains 9,574 source rows for 1,895 distinct lemma strings under archive-specific CC BY 3.0. The v0.6.0 valency interface exposes all source rows with exact lemma/explicit optional-reflexive/WordNet matching and literal preposition/gloss filters, not an actual syntax parser or proofreading verdict. It improves independent descriptive evidence without adding any official БЕРОН export, complete norm coverage, or production context-stress predictor.

## 0.7.0 factual writing and accountability

27 new source-linked notes on letter/sound distinctions, selected line breaks, contextual abbreviations and practical capitalization (394 total). Preserved all 367 previous notes and previous independent lexical data. A dated aggregate-only [citation audit](BERON-COVERAGE.json) distinguishes source reference breadth from complete official rules and lexicon. No material from the full protected official dictionary, text or audio is incorporated.

## 0.8.0 targeted compound and punctuation guidance

28 selected new rule notes (14 compound or separated expressions, 14 punctuation cases), 422 total. Existing 394 original records and 31 topic pointers are unchanged. The updated aggregate citation audit reaches 228/339 public navigation IDs and retains the prior snapshot. Citation count is not extraction or correctness. No additional licensed corpus was added, no automatic correction or contextual stress model was promoted, and production retrieval scoring/fusion are unchanged after unsuccessful development experiments.

## 0.9.0 name and usage guidance

34 selected source-linked notes on foreign/proper names, capitalization, abbreviations, lexical confusions and grammatical forms (456 total). The earlier 422 notes, 31 pointers and source supplements are preserved. Citation breadth is now 238/339 (70.2%), not rule extraction or official factual completeness; previous exact snapshot retained. The independent repeated-source BulMMLU map records 26 direct, 58 partial, 33 unsupported and one ambiguous row. No text from its questions, answers or choices is shipped or used for retrieval indexing. Model-enabled candidate ranking and old tests include both improvement and regression; no algorithm tuning or automatic editing capability is introduced. An authorized official export and independent linguist review remain essential for materially deeper authority.

## 0.10.0 independent contextual writing and agent safety

38 distinct new source-checked original notes (494 total), 31 topic pointers and all nine licensed supplements unchanged. Incremental citation counts 246/339 from same-day v0.9 navigation denominator and eight new exact terminal links; no fresh full outline extraction. Context-dependent writing problems include count and vocative exceptions, article forms inside names, abbreviation/word-boundary patterns, naming of documents versus descriptions, and nuanced punctuation. New additive assessment gives exact source provenance and cautious handling of uncertain candidates without changing ranking or enabling automatic correction. Independent validation shows raw rejection limits and older rank regressions; no benchmark tuning. Full official data and linguist validation remain material gates.

## 0.11.0 independent writing and bounded search

36 new original notes, 530 total; 31 online pointers, 73 formatting/9 dialogue notes and nine licensed supplements unchanged. Aggregate citation audit 257/339, 253/321, 237/266; v0.9 full same-day snapshot and v0.10 incremental delta retained, eleven newly checked terminal references, one previous pointer promoted to direct citation. The full official outlines and bodies were not reproduced. Additive caller-chosen thematic scope works in CLI, MCP and local deterministic HTML; the broad default retains all pointers, and constrained exact misses abstain. Independent fresh and repeated samples are reported separately. Given the correct subject, top-five increases from 25 to 28 (deterministic), 26 to 30 (E5) out of 36; this is not an automatic subject classifier. No norm-correctness or edit authorization. Official full source access rights and rigorous independent linguistic validation remain open.

## 0.12.0 alternative ranking, no added corpus

Substantive improvement to optional deterministic candidate retrieval; all 530 cards, 31 pointers, nine licensed supplements, classic and optional E5 default rankings persisted. The fielded ranker is explicitly chosen, no automatic model invocation, calibrated norm or claims of complete language coverage. Fresh independent 60 positives showed 37/46/50 vs classic 29/39/41; unrelated and ambiguity acceptance unchanged. The default's quotation-omission source remains preserved despite optional-fielded regression on that case; no tuning. Model reciprocal variant missed predeclared gate and stays research only. Source audit unchanged at 257/339, 253/321 and 237/266, explicitly no new source checks. Continue language-specific evidence and official permission work rather than treating citation count as ownership or completeness.

## 0.13.0 contextual writing and source access boundaries

44 distinct source-checked original notes (574 total), 31 topic pointers and all nine licensed supplements unchanged. Grammar agreement/form and lexical exceptions, clause/conjunction boundaries, capitalization and compound-writing, allowed lexical variants. Cumulative citation audit 263/339, 259/321 content and 243/266 leaves; six new terminal references verified without fresh complete outline enumeration. Many unlinked official topics overlap already represented facts. Classic and explicit fielded ranking and optional classic E5 formulas are unchanged, though expanded corpus can shift rankings. No model-specific tuning or automatic edit authorization. No new source or benchmark body included. Separate source investigations identified UD Bulgarian BTB noncommercial license and BulEnAC open-license archive access gap; no source corpus acquired. Full official data and linguist validation remain material gates.


## 0.14.0 exact-source bridge, not duplicate rules

All 23 residual terminal references assessed; two distinct new original notes, 576 total and 3 new card-linked sources. Standard cumulative citation 266/339, 262/321 content, 246/266 leaves. Other 20 are separately verified related/partial bridges to prior notes for exact-source navigation. They are outside structured citation metrics. No complete source body, official title/outline list, lexicon, all inflections/audio, source exceptions or complete official rule content. Map status does not establish full normative coverage. Same nine independent licensed supplements and 22 read-only MCP tools; natural ranking formulas unchanged. The source and linguist-validation prerequisites remain decisive.
