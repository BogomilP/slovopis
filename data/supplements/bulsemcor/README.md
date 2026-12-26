# Bulgarian Sense-Annotated Corpus: aggregate lexical evidence

**Publisher:** Department of Computational Linguistics, Institute for Bulgarian Language, Bulgarian Academy of Sciences. Project leader: Svetla Koeva. [Publisher and license](https://dcl.bas.bg/en/resources_list/bulsemcor/); [source ZIP](https://dcl.bas.bg/resources/BulSemCor-20230103.zip).

**Source and derivative:** [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/). The publisher's online distribution page expressly provides that license; the reviewed ZIP contains no standalone license notice. The original source includes extracts of existing texts, so Slovopis distributes only an independently built aggregate of ordinary lexical items and marked MWE units, not the archive or passage-level corpus text. Source URL, size and digest pin the exact downloaded version.

Suggested citation: Koeva, Sv. (2012). *Bulgarian Sense-annotated Corpus – between the tradition and novelty*. Études Cognitives / Studia Kognitywne 12, 181–198. ISSN 2080-7147.

The bundled gzip TSV contains only six columns: `kind, lemma, surface, sense_id, wordnet_id, count`. Rows count occurrences of a single lexical token or one explicitly annotated multiword lexical unit (MWE), not sentences. Sense identifiers and external WordNet labels are retained as source labels, without assuming that labels from different WordNet versions are interchangeable. No definitions are inferred. Multiple source senses for one spelling can appear as separate rows.

Changes from source: NFC normalization; acute stress marks removed; surface lowercased for aggregation; capitalized lemma forms, numbers, non-Cyrillic lexical strings, punctuation, and unsupported identifiers excluded. Parent-marked groups are included only if they contain 2–6 consecutive eligible words with consistent sense and WordNet labels and no internal sentence boundary. Multiword lemma values preserve component sequence within that marked lexical unit (not a verified canonical dictionary headword). Noncontiguous groups, groups crossing a sentence boundary, malformed or unsupported lexical items and singleton parent groups are excluded; their components are not counted as ordinary single-token rows. All ordered corpus sequences beyond individually marked lexical units, raw archive content, document/annotation identifiers and contextual metadata are omitted.

The counts in `build-report.json` refer to the actual downloaded archive, including elements excluded by these deliberately narrow filters; they need not equal descriptive overview figures on the publisher page. Frequencies are observations in a filtered historical corpus, not normative, current, general-population frequency or a guarantee of accepted usage.

Rebuild locally with an authorized archive matching the pinned SHA-256:

`python -B tools/build_bulsemcor.py source-downloads/bulsemcor/BulSemCor-20230103.zip`

The builder uses Python's standard library, reads the archive directly without extracting it, and produces sorted UTF-8 TSV with deterministic gzip headers plus the aggregate build report. Do not redistribute raw corpus text from this repository.
