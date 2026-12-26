![Писмен български — a portable Bulgarian writing desk](assets/writing-desk.svg)

# Slovopis · Словопис

**Edition 0.3.0 · Offline runtime · 16 read-only tools**

**A Bulgarian writing desk for people and agents.** Ask about Bulgarian writing in the words you have, not the name of the rule you’re trying to remember. Look up a dialogue convention, find a word from its meaning, or inspect a word’s inflected forms. The data, search indexes and interfaces stay in one offline folder.

[Open the Bulgarian field guide (PDF)](Guide-BG.pdf) · [Connect an agent](references/INTEGRATION.md) · [See exactly what’s included](references/SOURCES.md) · [Changes](CHANGELOG.md)

> **What this is:** an independent working companion to [БЕРОН](https://beron.mon.bg/). The 282 original notes and examples are available offline. The official pages are source pointers, **not** bundled copies. Community dictionary entries are not official spelling rulings.

## Try it in a minute

**For a person:** extract the **entire** release ZIP, then double-click `START.html`. No app install, Python, account or local server. Open `Lexicon.html` for the additional synonym, definition, spelling, affix, hyphenation, frequency, morphology and transliteration tools. On a phone, use a browser that can open neighboring local files. If the file preview blocks scripts, the PDF still gives you all 282 notes. GitHub’s source viewer does not run the HTML app.

**For an agent:** point a local, file-capable agent to [SKILL.md](SKILL.md). A client with stdio MCP support can discover sixteen read-only tools. Any agent that can run Python 3.8+ can use the JSON CLI instead. A cloud-only chat does not gain access to your computer just by receiving the ZIP.

```bash
# From the extracted bg-writing-offline/ directory. On Windows, use py -3.
python3 scripts/bgref.py ask "What punctuation do I use when someone speaks?"
python3 scripts/bgref.py meaning "a narrow strip of land connecting two larger pieces of land"
python3 scripts/bgref.py word книгите
python3 scripts/bgref.py section 3080
python3 scripts/bgref.py synonyms красив
python3 scripts/bgref.py define-bg "сграда за книги"
python3 scripts/bgref.py morphology книгите
python3 scripts/bgref.py transliterate "Велико Търново"
python3 scripts/bgref.py section grammar
```

| If you know… | Try… | What comes back |
| :-- | :-- | :-- |
| **The situation, not the rule** | Ask: `punctuation when someone speaks` | Ranked notes on dialogue, with new Bulgarian examples and an official section link. |
| **The concept, not the word** | Find a concept: `суша заобиколена от вода` | **остров**, with meaning and provenance. The strip-of-land example above returns **провлак**. |
| **A form in the text** | Words: `книгите` | Its headword entry and possible analyses under **книга**, including grammatical labels. |
| **An entire formatting topic** | Section: `3080` | 73 original notes structured by [the official text-formatting section](https://beron.mon.bg/rechnik/3080), including [§131, dialogue](https://beron.mon.bg/rechnik/3520). |
| **A better word** | `synonyms красив` | Sense-grouped Bulgarian alternatives, with source and license. |
| **A Bulgarian definition** | `define-bg "сграда за книги"` | Native Bulgarian WordNet candidates such as библиотека. |

### What a useful answer looks like

**Question:** “След въпроса на героя пиша ли главна буква при *попита тя*?”

**Entry to inspect:** [`tag`: Реплика и глагол за говорене](references/editorial-cards.json). The question mark belongs to the spoken question; the reporting verb is not the start of an independent action. Compare these two original examples:

> – Откъде знаеш? – попита Дани.  
> – Готова ли си? – Лора вдигна лампата. – Тогава влизаме.

Both examples are part of the offline guide. The official [БЕРОН section](https://beron.mon.bg/rechnik/3520) is there if you later want the exact wording.

## What is actually on disk?

| Layer | Included locally | Use it for |
| :-- | :-- | :-- |
| **Writing desk** | 282 independently written cards; multilingual topic routes; Bulgarian PDF | Dialogue, commas, agreement, articles, capitalization, compounds, sources and more. Broader selected coverage, not a complete grammar. |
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
| **Your imports** | Empty in a fresh copy; local text/OCR-ready sources can be added later | Search material you are entitled to use, with source, locator and hash. |

**Not on disk:** the full БЕРОН rulebook, original dictionary and official paradigms, official audio, daily Q&A or original site UI. The requested [home page](https://beron.mon.bg/), [preface](https://beron.mon.bg/rechnik/0) and [dialogue page](https://beron.mon.bg/rechnik/3520) each have an offline orientation or usage card. The [topic map](references/TOPICS.json) labels web-only topics explicitly; the [language coverage matrix](references/LANGUAGE-COVERAGE.json) lists the available broad groups, source pointers and explicit gaps. See [the road to broader official coverage](references/EXPANSION-NOTES.md) and a [licensed data request template](references/REQUEST-BG.md).

## Interfaces

| Interface | Best when | Start here |
| :-- | :-- | :-- |
| **Local browser** | You want to read or search now | Extract, open `START.html` or `Lexicon.html`; no subprocess or web server. |
| **MCP over stdio** | An agent can start a local tool process | [Setup and protocol](references/INTEGRATION.md) · [Codex](configs/codex.toml.example) · [Claude Desktop-style](configs/claude_desktop.json.example) · [generic](configs/generic-stdio.json.example) |
| **JSON CLI / JSONL** | Your agent can run a command but doesn’t speak MCP | `python3 scripts/bgref.py --help`; `dump words` streams the selected lexical corpus as JSONL. |
| **Agent skill** | You want the assistant to choose the right kind of evidence | [SKILL.md](SKILL.md) explains routing, provenance and how to handle uncertain results. |
| **Readable files** | No code execution is available | [Bulgarian field guide](Guide-BG.pdf), [cards as JSON](references/editorial-cards.json), [topic map](references/TOPICS.json). |

The MCP server exposes the original **`bg_ask`, `bg_meaning`, `bg_word`, `bg_forms`, `bg_section`, `bg_rules`, `bg_topics`, `bg_stats`** plus **`bg_synonyms`, `bg_define_bg`, `bg_spelling`, `bg_affix_forms`, `bg_hyphenate`, `bg_frequency`, `bg_morphology`, `bg_transliterate`**. The optional seventeenth tool, `bg_docs`, requires explicit `--include-private` when starting the server. It never writes to the collection. Client configuration examples are templates, not evidence that any product is installed or connected. [Optional Windows setup and rollback →](references/WINDOWS.md)

## How the offline search works

```text
Situation in English/Bulgarian  →  concept cues + fuzzy tokens + local 24-D intent index  →  rule / topic candidates
Definition or description      →  bilingual reverse-definition index                     →  word senses + attribution
Known spelling or word form    →  locally sharded headword + reverse-form indexes         →  entries + paradigms
Known headword / writing question → independent spelling, thesaurus, WordNet, line-break, frequency and additional morphology readers → source-specific evidence
Cyrillic spelling or name      → statutory letter correspondence                        → transliteration (not certification)
```

No external inference calls, paid API, browser tracking, keys or background services. The intent index was built from the project’s own material, not a general pretrained language model. Results carry enough evidence to inspect them: examples and links for notes; grammatical tags and provenance for words. A relevance score is **not** a probability of correctness.

**How dependable is “search by idea”?** In the v0.1.1 baseline of 24 previously unseen, in-scope prompts, the intended topic was first for **15** and in the top three for **20**. Of two unrelated questions, one was rejected and one produced a false positive. This was not a representative benchmark. See the [baseline](references/INDEPENDENT-EVAL.json), [0.2.0 initial formatting evaluation](references/FORMATTING-ACCEPTANCE.json), [repeated-prompt regression after tuning](references/FORMATTING-REGRESSION.json), and [0.2.0 independent final evaluation](references/FORMATTING-FINAL-EVAL.json). On a separate fresh 0.2.0 sample, target sections were first on **9/12** and in the top three on **10/12**; exact target cards first on 6/12, top three 9/12. One of two unrelated prompts was rejected. Repeated-prompt scores after tuning are not independent. In 0.3.0’s broader writing test, the initial 22 unseen prompts scored **7/22** exact top-one and **14/22** top-three; after calibration the same prompts improved to **20/22** and **21/22** (regression only). A *different* frozen set of 20 unseen positive prompts yielded **4/20** exact top-one, **12/20** top-three, with both unrelated prompts rejected. The subsequent legacy-fix recheck preserved these scores. The new evaluation is not a representative benchmark: some specific queries about compound conjunctions, foreign surnames and agreement still miss, and related valid notes can rank instead of the intended exact card. [Full evaluation and versioned validation](references/VALIDATION.json). Read the alternatives, especially on ambiguous wording.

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

The code is MIT; original notes are CC BY 4.0. Wiktionary-derived material is CC BY-SA 4.0 and UniMorph Bulgarian and the pinned FrequencyWords snapshot are CC BY-SA 3.0. Independent LibreOffice data are GPL-2.0-only and BTB-WN definitions/lemmas are CC BY 3.0, MULTEXT-East Bulgarian v4 data are CC BY-SA 4.0, and Apertium Bulgarian data and finite derivatives remain GPL-3.0. See the [source roadmap](SOURCE-ROADMAP.md). These grants do not cover БЕРОН. Source attribution is preserved in each record. No remote or Internet connection is required to use the project.
