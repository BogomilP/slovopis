> [!WARNING]
> **Development candidate — NOT INSTALLABLE.** This branch contains the ordinary draft v0.21.3 cardinal erratum (667 local notes; the 30 v0.21.2 additions are retained). The public installable release remains v0.21.1. Matching E5 vector regeneration and independent retrieval/release acceptance are outstanding. Do not install or update agents from this branch. The stable-edition figures, installation guide and checksum manifest below remain v0.21.1 references; this development tree is not a verified release package and the stable manifest is expected not to match it.

![Писмен български — a portable Bulgarian writing desk](assets/writing-desk.svg)

# Slovopis · Словопис

**Edition 0.21.1 · Offline runtime · 24 read-only tools**

**A Bulgarian writing desk for people and agents.** Ask about Bulgarian writing in the words you have, not the name of the rule you’re trying to remember. Look up a dialogue convention, find a word from its meaning, inspect a word’s inflected forms, or look up a verb’s documented syntactic constructions and compare already analyzed features to a historical thematic-class grid. The data, search indexes and interfaces stay in one offline folder.

[Open the Bulgarian field guide (PDF)](Guide-BG.pdf) · [Connect an agent](references/INTEGRATION.md) · [See exactly what’s included](references/SOURCES.md) · [Changes](CHANGELOG.md)

