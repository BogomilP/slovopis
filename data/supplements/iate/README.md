# IATE historical Bulgarian–English specialist terminology

**Source:** IATE (InterActive Terminology for Europe), terminology database of EU institutions and bodies. [Official dataset catalog](https://data.europa.eu/data/datasets/iate), [machine-readable catalog](https://data.europa.eu/api/hub/search/datasets/iate), distribution ID `472aec57-7cbe-4df5-b21e-f842a5a31a6d`, [exact full TBX ZIP](https://iate.europa.eu/em-api/artifacts/full-tbx).

**Reuse:** The official catalog assigns **COM_REUSE**, European Commission reuse notice, to this exact ZIP distribution; see [Commission Decision 2011/833/EU](https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng). Acknowledge the original European Union source and the modifications described here; do not imply EU endorsement or misrepresent the source. Third-party rights and personal data are not granted by this general policy. The reviewed ZIP has only one TBX member, no standalone license notice, and the header identifies IATE as source.

**Important edition caveat:** The endpoint returned the **26 February 2019 export** (archive member `IATE_export_26022019.tbx`, server Last-Modified 30 September 2019) when retrieved on 26 December 2026. This is a historical snapshot, **not the current live IATE database**. Do not rely on it for current legislation, legally authoritative translations, definitive terminology or normative Bulgarian grammar/spelling.

**Modifications:** The derived gzip JSONL retains concepts that contain at least one eligible Bulgarian literal, original concept identifiers, original raw subject-field strings, and Bulgarian/English literal terms with available categorical metadata. English-only concepts and all other languages are omitted. Labels retain source spelling, case, punctuation and spaces apart from standard XML character decoding; long/multiline/control-character/contact-like strings are excluded. Term flags are raw codes from the source; no status is inferred from absence. No definitions, prose examples, notes, source references, annotation/person metadata or raw source archives are included.

The source is kept separate from EuroVoc and other Slovopis resources. A label shared by multiple concepts does not make the concepts equal. Bulgarian and English forms under a single concept are potential specialist-language equivalents, not automatically valid translations in a specific text. Original domain codes and term-type/status/reliability metadata are pointers for checking context, not independent Slovopis quality judgments.

Rebuild using the pinned, independently reviewed source archive:

`python -B tools/build_iate.py source-downloads/iate/full-tbx.zip`

This dependency-free builder streams the ZIP member without extracting it, rejects unexpected source bytes or XML/ZIP structure, disables external DTD/entity processing, and writes deterministic gzip JSONL. The exact source and derivative sizes, SHA-256 digests, filtering counts and metadata observations are in `build-report.json`. Updating to another export requires revisiting its catalog/rights and source structure rather than silently accepting changed bytes.
