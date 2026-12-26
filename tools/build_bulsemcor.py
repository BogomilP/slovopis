#!/usr/bin/env python3
"""Build a narrowly scoped aggregate-only derivative of the official CC BY-SA corpus.
The archive is never extracted to disk. Pin the source version and digest; fail closed.
No passage, sentence sequence, file/document ID, parent-group ID, user or date is emitted.
"""
import argparse, collections, gzip, hashlib, io, json, re, unicodedata, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
SHA='ac54c6454f8e6f47365a350ed255181328d1825ec72c8be411753ce326d48555'
SOURCE='https://dcl.bas.bg/resources/BulSemCor-20230103.zip'
PUBLISHER='https://dcl.bas.bg/en/resources_list/bulsemcor/'
MEMBERS={f'BulSemCor/p{i:02}.txt' for i in range(1,15)}
HEAD=('kind','lemma','surface','sense_id','wordnet_id','count')
WORD=re.compile(r'[а-яѝ]+(?:-[а-яѝ]+)*\Z')
WN=re.compile(r'(?:BUL-[0-9]+|eng-30-[0-9]+-[anvb]|bg-[0-9]+L)\Z')
SENSE=re.compile(r'[0-9]{1,30}\Z')

def norm(s):
    return unicodedata.normalize('NFC',unicodedata.normalize('NFD',s).replace('\u0301','')).strip()

def fields(a):
    # Exclude capitalized lemma forms (often proper names), digit/symbol metadata,
    # non-Bulgarian strings, malformed source senses. Casefold surface for aggregation.
    lemma=norm(a.get('l',''));surface=norm(a.get('w','')).lower()
    sense=a.get('s','');wn=a.get('wn','')
    if not (WORD.fullmatch(lemma) and WORD.fullmatch(surface) and SENSE.fullmatch(sense) and WN.fullmatch(wn)):
        return None
    return lemma,surface,sense,wn

def aggregate(path):
    if path.stat().st_size!=1686550 or hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError('Archive size or SHA-256 differs from reviewed source; re-review rights and structure before use')
    counts=collections.Counter();stats=collections.Counter()
    with zipfile.ZipFile(path) as z:
        entries={i.filename for i in z.infolist() if not i.is_dir()}
        if entries!=MEMBERS or len(z.infolist())!=15 or sum(i.file_size for i in z.infolist())>11_000_000:
            raise ValueError('Unexpected archive members or uncompressed size')
        for filename in sorted(MEMBERS):
            payload=z.read(filename)
            if b'<!DOCTYPE' in payload.upper() or b'<!ENTITY' in payload.upper():
                raise ValueError('Unsupported XML declarations')
            root=ET.fromstring(payload)
            if root.tag!='text' or any(e.tag!='word' or len(e) for e in root):
                raise ValueError('Unexpected XML structure')
            groups=collections.defaultdict(list)
            for i,e in enumerate(root):
                a=e.attrib;stats['word_elements']+=1
                if a.get('s'):stats['sense_tagged_elements']+=1
                if a.get('p'):
                    groups[a['p']].append((i,a));stats['parented_word_elements']+=1
                else:
                    if not a.get('s'):
                        stats['unparented_without_sense']+=1;continue
                    f=fields(a)
                    if f is None:stats['single_excluded_nonlexical_or_proper']+=1;continue
                    counts[('single',*f)]+=1;stats['single_included']+=1
            for components in groups.values():
                stats['parent_groups']+=1
                # A non-contiguous group could be a separated idiom; do not reconstruct it.
                # A single-component group is not treated as an MWE. Cap component count.
                if not 2<=len(components)<=6:
                    stats['mwe_excluded_length']+=1;continue
                if any(b[0]!=a[0]+1 for a,b in zip(components,components[1:])) or any(a.get('e') for _,a in components[:-1]):
                    stats['mwe_excluded_discontinuous_or_sentence_boundary']+=1;continue
                f=[fields(a) for _,a in components]
                if not all(f):
                    stats['mwe_excluded_nonlexical_or_proper']+=1;continue
                if len({(x[2],x[3]) for x in f})!=1:
                    stats['mwe_excluded_inconsistent_sense']+=1;continue
                # Join only the source-marked lexical unit; no surrounding words.
                # This is its observed component lemma sequence, not a canonical dictionary MWE.
                counts[('mwe',' '.join(x[0] for x in f),' '.join(x[1] for x in f),f[0][2],f[0][3])]+=1
                stats['mwe_included']+=1;stats['mwe_component_elements_included']+=len(f)
    return counts,stats

def build(source,out):
    counts,stats=aggregate(source)
    out.mkdir(parents=True,exist_ok=True)
    file=out/'sense-attestations.tsv.gz'
    # Stable row order, UTF-8 bytes, explicit LF, fixed gzip header timestamp and no filename.
    with file.open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=9) as gz:
            with io.TextIOWrapper(gz,encoding='utf-8',newline='\n') as f:
                f.write('\t'.join(HEAD)+'\n')
                for k,v in sorted(counts.items()):
                    f.write('\t'.join((*k,str(v)))+'\n')
    report={
      'source':'Bulgarian Sense-Annotated Corpus (BulSemCor), 2023-01-03 distribution',
      'publisher':'Department of Computational Linguistics, Institute for Bulgarian Language, Bulgarian Academy of Sciences',
      'source_url':SOURCE,'publisher_url':PUBLISHER,
      'source_size_bytes':1686550,'source_sha256':SHA,'source_license':'CC BY-SA 4.0','license_url':'https://creativecommons.org/licenses/by-sa/4.0/',
      'derived_data_license':'CC BY-SA 4.0',
      'source_archive_notice':'Publisher page explicitly states CC BY-SA 4.0. No separate license file is present in reviewed ZIP.',
      'changes':'Aggregate-only deterministic derivative: normalized NFC/lower surface; ordinary Cyrillic lexical strings only; removed proper-title-like capitalized lemmas, symbols, numbers, all context and per-document annotation metadata; only independently verified contiguous MWE groups of 2–6 components with consistent identifiers; no sense definitions or ordered corpus excerpts.',
      'source_counts':dict(stats),
      'aggregate_rows':len(counts),
      'single_rows':sum(k[0]=='single' for k in counts),
      'mwe_rows':sum(k[0]=='mwe' for k in counts),
      'distinct_component_lemmas_or_sequences':len({k[1] for k in counts}),
      'distinct_surfaces_or_sequences':len({k[2] for k in counts}),
      'distinct_sense_ids':len({k[3] for k in counts}),
      'distinct_wordnet_ids':len({k[4] for k in counts}),
      'count_sum':sum(counts.values()),
      'derived_filename':file.name,'derived_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'derived_size_bytes':file.stat().st_size,
      'citation':'Koeva, Sv. (2012). Bulgarian Sense-annotated Corpus – between the tradition and novelty. Études Cognitives / Studia Kognitywne 12, 181–198. ISSN 2080-7147.',
    }
    (out/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('--out',type=Path,default=ROOT/'data/supplements/bulsemcor')
    args=p.parse_args();print(json.dumps(build(args.source,args.out),ensure_ascii=False,indent=2))