> **What this is:** an independent working companion to [БЕРОН](https://beron.mon.bg/). The 637 original notes and examples are available offline. The official pages are source pointers, **not** bundled copies. Community dictionary entries are not official spelling rulings.

### Authority-first reference

Prefer the exact current [БЕРОН rule or lexical entry](https://beron.mon.bg/rechnik/0). Use [ИБЕ–БАН Езикови справки](https://ibl.bas.bg/ezikovispravki/) and [Пиши правилно!](https://ibl.bas.bg/pishi_pravilno/) for context and case distinctions, [Речник на българския език](https://ibl.bas.bg/rbe/) for lexical/register evidence, and exact statutory sources only for their own scope. The BIPM SI Brochure supports technical quantity notation, not general Bulgarian orthography. The [authority inventory](references/AUTHORITY-SOURCES.md) distinguishes 637 primary notes (39 explicitly marked descriptive), 841 structured citation occurrences and 585 distinct source URLs; `assessment.evidence[].source_family` is a source-locator family, not a correctness verdict. For normative decisions, the official Ministry of Education and Science codified БЕРОН rule takes precedence. IBE consultations clarify its application; explainers and scholarly descriptions provide contextual evidence, not an override. Disclose material source disagreements and verify actual conditions instead of silently choosing a rank or rewriting.

### How much of БЕРОН is represented?

The complete same-day v0.9 public navigation metadata snapshot (26 December 2026) has 339 distinct IDs. Cumulative direct card/pointer citations rose from 181 in v0.6 to 263 in v0.13. Version 0.14 adds three verified terminal ID citations from two distinct new original clarifications. The standard audit now reports **267/339** navigation IDs, **263/321** content-bearing IDs, and **246/266** terminal IDs. **78.8% citation breadth is not 78.8% extraction, factual completeness or accuracy.** An independent v0.14 in-memory metadata check confirmed the same denominator. v0.15 and v0.16 add six and eighteen independently authored IBE-only case notes respectively and carry forward that exact dated v0.14 БЕРОН citation audit without a new live check or additional БЕРОН IDs; v0.17 verifies exactly one newly cited nonterminal source (/840) and retains the original full denominator. Two amended notes are explicit in a correction-aware historical ledger; no complete new navigation count, source body or outline is stored. v0.18 carries that exact audit forward unchanged; one separately verified official lexical example is not a numbered navigation ID. v0.19 keeps the same corpus and audit; v0.20 adds eleven independent IBE case notes without additional numbered БЕРОН references or a fresh navigation check. The unpublished v0.21.0 feature snapshot retained v0.20 knowledge. v0.21.1 corrects two existing cards in place, using already cited /491 and /540 official rules. The 637-card total, numbered citation breadth, observation dates and crosswalk remain unchanged; direct primary official-source cards increase from 383 to 384, not a new numbered ID.

All 23 previously uncited terminal destinations were examined individually. Three now cite the two new notes, while the other 20 have **separate source-to-note bridges** and are deliberately excluded from the citation figures. All 266 observed terminal destinations therefore have a structured citation/pointer or a selectively reviewed bridge, **not all official rule facts**. Of the 23 examined mappings, 18 are related prior evidence, two explicitly partial and three have a new clarification. Open [the source bridge](SOURCE-CROSSWALK.html) or query `bg_section` / `bg_coverage` with the exact source ID or URL to see the relevant local notes and limits. A related match is not an equivalence or a complete reproduction. The [citation-audit page](BERON-COVERAGE.html), [JSON audit](references/BERON-COVERAGE.json), CLI `beron-coverage` and MCP `bg_beron_coverage` retain the separate dated card/pointer counts. The official publisher separately reports about 2.4 million word forms and 746 inflection types in its [project description](https://beron.mon.bg/beron); the complete official lexicon, grammar text, exceptions and current advice are not bundled.

### What is actually known, missing or uncertain?

[Open the finite evidence review](FACT-COVERAGE.html) · [machine-readable audit](references/FACT-COVERAGE.json). All 637 original local notes are indexed individually (634 thematic, 3 orientation), with exact primary/supporting source URLs and descriptive-vs-normative source scope. A separately organized review covers **34 themes and 102 named checks**: 75 explicitly treated selected distinctions, zero remaining source-checked gaps from the previous ten-case queue, 19 unresolved/uncertain, 5 related-only and 3 missing official bulk resources. These are deliberately scoped local review questions, **not the total number of Bulgarian-language facts, rules, or exceptions**. The official atomized denominator is unknown. A reviewed bridge or source citation is not proof of complete coverage.

Use `bg_fact_coverage` or the `fact-coverage` CLI with `gaps`, `inventory`, `navigation`, `closure`, `authority`, `morphology`, `syntax`, `scope:grammar`, or an exact check/card ID or source URL. The ten previously checked gaps are mapped to eleven original local notes in the exact [closure ledger](references/FACT-CLOSURE-v200.json). The remaining 27 questions still need adjudication, stronger evidence or external data. The [morphology and syntax authority audit](references/MORPHOSYNTAX-AUTHORITY.md) separates publisher-reported counts and editions from independently licensed descriptive rows and from normative rule facts; no official total is asserted. All 266 observed terminal destinations have a structured locator or selective bridge; 52 nonterminal navigation IDs lack a structured locator. Distinguish those dated navigation counts from individual rule knowledge. No external API or official-source reproduction is necessary to consult the local ledger.

### Historical verb-pattern reference

Open [VERB-PATTERNS.html](VERB-PATTERNS.html), run the dependency-free CLI `verb-pattern`, or call `bg_verb_pattern`. The normalized historical research grid records ten thematic-vowel classes from Ruska Stancheva (2024), Table 19, printed pp. 47–48, and four aspect/transitivity profiles yielding 40 conceptual combinations. These are **not verified lexeme memberships or the complete 282 refined types reported in that study**, and not a current official 2025 type assignment. Supply only independently analyzed feature values for the representative slots and intended lexical sense. No lemma, surface-form analysis or generation takes place. Unknown/omitted values leave candidates open, while ambiguous values, graphic я, or raw aorist е require clarification; actual zero Ø is distinct from missing data. A match is a historical reference, not a normative verdict or editing authority. [Source and normalized adaptation](references/VERB-THEMATIC-CLASSES-2024.json) · [article, CC BY 4.0](https://doi.org/10.47810/PIBL.XXXVII.24.01).

### Important corrections in v0.21.1

* **Possessives:** [БЕРОН §21.2](https://beron.mon.bg/rechnik/540) requires the reflexive possessive for third-person self-possession. The [2018 direct IBE clarification](https://ibl.bas.bg/ezikovispravki/vaprosi/moy-i-svoy-mi-i-si-negov-ili-svoy-mu-ili-si-1/926) explicitly allows both ordinary and reflexive short forms for first/second-person self-possession. The earlier 2017 explainer conflicts on this point and is recorded as historical conflicting evidence, not current normative support. Establish the real subject and possessor before considering any change.
* **Count form:** [БЕРОН §§19.2.3.2–3](https://beron.mon.bg/rechnik/491) distinguishes the agreeing modifier from a disrupted quantity relation. Kuneva’s [2019 scholarly clarification, p. 170](https://doi.org/10.7546/BL.LXVI.19.04.11) explains why a preposition inside an agreeing modifier does not necessarily break that relation, unlike a separate partitive от-group. Determine the actual syntax, not merely the intervening words.

The corrected records, scope, and explicitly non-supportive historical conflict locator are in [CORRECTION-EPOCH-v211.json](references/CORRECTION-EPOCH-v211.json), also available via `fact-coverage errata` / `bg_fact_coverage {"query":"errata"}`. Ordinary lookup returns only corrected current records; exact obsolete records are in the opt-in [historical restoration archive](references/HISTORICAL-RESTORE-v211.json.gz), **not current guidance**. No new card or selected parent closure, and no authority to edit a manuscript automatically.

**Search limitation:** the independent broad correction-related test reached only 4/8 target prompts across the three modes (all four indirect count-form prompts missed; classic 2/8, fielded 1/8, E5 4/8, the same top-five totals as v0.20). It failed its original gate and is not promoted as a search improvement. This separate factual-safety repair verified all 16 independently prepared direct/context source diagnostics (including ambiguity and scope controls), 1,812 exact repeated historical rank-response hashes, and the absence of the obsolete assertion from active formats. The exact [limitation summary](references/BROAD-RETRIEVAL-LIMITS-v211.json) and [current safety validation](references/VALIDATION-v211-SAFETY.json) are separate from older research. Use exact card/source/errata lookups if an indirect search misses.

## Try it in a minute

**For a person:** extract the **entire** release ZIP, then double-click `START.html`. No app install, Python, account or local server. Open `Lexicon.html` for the additional synonym, definition, spelling, affix, hyphenation, frequency, morphology, transliteration, sense attestations, EuroVoc, historical IATE terminology and Bulgarian valency lookup. Open [VERB-PATTERNS.html](VERB-PATTERNS.html) for the separate historical feature grid. On a phone, use a browser that can open neighboring local files. If the file preview blocks scripts, the PDF still gives you all 637 notes. GitHub’s source viewer does not run the HTML app.

**For an agent:** point a local, file-capable agent to [SKILL.md](SKILL.md). A client with stdio MCP support can discover 24 read-only tools. Any agent that can run Python 3.8+ can use the JSON CLI instead. A cloud-only chat does not gain access to your computer just by receiving the ZIP. `bg_ask` and the JSON CLI now return an additive `assessment` object distinguishing exact reference selection, candidate suggestions and abstention, with source type and an explicit context-verification requirement. It never certifies or authorizes automatic edits. If you already know the broad subject, optionally restrict candidate search with `bg_ask {"query":"…","scope":"grammar"}`, the CLI `--scope grammar`, or the Ask-mode scope selector. This is a caller choice, not automated topic detection. For difficult natural-language cases also try the explicitly optional `ranking:"fielded"` (CLI `--ranking fielded`, browser Ask selector). It offers an alternate local candidate ranking without changing the existing default or using the optional model. Compare both sets of results; neither is a grammar verdict. If you have an exact БЕРОН reference such as `/2647`, use `bg_section {"query":"2647"}` or `bg_coverage {"query":"2647"}`. The 23 reviewed source crosswalk destinations return additive `source_crosswalk` evidence, status and source URL; use the local cards, check the exact context, and never infer full official coverage from related notes. The bridge is separate from natural ranking.

```bash
# From the extracted bg-writing-offline/ directory. On Windows, use py -3.
python3 scripts/bgref.py ask "What punctuation do I use when someone speaks?"
python3 scripts/bgref.py ask --scope grammar "Which article do I use in a direct address?"
python3 scripts/bgref.py ask --ranking fielded --scope grammar "Which article do I use in a direct address?"
python3 scripts/bgref.py meaning "a narrow strip of land connecting two larger pieces of land"
python3 scripts/bgref.py word книгите
python3 scripts/bgref.py section 3080
python3 scripts/bgref.py section 2647
python3 scripts/bgref.py coverage https://beron.mon.bg/rechnik/2647
python3 scripts/bgref.py synonyms красив
python3 scripts/bgref.py define-bg "сграда за книги"
python3 scripts/bgref.py morphology книгите
python3 scripts/bgref.py transliterate "Велико Търново"
python3 scripts/bgref.py section grammar
python3 scripts/bgref.py sense-context ръка
python3 scripts/bgref.py terminology "artificial intelligence"
python3 scripts/bgref.py iate-terms "renewable energy"
python3 scripts/bgref.py valency помагам --preposition на --limit 3
python3 scripts/bgref.py valency "разчитам (се)"
python3 scripts/bgref.py coverage usage
python3 scripts/bgref.py fact-coverage closure
python3 scripts/bgref.py fact-coverage errata
python3 scripts/bgref.py fact-coverage morphology
python3 scripts/bgref.py fact-coverage syntax
python3 scripts/bgref.py verb-pattern --present е --aorist о --imperfect е --aspect imperfective --transitivity transitive
```

| If you know… | Try… | What comes back |
| :-- | :-- | :-- |
| **The situation, not the rule** | Ask: `punctuation when someone speaks` | Ranked notes on dialogue, with new Bulgarian examples and an official section link. |
| **The concept, not the word** | Find a concept: `суша заобиколена от вода` | **остров**, with meaning and provenance. The strip-of-land example above returns **провлак**. |
| **A form in the text** | Words: `книгите` | Its headword entry and possible analyses under **книга**, including grammatical labels. |
| **An entire formatting topic** | Section: `3080` | 73 original notes structured by [the official text-formatting section](https://beron.mon.bg/rechnik/3080), including [§131, dialogue](https://beron.mon.bg/rechnik/3520). |
| **An exact residual source page** | Section: `2647` | Related original dialogue-dash notes, the checked source locator and explicit non-exhaustive scope. [Source bridge](SOURCE-CROSSWALK.html). |
| **A better word** | `synonyms красив` | Sense-grouped Bulgarian alternatives, with source and license. |
| **A Bulgarian definition** | `define-bg "сграда за книги"` | Native Bulgarian WordNet candidates such as библиотека. |
| **Independently analyzed verb features** | `verb-pattern --present е --aorist о --imperfect е --aspect imperfective --transitivity transitive` | Historical table match, not a confirmed lexeme type or a conjugation generator. |
| **A verb construction** | `valency завися --preposition от` | 10 source frame rows with an explicit `от` label; inspect the original meaning and frame, not a grammar verdict. |

### What a useful answer looks like

**Question:** “След въпроса на героя пиша ли главна буква при *попита тя*?”

**Entry to inspect:** [`tag`: Реплика и глагол за говорене](references/editorial-cards.json). The question mark belongs to the spoken question; the reporting verb is not the start of an independent action. Compare these two original examples:

> – Откъде знаеш? – попита Дани.  
> – Готова ли си? – Лора вдигна лампата. – Тогава влизаме.

Both examples are part of the offline guide. The official [БЕРОН section](https://beron.mon.bg/rechnik/3520) is there if you later want the exact wording.

## What is actually on disk?

| Layer | Included locally | Use it for |
| :-- | :-- | :-- |
| **Writing desk** | 637 independently written cards; multilingual topic routes; Bulgarian PDF | Dialogue, commas, agreement, articles, capitalization, compounds, sources and more. Includes syntax, targeted spelling, abbreviation and capitalization notes, including fact-specific article, agreement, contextual tense, variants and quotation grammar clarifications; not a complete grammar. |
| **Finite evidence review** | 34 themes, 102 selected checks, all 637 exact note IDs | Read independently reviewed selected cases, exact closure history, distinct authority domains and unresolved questions without mistaking locator breadth for completeness. [Human view](FACT-COVERAGE.html) · [JSON](references/FACT-COVERAGE.json). |
| **Exact-source bridge** | 23 individually reviewed known source destinations; 20 bridge-only outside standard card citation audit | Navigate exact source IDs to related local note IDs and context limits. [Human view](SOURCE-CROSSWALK.html) · [JSON evidence](references/BERON-SOURCE-CROSSWALK.json). |
| **Historical verb patterns** | 10 thematic classes × 4 conceptual profiles (40 combinations) | Match explicit analyzed features to the 2024 scholarly model; no surface analyzer, lexeme assignments or subtype inventory. [Offline grid](VERB-PATTERNS.html) |
| **Wiktionary via Kaikki** | 56,049 distinct headword strings; 58,435 records; 76,441 senses; 323,848 selected inflection-table rows | English glosses, tags, available IPA and descriptive word forms. Historical/dialectal entries can occur. |
| **UniMorph Bulgarian** | 55,730 lemma/form/feature rows for 2,468 lemmas | Compare grammatical analyses without guessing a paradigm. |
| **Meaning index** | 35,280 substantive senses, bilingual lexical links and concept cues | Find candidate Bulgarian words by description. The exact dictionary search retains more records. |
| **Formatting desk** | 73 original notes mapped to 30 directly linked and five deeper official text-formatting pages | Headings, paragraphs, lists, graphics, quotations, bibliography, dialogue, scripts, tests and mixed punctuation. [Coverage map](references/FORMATTING-COVERAGE.json). |
| **LibreOffice Bulgarian** | 78,238 dictionary rows + 1,626 suffix rules; 6,622 line-break patterns; 22,889 thesaurus heads / 51,763 synonym groups / 208,935 synonym slots | Independent spelling and affix evidence; candidate line breaks, sense-aware alternatives. GPL-2.0-only. |
| **BulTreeBank WordNet** | 4,959 synsets; 8,936 lemma rows; 4,969 native Bulgarian definitions | Native semantic definitions and synonym groups. CC BY 3.0. |
| **FrequencyWords 2018** | 50,000 historical subtitle token counts | Frequency hints, not literary norm. CC BY-SA 3.0 (pinned snapshot). |
| **MULTEXT-East v4** | 55,199 unique form/lemma/MSD rows; 40,909 surfaces; 22,981 raw lemma strings | Independent descriptive morphosyntax and available raw labels. CC BY-SA 4.0. |
| **Apertium Bulgarian** | 93,226 unique finite rows; 75,565 surfaces; 8,178 source lexical strings | Direction-aware finite morphology evidence; not a full transducer or normative headword list. GPL-3.0. |
| **Transliteration** | Letter mapping under the Bulgarian Transliteration Act, arts. 4–6 | Deterministic spelling aid, not identity certification or name translation. |
| **BulSemCor** | 25,540 filtered aggregate lexical/sense rows, including 2,393 contiguous MWE rows | Source sense IDs and observed counts, without corpus passages or definitions; CC BY-SA 4.0. |
| **EuroVoc 4.24** | 7,536 concepts · 10,428 BG / 17,452 EN preferred and alternative labels | Multilingual controlled terms from the EU, with original concept URIs; COM_REUSE. Not a general or legally certified translation dictionary. |
| **IATE 2019 (historical)** | 37,036 Bulgarian-centred concepts; 36,249 bilingual; 45,561 BG / 58,271 EN literal term rows | Specialist terminology with original concept IDs, source reliability/type/status. Explicitly historical, not current legal or certified translation; COM_REUSE. |
| **Bulgarian Valency Frame Lexicon (BVFL)** | 9,574 source frame-description rows, 1,895 distinct lemma strings, 3,369 nonempty lemma+gloss groups, 196 distinct WordNet sense keys | Inspect documented verb constructions, original syntactic trees and semantic labels; CC BY 3.0, CLaDA 2020 snapshot. Descriptive only, missing ≠ incorrect. |
| **Your imports** | Empty in a fresh copy; local text/OCR-ready sources can be added later | Search material you are entitled to use, with source, locator and hash. |

**Not on disk:** the full БЕРОН rulebook, original dictionary and official paradigms, official audio, daily Q&A or original site UI. The requested [home page](https://beron.mon.bg/), [preface](https://beron.mon.bg/rechnik/0) and [dialogue page](https://beron.mon.bg/rechnik/3520) each have an offline orientation or usage card. The [topic map](references/TOPICS.json) labels web-only topics explicitly; the [language coverage matrix](references/LANGUAGE-COVERAGE.json) lists the eight broad groups, source pointers and explicit gaps. Use `coverage` or MCP `bg_coverage` for exactly that evidence, not an estimate of correctness. See [the new syntax scope and sources](references/SYNTAX-v060-NOTES.md), [the road to broader official coverage](references/EXPANSION-NOTES.md) and [quality/completeness gates](references/QUALITY-ROADMAP.md) and a [licensed data request template](references/REQUEST-BG.md).

## Interfaces

| Interface | Best when | Start here |
| :-- | :-- | :-- |
| **Local browser** | You want to read or search now | Extract, open `START.html` or `Lexicon.html`; no subprocess or web server. |
| **MCP over stdio** | An agent can start a local tool process | [Setup and protocol](references/INTEGRATION.md) · [Codex](configs/codex.toml.example) · [Claude Desktop-style](configs/claude_desktop.json.example) · [generic](configs/generic-stdio.json.example) |
| **JSON CLI / JSONL** | Your agent can run a command but doesn’t speak MCP | `python3 scripts/bgref.py --help`; `dump words` streams the selected lexical corpus as JSONL. |
| **Agent skill** | You want the assistant to choose the right kind of evidence | [SKILL.md](SKILL.md) explains routing, provenance and how to handle uncertain results. |
| **Readable files** | No code execution is available | [Bulgarian field guide](Guide-BG.pdf), [cards as JSON](references/editorial-cards.json), [topic map](references/TOPICS.json). |

The MCP server exposes the original **`bg_ask`, `bg_meaning`, `bg_word`, `bg_forms`, `bg_section`, `bg_rules`, `bg_topics`, `bg_stats`** plus **`bg_synonyms`, `bg_define_bg`, `bg_spelling`, `bg_affix_forms`, `bg_hyphenate`, `bg_frequency`, `bg_morphology`, `bg_transliterate`, `bg_sense_context`, `bg_terminology`, `bg_iate_terms`, `bg_coverage`, `bg_valency`, `bg_beron_coverage`**. The optional additional tool, `bg_docs`, requires explicit `--include-private` when starting the server. It never writes to the collection. Client configuration examples are templates, not evidence that any product is installed or connected. [Optional Windows setup and rollback →](references/WINDOWS.md)

## How the offline search works

```text
Situation in English/Bulgarian  →  concept cues + fuzzy tokens + local 24-D intent index  →  rule / topic candidates
Definition or description      →  bilingual reverse-definition index                     →  word senses + attribution
Known spelling or word form    →  locally sharded headword + reverse-form indexes         →  entries + paradigms
Known headword / writing question → independent spelling, thesaurus, WordNet, line-break, frequency and additional morphology readers → source-specific evidence
Known verb lemma / WordNet key → pinned BVFL frame lookup (literal optional filters)      → descriptive syntax/meaning evidence
Cyrillic spelling or name      → statutory letter correspondence                        → transliteration (not certification)
```

No external inference calls, paid API, browser tracking, keys or background services. The intent index was built from the project’s own material, not a general pretrained language model. Results carry enough evidence to inspect them: examples and links for notes; grammatical tags and provenance for words. A relevance score is **not** a probability of correctness.

**How dependable is “search by idea”?** In the v0.1.1 baseline of 24 previously unseen, in-scope prompts, the intended topic was first for **15** and in the top three for **20**. Of two unrelated questions, one was rejected and one produced a false positive. This was not a representative benchmark. See the [baseline](references/INDEPENDENT-EVAL.json), [0.2.0 initial formatting evaluation](references/FORMATTING-ACCEPTANCE.json), [repeated-prompt regression after tuning](references/FORMATTING-REGRESSION.json), and [0.2.0 independent final evaluation](references/FORMATTING-FINAL-EVAL.json). On a separate fresh 0.2.0 sample, target sections were first on **9/12** and in the top three on **10/12**; exact target cards first on 6/12, top three 9/12. One of two unrelated prompts was rejected. Repeated-prompt scores after tuning are not independent. In 0.3.0’s broader writing test, the initial 22 unseen prompts scored **7/22** exact top-one and **14/22** top-three; after calibration the same prompts improved to **20/22** and **21/22** (regression only). A *different* frozen set of 20 unseen positive prompts yielded **4/20** exact top-one, **12/20** top-three, with both unrelated prompts rejected. The subsequent legacy-fix recheck preserved these scores. These earlier evaluations are not representative benchmarks: some specific queries about compound conjunctions, foreign surnames and agreement still miss, and related valid notes can rank instead of the intended exact card. [v0.3.0 validation](references/VALIDATION-v030.json) and [current feature validation](references/VALIDATION-v210-PATTERNS.json). Read the alternatives, especially on ambiguous wording.

## Optional: stronger conceptual search with local E5

The complete default kit works without any model or Python package installation. For difficult bilingual writing questions, a **separate opt-in** quantized multilingual encoder can improve candidate ranking on a CPU. It does not generate prose, contact a model API, or know whether an answer is officially correct.

In v0.4.0’s frozen independent 36-question evaluation (30 in-scope, 6 unrelated) using predeclared acceptable card matches:

| Engine | Top 1 | Top 3 | Top 5 | Unrelated rejected |
| :-- | --: | --: | --: | --: |
| Built-in deterministic | 10/30 | 16/30 | 20/30 | 6/6 |
| Optional local E5 fusion | **17/30** | **25/30** | **25/30** | 6/6 |

The independently frozen v0.5.0 natural-language sample (24 in-scope, 4 unrelated) gives:

| Engine | Top 1 | Top 3 | Top 5 | Unrelated rejected |
| :-- | --: | --: | --: | --: |
| Deterministic | 8/24 | 11/24 | 15/24 | 3/4 |
| Optional E5 fusion | **11/24** | **17/24** | **18/24** | 3/4 |

Neither engine rejected every unrelated question.

In v0.6.0 a separate frozen, independently authored syntax-intent sample (21 positives covering every added syntax card; four unrelated) yielded:

| Engine | Top 1 | Top 3 | Top 5 | Unrelated rejected |
| :-- | --: | --: | --: | --: |
| Deterministic | 10/21 | 12/21 | 14/21 | 4/4 |
| Optional E5 fusion | **13/21** | **15/21** | **16/21** | 4/4 |

The same earlier v0.5 questions were rechecked without tuning: top-one/top-three unchanged; deterministic top-five 14/24 (previously 15/24), optional fused top-five remains 18/24. This is a repeated regression, not another independent score. The new syntax sample still misses cases involving pronominal complements, nominalized nouns, predicative relations, clause roles and indirect questions. Direct valency lookup is separate from semantic ranking and retrieves exact source evidence.

**v0.7.0 independent writing sample** (frozen positive prompts spanning the newly added topics, plus unrelated questions): deterministic acceptable top-one/top-three/top-five **14/23, 19/23, 20/23**; optional E5 fusion **17/23, 20/23, 21/23**. Both rejected 3 of 4 unrelated prompts. On repeated v0.6 prompts, deterministic top-three moved from 12/21 to 11/21, while optional fusion was unchanged. On repeated v0.5 prompts, deterministic top-three/top-five moved from 11/24 and 14/24 to 12/24 and 13/24; fused moved from 17/24 and 18/24 to 16/24 and 17/24. Older queries can regress as the corpus expands. This is candidate retrieval, not rule correctness or proofreading.

**v0.8.0 independently frozen new sample** (28 positive, 6 unrelated, 2 ambiguous): deterministic top-one/three/five **12/28, 19/28, 20/28**, with 6/6 unrelated rejected; optional local E5 fusion **13/28, 21/28, 25/28**, with 5/6 unrelated rejected. Both abstained on one of two ambiguous prompts. The v0.7 and v0.5 exact repeated fixtures remained unchanged; repeated v0.6 deterministic results moved from 10/11/14 to 9/11/13 (one first and one top-five match lost), and fused remained 13/15/16. The independently authored development-only fixture was used to trial conservative cue gates, field adjacency and fusion guards; none passed the predeclared selection gate, so production scoring/fusion were preserved. See [development trials](references/RETRIEVAL-DEV-v080.json) and [v0.8 validation](references/VALIDATION-v080.json) for exact scope and misses. These are small, targeted retrieval samples; not universal accuracy.

**v0.9.0 independently frozen new sample** (34 positive, 6 unrelated, 3 deliberately ambiguous): deterministic top-one/three/five **24/34, 29/34, 30/34**, optional local E5 fusion **29/34, 32/34, 32/34**. Both rejected 5/6 unrelated; deterministic abstained on 1/3 ambiguous and E5 on 0/3. Both missed the intended conduct/receipt and incurable/indelible distinctions in natural paraphrases. Exact v0.8 repeated fixtures give 12/19/20 and 13/20/25 (fused top-three lost one); repeated v0.7 unchanged; repeated v0.6 deterministic top-three and fused top-five each gained one; repeated v0.5 deterministic top-three and fused top-five each lost one. The development-only set was checked separately. No production ranking/fusion change or tuning on these fixtures. See [v0.9 validation](references/VALIDATION-v090.json) and the frozen reports. These are targeted candidate-retrieval outcomes, not population accuracy.

**v0.10.0 independent frozen sample** (38 positive, 8 unrelated, 6 underspecified): deterministic top-one/three/five **18/38, 25/38, 29/38**, optional local E5 fusion **24/38, 31/38, 34/38**. Raw rejection of unrelated prompts was 8/8 and 7/8 respectively; raw ambiguity abstention 1/6 both. Every natural prompt in both modes requires context verification and never certifies/authorizes an edit. The new advisory recommendation requests clarification or abstains on 8/8 unrelated controls in both modes, and 3/6 ambiguous in deterministic versus 6/6 in E5 fusion. This is a conservative output policy, not proof of correct ambiguity detection. Both miss some feminine vocative, personal-name line-break and productive proper-name article prompts. The exact v0.9 sample ranks remain unchanged; repeated v0.8, v0.7, v0.6, v0.5 and development-only fixtures include modest losses (see [v0.10 validation](references/VALIDATION-v100.json)). No scoring or fusion rule changed, no post-test tuning.

This is a small targeted sample, not a population-wide accuracy claim. Some wrong and missed results remain, including secondary-source citation and article choice in adjective phrases. The model was tested locally on a cloud x86-64 CPU, not on all Windows hardware. Mean whole CLI time for each independently launched query was about 1.14s with E5 versus 0.088s without; warm model query median 12ms, peak isolated process memory about 586 MiB. The optional model and tokenizer occupy 135.5 MB uncompressed; additional Python dependencies are required. No installation or download is performed during queries.

### v0.11.0 — narrow your search when you know the area

On a new independent frozen sample (36 positive, 8 unrelated, 6 underspecified), the same prompts were searched both with no scope and with an explicit caller-supplied subject:

| Engine | Unscoped top 1 / 3 / 5 | Explicit-scope top 1 / 3 / 5 |
| :-- | --: | --: |
| Deterministic | 17 / 20 / 25 of 36 | **21 / 25 / 28 of 36** |
| Optional local E5 fusion | 18 / 25 / 26 of 36 | **23 / 27 / 30 of 36** |

No positive target was lost at these thresholds by selecting the fixture’s correct subject. Both engines rejected all eight unrelated controls with and without scope; neither raw-abstained on the six ambiguous controls by default, both abstained on one with scope. Advisory clarification or abstention remains only 2/6 and 5/6 ambiguous in the respective modes; every returned candidate still requires context verification. Both scoped engines missed some indirect gerund, article-in-address and repeated-conjunction questions. These are targeted retrieval outcomes, not proof of correct proofreading or automatic topic classification. The eight explicit choices are `orthography`, `grammar`, `punctuation`, `capitalization`, `compounds`, `names`, `formatting` and `usage`; online-only pointers are excluded in scoped mode. An exact reference outside scope abstains. Remove scope if you are uncertain or results are thin. All 247 old-corpus default outputs per engine were unchanged before adding the new cards; the expanded corpus has minor repeated-fixture changes (v0.10 deterministic unchanged, E5 top-three and top-five each lose one). See [v0.11 validation](references/VALIDATION-v110.json) and [the writing scope](references/WRITING-v110-NOTES.md). No post-test tuning.


### v0.12.0 — optional fielded search: a second way to ask

The default is deliberately unchanged. A new fully local, dependency-free **fielded** mode weighs exact and productive fuzzy token matches across each original note’s title, English label, bilingual cues, explanation and example. It normalizes field length and saturates repeated terms, rather than counting a long pile of similar matches. Start with classic retrieval; when a question is indirect or the desired distinction seems buried, explicitly try the alternative, with or without a known scope.

| Fresh independent sample · 60 positives | Top 1 | Top 3 | Top 5 |
| :-- | --: | --: | --: |
| Classic deterministic (unchanged) | 29 | 39 | 41 |
| **Fielded deterministic (opt-in)** | **37** | **46** | **50** |
| Classic optional E5 fusion (unchanged) | 33 | 48 | 48 |

Both deterministic modes rejected 10/12 unrelated prompts and raw-abstained on 1/12 ambiguous prompts. The fielded mode found seven more top-three targets and nine more top-five targets, but still misses some syntax and usage cases. Across seven repeated older fixtures, top-five scores were equal or higher in aggregate for each, not every query. A known quotation-omission question about source `/3401` loses its top-three position in fielded mode; the existing classic behavior is preserved. The new reciprocal E5 experiment (40/50/51) fell short of the predeclared top-three improvement threshold versus classic E5 (33/48/48), so it is **not deployed**. No post-test tuning. The new fielded result describes only possible matches and requests context/source verification. It preserves exact locators and inherited no-match behavior, bypasses the optional model, and reports chosen versus actual ranking with a reason; the classic default remains byte-for-byte compatible. This is measured targeted evidence retrieval, not proof of correct proofreading. [Method, tradeoffs and frozen reports](references/RETRIEVAL-v120-NOTES.md) · [v0.12 validation](references/VALIDATION-v120.json).


### v0.13.0 — more distinct facts, frozen source-checked evaluation

44 new original notes (574 total). Classic/default and all alternate interfaces and formulas remain unchanged, but rankings may shift with the larger collection. An independent author froze 44 source-checked natural-language prompts (22 Bulgarian, 22 English), plus eight unrelated and six ambiguous controls, after corpus freeze. Every target tests one precise premise rather than the correctness of all statements in its card.

| Current fresh targeted sample · 44 positives | Top 1 | Top 3 | Top 5 |
| :-- | --: | --: | --: |
| Classic deterministic | 31 | 38 | 39 |
| **Fielded deterministic (opt-in)** | **39** | **40** | 40 |
| Classic optional E5 fusion | 33 | **40** | **43** |

All three rejected 8/8 unrelated prompts. None raw-abstained on the six ambiguous prompts; the advisory asked for clarification or abstention on 2/6 classic, 6/6 fielded and 4/6 E5. Repeated-`нито` closure and `нито че` boundary have new distinct evidence. Misses remain around emphatic repetition with `ли`, fronted clauses, analytical hyphens, cause/purpose wording and conjunction-adjacent address. On the prior v0.12 sample, classic top-three/five remained 39 and rose 41→42; fielded fell 46→44 and 50→48; E5 fell 48→47 at both thresholds. Across eight earlier fixtures, net top-five deltas were −1, −2 and 0 respectively; all predeclared regression guards passed. Not every query improved. No post-test tuning. [Original coverage, sources, misses and limitations](references/WRITING-v130-NOTES.md) · [Frozen detailed evaluation](tests/V130-RETRIEVAL-RESULT.json) · [v0.13 validation](references/VALIDATION-v130.json).

### v0.21.0 — unpublished historical feature snapshot (prior evidence only)

The independently licensed Stancheva (2024) thematic grid is a distinct source reference and feature-matching tool, not a new normative writing card, official lexical assignment or corpus-ranking change. The 637 original notes, 31 online pointers, 634 thematic notes, 34 themes and 102 selected checks (75 explicit; 27 unresolved; ten prior closures), standard citation audit edition v0.20.0, source crosswalk and optional v0.20 E5 vectors remain unchanged. No new retrieval improvement is asserted. The [v0.21 feature verification](references/VALIDATION-v210-PATTERNS.json) and [exact historical-response comparison](tests/V210-PATTERNS-STABLE-PARITY.json) are separate from archived [v0.20 knowledge validation](references/VALIDATION-v200.json). A separately proposed expanded fact corpus failed its preregistered independent retrieval gate (7/10 versus the required 9/10 union top-five) and was not promoted. That unpublished snapshot contained none of those proposed new rule cards; v0.21.1 likewise adds no new cards. Its corrected corpus is distinct and the prior feature-only parity is historical evidence only.

### v0.20.0 — selected fact-gap closure, official morphology and syntax boundaries

Eleven original source-linked notes explicitly address the ten previously verified local gaps: spelling by meaning, abbreviations, proper name alternatives, person versus abstract referents, register, compound conjunctions and historical/current lexical variants. All previous note IDs and original source bytes are retained. The same 34 themes and 102 selected checks now have 75 explicit, 0 remaining source-checked from the former queue, 19 uncertain, 5 related-only and 3 missing external resources. [Exact closure history](references/FACT-CLOSURE-v200.json) documents the prior question, new question, card IDs, and exact relevant sources. It is not complete official coverage.

The [2025 BAS Press Grammatical Dictionary](https://press.bas.bg/bg/eBooks-105/show-106%28124%29) is a distinct first-edition morphology authority (the publisher states over 90,000 lexemes). БЕРОН separately reports 746 inflection types and about 2.4m forms, not independently enumerated here. Neither total is a count of individual normative rule facts; the final edition type total and complete syntax rule denominator remain unverified. [The independent scope audit](references/MORPHOSYNTAX-AUTHORITY.md) locates the source, actual sample lexical pages, rights limits, dated research counts and local descriptive morphology/valency row counts. No whole official dictionary, text or data is bundled.

Frozen ten new-case prompts reach top-five 9/10 classic, 9/10 explicit fielded, and 10/10 optional E5; all modes reject only 2/4 unrelated and no ambiguous prompts. The union is not a single list, and retrieval does not certify grammatical correctness. All 15 repeated historical dataset aggregate top-five deltas were within the sealed gate (−1/+2/−1). The [historical v0.20 validation](references/VALIDATION-v200.json) preserves exact inputs and benchmark evidence.

### v0.19.0 — a quantifiable evidence ledger, not a fictional completeness percentage

The new evidence explorer adds `bg_fact_coverage` (23rd read-only MCP tool), matching JSON CLI, offline human page linked from the reader and a PDF summary. It keeps all 626 existing cards, 31 pointers, nine licensed supplements, source routes, classic/fielded/E5 ranker source and vectors exactly unchanged. See [the release checklist](references/FACT-REVIEW-CHECKS-v190.json), [machine-readable ledger](references/FACT-COVERAGE-v190.json), and [deterministic compatibility protocol](tests/V190-STABLE-PROTOCOL.md). Query `status:source_checked_gap` for the ten prioritized, individually sourced closure questions.

A separate predeclared comparison experiment was **not promoted**. On 18 independently selected positive targets classic top-five 11, fielded 13; interleaved comparison 13, with median eight unique candidates. At equal variable candidate budget fielded reached 16, comparison 13; only 2/4 unrelated were raw-rejected, missing two gates despite lower warm paired latency. The stable tool retains the established separate searches. The same fixture replay on stable v0.19 returned classic 11/18, opt-in fielded 13/18 and local E5 12/18 top-five, exact to prior v0.18. No new retrieval improvement or autonomous grammaticality verdict is claimed. [Exact current stable parity evidence](tests/V190-STABLE-PARITY.json).

### v0.18.0 — 626 practical notes, with more context-sensitive distinctions

Twelve new independently written case notes cover emphatic dialogue particles, conventional versus parenthetical phrases, literal position versus sequencing, integrated prepositional phrases, standalone connector-adverbs, the short article in `ето го`, conditional auxiliary and participle agreement, the imperative of `присвоя`, proximity versus approximate distance, the two meanings of `безкрай`/`без край`, festival terminology and centuries written in Roman or Arabic numerals. All prior 614 records are byte-identical. The 23 exact checked URLs include an official БЕРОН lexical example and IBE scholarly evidence; the numbered rule citation audit is unchanged. The festival register note is descriptive, not a mandatory correction. [Editorial review](references/V180-EDITORIAL-REVIEW.json) · [Predeclared retrieval protocol](tests/V180-EVAL-PROTOCOL.md).

| Frozen genuinely new target prompts (11) | Top 1 | Top 3 | Top 5 |
| :-- | --: | --: | --: |
| Classic, default | 7 | 9 | 10 |
| Fielded, opt-in | 11 | 11 | 11 |
| Optional E5 fusion | 7 | 9 | 9 |

Union top-five: 11/11; a separately excluded source-close diagnostic reached top-five in all modes. All modes reject 4/4 unrelated prompts, but none raw-rejects the four ambiguous cases. Explicit ambiguity/intent checks and no-edit/no-verdict contract remain mandatory. Eight old-card controls showed unchanged top-three/top-five versus v0.17. At the historical gate, thirteen repeated fixtures showed net top-five changes of −5 classic (the allowed boundary), −1 fielded and 0 E5: meaningful new coverage, **not an across-the-board ranking improvement**. The `присвоя` imperative query missed classic/fused; the Roman/Arabic century query missed fused. Consider alternate fielded retrieval after an indirect classic miss; never infer context solely from a rank. [Full frozen results](tests/V180-RETRIEVAL-RESULT.json) · [Current validation](references/VALIDATION.json).

### v0.17.0 — 614 practical notes, two transparent corrections

Fourteen independently source-checked additions cover article in a caption/fragment, object complements and spoken/written usage; prepositions before lists and shared complements; prose versus SI quantity-spacing; two comma distinctions; fused versus separate `невинаги`/`не винаги`; capitalization and quotation marks for program initialisms; `именик`/`именник`, gender of `старейшина`, article position in onion denominations, and verb conjugation. [Editorial audit](references/V170-EDITORIAL-REVIEW.json) · [Correction ledger](references/CORRECTION-EPOCH-v170.json) · [Dated source observation](references/BERON-TARGETED-OBSERVATION-v170.json).

**Important writing correction:** in an authorial reporting clause after direct speech, ordinary words do not acquire a sentence-initial capital merely because of a dash; inherent proper names retain capitalization. Exact card `tag` distinguishes this from a separate authorial sentence. The direct-address article note also clarifies substantivized adjectives, ordinals and participles. Historical versions remain intact; do not read an older record as current guidance.

| New-note targeted sample · 14 queries | Top 1 | Top 3 | Top 5 |
| :-- | --: | --: | --: |
| Classic | 10 | 12 | 12 |
| Fielded (opt-in) | **12** | 12 | **13** |
| Optional E5 fusion | 10 | 12 | **13** |

Across the three modes the union covered 13/14 new questions (not a single system’s ranked list), with the shared-complement-preposition question missed by all three. Both corrected-note queries were found; one direct-address question was quarantined as a targeted diagnostic rather than independent generalization evidence. Every mode rejected 3/4 unrelated requests; none raw-abstained on the four ambiguous questions (advisory clarify/abstain: 2/4 classic, 4/4 fielded and fused). Across 12 repeated historical fixtures, net top-five deltas were +1/+1/0. All preregistered gates passed without tuning on the test. [Frozen evaluation](tests/V170-RETRIEVAL-RESULT.json) · [Current validation](references/VALIDATION.json). These are retrieval measures, not proof of correct proofreading.

### v0.16.0 — 600 practical notes, with more grammar in context

Eighteen independently authored and checked distinctions from IBE–BAS consultations and specialist articles: tense in speech/thought clauses, present participles retaining се, permissible negative-perfect and verb-variant forms, pronoun/participle agreement with a human-denoting neuter noun, two difficult comma constructions, article placement in rank or definition phrases, masculine count form for a legal-entity contractor, implied number-unit gender, noun/lexical distinctions and grammatical agreement around a preserved exact quotation. See [the editorial source/overlap audit](references/V160-EDITORIAL-REVIEW.json) and [authority inventory](references/AUTHORITY-SOURCES.md). All 582 earlier cards, their cues, the 23-source crosswalk, and nine supplemental datasets remain unchanged. No new БЕРОН IDs or new whole-site source check; the exact text-formatting desk still contains 73 mapped notes.

| Fresh independent sample · 26 positives | Top 1 | Top 3 | Top 5 |
| :-- | --: | --: | --: |
| Classic deterministic | 16 | 22 | 22 |
| Fielded deterministic (opt-in) | **19** | 20 | 21 |
| Classic optional E5 fusion | 16 | 22 | **23** |

Of the 18 new-fact prompts, every mode found 17 within its top five and the union across three modes found all 18 (not one ranked list). Default and fused missed the embedded-quotation agreement example; fielded missed the subject-like initial да-clause example. Each mode raw-rejected three of four unrelated prompts, but **none of four ambiguous prompts**; the advisory recommended clarify/abstain in 1/4 classic and 4/4 fielded/fused ambiguous cases. All no-edit and context/no-verdict flags remain mandatory. Fresh eight old-fact top-three/five remained unchanged; across 11 repeated historical fixtures, net top-five changes were −4 classic, −2 fielded, −3 fused. All prospective release gates passed with no post-test tuning. Newly added useful evidence can still displace older search results. [Frozen evaluation](tests/V160-RETRIEVAL-RESULT.json) · [v0.16 validation](references/VALIDATION-v160.json).

### v0.15.0 — authority-first practical writing

Six distinct IBE specialist cases: agreement with numbered/lettered referents, personal ability versus impersonal possibility, agreement under a modal construction, negative future, the spelling and meaning of заимствам, and both acceptable signature punctuation variants. All earlier card records are preserved. Source-family metadata is additive on existing read-only tools; no ranking formula or automatic proofreading change. See [the v0.15 authority inventory](references/AUTHORITY-SOURCES-v150.json) and [validation](references/VALIDATION-v150.json). The independent fresh sample has 20 positive, four unrelated and four ambiguous questions: classic top-one/three/five **13/15/18**, fielded **15/18/19**, E5 fused **13/16/16**. For 12 new-fact questions, top-five was 11/12 classic, 12/12 fielded and 11/12 E5; all six notes were retrieved, and the optional cross-mode top-five union covered all 12 (not a single top-five list). Every mode raw-rejected 3/4 unrelated and 1/4 ambiguous; the advisory requested clarification/abstention for 3/4 classic and 4/4 alternate/fused ambiguous questions. Ten repeated historical top-five deltas were net 0, +2, +1; the fresh earlier-fact subset retained classic and fielded counts, with one top-five loss for E5. All prospective release gates passed; these are retrieval measures, not proofreading success.

### v0.14.0 — verified exact-source bridges without duplicate cards

23 residual terminal references were individually assessed. Instead of creating a card just for each link, two distinct clarifications were added (initial capitalization in independent headings/table text, and separate `ни` with specified verbal forms); 20 remaining destinations are related/partial bridges. Use `bg_section` or `bg_coverage` for an exact mapped source. These are navigation and original evidence, not official source bodies or instructions to edit text. The natural search formula is unchanged.

| Current fresh targeted sample · 16 positives | Top 1 | Top 3 | Top 5 |
| :-- | --: | --: | --: |
| Classic deterministic | 3 | 6 | 9 |
| **Fielded deterministic (opt-in)** | **8** | **10** | **12** |
| Classic optional E5 fusion | 3 | 6 | 9 |

All four new-specific prompts were within the top five in every mode; the 12 prior-fact positives had exactly equal top-one/three/five counts to a separate actual v0.13 run. All six unrelated controls rejected; raw ambiguity abstention 0/4, with advisory clarification/abstention 2/4 classic and 4/4 alternate/fused. Across nine repeated historical fixtures the aggregate top-five change was zero in each mode, with modest individual gains/losses. Both new facts and many known facts are still only candidate matches; the natural search misses some gerund-subject, compound repetition, count and dialogue prompts. Exact-source crosswalk selection separately passed all ID/URL mappings; it does not imply the natural search solved them. No post-test tuning. [Coverage and limitations](references/WRITING-v140-NOTES.md) · [Frozen detailed evaluation](tests/V140-RETRIEVAL-RESULT.json) · [Current validation](references/VALIDATION.json).

To enable it deliberately, follow [the separate model-pack instructions](references/SEMANTIC-PACK.md). Select the local model-enabled Python interpreter and start the existing MCP server with an absolute verified `--semantic-pack` directory. Fused ranking is used when configured; `--semantic-strategy supplement` preserves the old result order and exposes additional semantic candidates separately. Without the pack or on verification failure the tool falls back to the built-in engine. The HTML reader remains dependency-free and deterministic; optional E5 is available via CLI and MCP only. The immutable E5 model/tokenizer remain unchanged. The same pinned optional E5 model works unchanged with the byte-identical v0.18/v0.19 corpus using its previously verified v0.18 vector-only update applied in a new directory. Earlier vector indexes are corpus-bound and do not match the v0.18/v0.19 corpus; it falls back safely unless explicitly upgraded. No new model downloads needed for an already verified pack. The v0.20 pack matched the unpublished feature-only v0.21.0 snapshot. It does not match the corrected v0.21.1 corpus: regenerate its version-bound vectors separately from the same verified immutable model/tokenizer, or use the dependency-free modes. No new model download is required for an already verified model. Explicit fielded ranking and historical feature matching never invoke the optional model.

## Rule-evidence quality and known gaps

We maintain an isolated, pinned, answer-key-blind evaluation of the 118-question Bulgarian spelling/grammar subset of DCL-IBL's [BulMMLU](https://github.com/DCL-IBL/BulMMLU-Dataset). The independently mapped v0.4 corpus had direct rule coverage for 21 cases, partial support for 56, no relevant card for 40, and one ambiguous case. After 0.5's source-reviewed additions, a separate predeclared mapping identified 25 directly supported cases, 57 partial, 35 unsupported and one ambiguous. On the v0.5 **repeated-source diagnostic** the deterministic top-five result contained directly relevant evidence for all 25 direct cases; fused E5 did so for 23. Both retrieved the predeclared partial evidence in only 2/57 cases. Even unsupported questions generated candidates: do not infer correct answers from those candidates.

Independent answer-key-blind v0.9 review of the same 118 rows found **26 direct, 58 partial, 33 unsupported, one ambiguous**. On the frozen v0.9 map deterministic top-five found 25/26 direct, fused 20/26; both found 2/58 partial. On the unchanged v0.5 map deterministic top-five remains 25/25, fused fell from 23/25 to 20/25. More source coverage can still produce retrieval regressions. These remain historical v0.9 BulMMLU results; v0.10 through v0.17 do not re-score the public benchmark or imply new answer accuracy.

These are deliberately bounded source-evidence retrieval results, not multiple-choice answer accuracy or test of actual proofreading correction. The source question text, choices and answer keys are excluded from the shipped dataset, training and retrieval indexes. See [benchmark reproduction](tests/benchmarks/README.md), [complete evaluation](references/VALIDATION.json), and [quality/completeness gates](references/QUALITY-ROADMAP.md). Official comprehensive paradigms, pronunciation/audio, exact rulebook text and many lexical exceptions are still missing.

## Verb constructions: what the new valency reference actually says

The optional preposition and definition filters select literal evidence from the original CLaDA Bulgarian Valency Frame Lexicon. `valency помагам --preposition на` finds 24 main-frame rows, `valency завися --preposition от` finds ten. `valency разчитам` keeps both the exact and explicitly marked optional-reflexive source headings; no guessing a sense. Each source row carries its gloss, original syntactic/semantic tree, raw mapping keys, and provenance. The source rows are curated candidate constructions, not word-frequency observations or mandatory complement rules. In this snapshot some familiar verbs are missing; absent frames or blank definitions never establish grammatical error. See the [BVFL source notice](data/supplements/bvfl/README.md) and [agent interface](references/INTEGRATION.md).

## Bring your own authorized material

```bash
python3 scripts/bgref.py import-file "/path/to/your-notes.txt" \
  --source "My editorial notes, 2026" --rights "My original text"
python3 scripts/bgref.py docs "ключова дума"
```

The importer accepts local UTF-8 TXT, MD, JSONL (`title`, `text`, optional `locator`), static HTML with text, and text-based PDFs **if** `pdftotext` is already available. No crawling, OCR, dynamic-page capture or original-layout reproduction. Keep the originals separately. Adding a rights label is not a grant of rights.

**Private by default:** imported text is stored unencrypted in `data/private.local.js`, ignored by Git and not exposed through MCP unless explicitly enabled. Re-imports of the same file are deduplicated. Do not copy or share a working folder containing private imports. A locally run tool does not prevent an agent from forwarding the excerpts it reads to its own model provider.

## Maintain the project

```bash
python3 scripts/verify.py
python3 -m unittest discover -s tests -p "test_*.py" -v
```

- [Builds and Git releases](references/BUILD.md) · [Acceptance checks](references/VALIDATION.json) · [Change history](CHANGELOG.md)
- [Data provenance, field coverage and reuse](references/SOURCES.md) · [Project license and notices](LICENSE.md)
- [How to contribute a rule or test](CONTRIBUTING.md) · [Draft request for official data](references/REQUEST-BG.md)

The code is MIT; original notes are CC BY 4.0. Wiktionary-derived material is CC BY-SA 4.0 and UniMorph Bulgarian and the pinned FrequencyWords snapshot are CC BY-SA 3.0. Independent LibreOffice data are GPL-2.0-only and BTB-WN definitions/lemmas and the separate CLaDA 2020 BVFL are CC BY 3.0, MULTEXT-East Bulgarian v4 data are CC BY-SA 4.0, and Apertium Bulgarian data and finite derivatives remain GPL-3.0. See the [source roadmap](SOURCE-ROADMAP.md). These grants do not cover БЕРОН. Source attribution is preserved in each record. No remote or Internet connection is required to use the project.
