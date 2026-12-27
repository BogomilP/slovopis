# Morphology and syntax: authority and measurement boundaries

**Slovopis 0.20.0 · Source review: 27 December 2026.** This is a source-linked overview of the independent [authority audit](MORPHOSYNTAX-AUTHORITY-AUDIT.json), not a copy of the official grammar or a reconstruction of its datasets. The sources below describe different objects; none supplies a verified denominator for every normative fact about Bulgarian.

## 1. Official website morphology

[БЕРОН — about the platform](https://beron.mon.bg/beron) reports **746 inflection types** and approximately **2.4 million word forms**. These are publisher-reported counts, not a local independent enumeration. We checked representative public lexical pages for [вдъхна](https://beron.mon.bg/leksema/1e5ed818ec589cfbd902e577f1dc5c11) and [акумулационен](https://beron.mon.bg/leksema/d758ce4da2d2c6942dbccc6639a292cc), which expose individual forms and type-membership counts. This does not establish that the complete assignments, paradigms, lexical exceptions or forms were checked. No official bulk morphology has been bundled, and the number of complete local official type records is **unknown**, not measured as a percentage.

## 2. The 2025 academic grammatical dictionary

The publisher’s listing for [Граматичен речник. Флективни типове в българския книжовен език](https://press.bas.bg/bg/eBooks-105/show-106%28124%29), first edition, ISBN 978-619-245-568-2, describes coverage of **more than 90,000 lexemes**; the exact lexical count and complete final edition type count were not independently established. The accompanying [IBL 2025 annual report](https://ibl.bas.bg/wp-content/uploads/2026/02/%D0%9E%D1%82%D1%87%D0%B5%D1%82_%D0%98%D0%91%D0%95_2025.pdf#page=15) describes the scholarly classification and connection to online morphology. The reviewed PDF was 288 file pages; the publisher/report describes 285 numbered pages. We independently matched sample representatives [баща](https://beron.mon.bg/leksema/6d753798f9a6b25599fd2788994a2817) and [такъв](https://beron.mon.bg/leksema/c201061bc777dd8f6e4c6c924648d65b) to public lexical pages, but did not verify embedded PDF hyperlink targets directly.

Free download is not an open-data license. The 2025 book identifies copyright holders and no reuse license was established. Slovopis does not redistribute the book, its editorial descriptions, examples, paradigms or member lists. Use the publisher’s landing page for a legitimate reference copy.

## 3. Historical verb-type research

A [2024 study by R. Stancheva](https://ibl.bas.bg/izvestiya/wp-content/uploads/2024/09/01_Stancheva_2024_IIBE-XXXVII_7-56.pdf#page=44), DOI [10.47810/PIBL.XXXVII.24.01](https://doi.org/10.47810/PIBL.XXXVII.24.01), reports **282 verb types**, approximately 21,000 verb lemmas and 72 singleton types. The article identifies CC BY 4.0 licensing. The audit documents changes in two type membership counts between the 2024 study and the 2025 book; consequently the historic 282 cannot be asserted as the final 2025 verb-type count or added to the live website’s 746.

## 4. Local independent morphology records

The audit records exact descriptive rows from bundled, independently sourced morphology resources:

| Resource | Rows | Unit / independent lexical-string count |
|---|---:|---|
| UniMorph Bulgarian | 55,730 | Lemma/form/feature analysis; 2,468 distinct lemma strings |
| MULTEXT Bulgarian | 55,199 | Unique morphology rows; 22,981 distinct raw lemma strings |
| Apertium Bulgarian | 93,226 | Finite directional rows; 8,178 distinct source lexical strings |
| Wiktionary/Kaikki Bulgarian | 323,848 | Selected inflected-form rows; 56,049 distinct headword strings |

These record units and lexical scopes differ and overlap. Do not sum them, compare them directly with publisher lexeme/form totals, or use absence from these datasets as an error verdict. The local `bg_forms` and `bg_morphology` routes retain source provenance and return descriptive evidence, not official type assignments.

## 5. Syntax and valency

The [IBL normative grammar project’s second stage](https://ibl.bas.bg/normativna-gramatika-na-savremenniya-balgarski-ezik-vtori-etap/) concerns syntax as a separate domain. Its [2025 institutional progress report](https://ibl.bas.bg/wp-content/uploads/2026/02/%D0%9E%D1%82%D1%87%D0%B5%D1%82_%D0%98%D0%91%D0%95_2025.pdf#page=4) reports that the second stage was accepted in July 2025 and that text preparation for a monograph about simple syntactic groups had been completed. Neither fact verifies a published, complete normative syntax inventory. A [2021 bounded study of noun/preposition and preposition/noun structures](https://ibl.bas.bg/wp-content/uploads/2021/06/Sbornik_s_dokladi_CONFIBL2021_tom_2_FINAL.pdf#page=40) offers a specific scholarly classification, not a complete grammar. Slovopis also indexes 9,574 independent BVFL frame-description rows, representing 1,895 source lemma strings. These are descriptive valency evidence, not equivalent to syntactic rule totals or an authoritative normative correction decision.

## 6. Normative facts, selected closures and limits

The [finite review checklist](FACT-REVIEW-CHECKS.json) has 102 named questions across 34 themes. This edition contains 637 independently authored notes (634 with thematic scope and three source/orientation notes). Eleven new notes explicitly address the ten source-checked gaps identified in v0.19, leaving **75 explicit selected facts, five related-only checks, 19 uncertain checks, three missing external-dataset checks and zero of those particular previously checked gaps**. The [closure ledger](FACT-CLOSURE-v200.json) preserves prior and current checks, exact new card IDs, source locators, and archived input hashes. Open uncertainty is not equivalent to a negative result, and closing a selected check is not a claim that every exception in its official source is covered.

The [БЕРОН numbered navigation hierarchy](https://beron.mon.bg/rechnik/0), morphology types, dictionary lexemes, word forms, syntax constructions, independent local data and individual normative statements have different numerators and denominators. No single percentage of Bulgarian factual coverage is justified. No official normative correctness verdict or automatic edit is authorized merely by retrieving an entry. Always verify the actual context and cited authority.

Offline inspection: `python -B scripts/bgref.py fact-coverage authority`, `morphology`, `syntax`, or `closure`; MCP: `bg_fact_coverage` with the corresponding query. The [static human-readable report](../FACT-COVERAGE.html) and [machine-readable matrix](FACT-COVERAGE.json) expose the same finite evidence boundaries.
