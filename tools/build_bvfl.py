#!/usr/bin/env python3
"""Build Slovopis' separate pinned CLaDA Bulgarian Valency Frame Lexicon source.

Only the exact publisher-supplied 2020 archive is accepted. No download, archive
path extraction, external DTD, or external entities. Preserve every source FD
row, raw tags/attrs, mixed gloss markup and substantive text/tails; omit only
formatting whitespace. The derived data remains CC BY 3.0 under its own notice.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import io
import gzip
import json
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'source-downloads/ValencyLexicon-BG-ver1.0.zip'
SOURCE = {
    'name': 'Bulgarian Valency Frame Lexicon (BVFL)',
    'credit': '© 2020 BulTreeBank Group, IICT–BAS',
    'archive_name': 'ValencyLexicon-BG-ver1.0.zip',
    'archive_sha256': '607ebe2b8e630d4a87be34da92e94bd82552ca53a60479fa38458809a0771ec7',
    'archive_bytes': 286110,
    'xml_member': 'ValencyLexicon-BG-ver1.0.xml',
    'xml_sha256': '06c73c7c05ee2b2612c7a2cbfe28fb34fd6db59bcedf8348e9b114c332baae19',
    'xml_bytes': 3957833,
    'readme_member':'ReadMe-BVFL.docx',
    'readme_sha256':'906f241c5b392ebf5a8d6728d9470f14ff4300554e01b6ec1a2a46cb911b98e4',
    'license': 'CC BY 3.0',
    'license_url': 'https://creativecommons.org/licenses/by/3.0/',
    'archive_url': 'https://clada.iict.bas.bg/LanguageResourcesBG/BVFL/ValencyLexicon-BG-ver1.0.zip',
    'catalogue_url': 'https://clada-bg.eu/dictionaries-and-lexical-bases/',
    'authority': 'descriptive lexical evidence; not БЕРОН or a norm',
}
DTD = b'<!DOCTYPE Extract SYSTEM "BTB.dtd">'
NOTICE = ('Only evidence in this pinned resource is listed. Frames combine surface syntactic structure '
          'and ontology labels; rows are not sentence attestations or usage-frequency counts. They do not prove obligatoriness or license an automatic correction. '
          'The preposition filter checks explicit labels in the main frame (including nested subframes), not frames embedded in the definition. '
          'Absence or an empty definition does not imply ungrammaticality. Human interpretation is required.')


def _key(s):
    return ' '.join(unicodedata.normalize('NFC', s).casefold().split())


def _query(s, name, maximum=256):
    if not isinstance(s,str) or not s.strip() or len(s)>maximum or any(ord(c)<32 for c in s):
        raise ValueError(f'{name} must be a nonempty single-line string of at most {maximum} code points')
    return _key(s)


def read_pinned(path=ARCHIVE):
    """Fail closed on wrong archive, never extract paths or load any external DTD."""
    with Path(path).open('rb') as f:
        b=f.read(SOURCE['archive_bytes']+1)
    if len(b)!=SOURCE['archive_bytes'] or hashlib.sha256(b).hexdigest()!=SOURCE['archive_sha256']:
        raise ValueError('archive does not match the reviewed CLaDA 2020 snapshot')
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        if sorted(z.namelist())!=['ReadMe-BVFL.docx',SOURCE['xml_member']]:
            raise ValueError('unexpected pinned archive layout')
        member=z.getinfo(SOURCE['xml_member'])
        if member.file_size!=SOURCE['xml_bytes']:
            raise ValueError('unexpected XML size')
        x=z.read(member)
    if len(x)!=SOURCE['xml_bytes'] or hashlib.sha256(x).hexdigest()!=SOURCE['xml_sha256']:
        raise ValueError('XML does not match the reviewed snapshot')
    if x.count(DTD)!=1:
        raise ValueError('unexpected doctype; XML not parsed')
    x=x.replace(DTD,b'',1)
    if b'<!DOCTYPE' in x.upper() or b'<!ENTITY' in x.upper():
        raise ValueError('unreviewed DTD or entity declarations; XML not parsed')
    root=ET.fromstring(x)
    if root.tag!='BTB' or not all(e.tag=='FD' and [n.tag for n in e]==['lemma','def','F'] for e in root):
        raise ValueError('unexpected frame layout')
    return root


def _tree(e,include_tail=True):
    """Preserve all XML element tags, attributes, substantive text and tail text."""
    d={'tag':e.tag}
    if e.attrib: d['attributes']=dict(e.attrib)
    if e.text and e.text.strip(): d['text']=e.text
    if len(e): d['children']=[_tree(c) for c in e]
    if include_tail and e.tail and e.tail.strip(): d['tail']=e.tail
    return d


def _signature(e,include_tail=False):
    return json.dumps(_tree(e,include_tail),ensure_ascii=False,sort_keys=True,separators=(',',':'))


def _aliases(lemma):
    """Expand only explicit optional reflexive notation, not inferred inflections."""
    m=re.fullmatch(r'(.+) \((се|си)\)',lemma)
    return (m[1],m[1]+' '+m[2]) if m else ()


def _preps(frame):
    # Preserve raw labels/phrases and delimiters. Don't infer role or compulsion.
    labels=[]
    for prep in frame.iter('Prep'):
        for w in prep.findall('w'):
            if w.text and w.text.strip() and w.text not in labels: labels.append(w.text)
    return labels


def _supports_prep(labels,query):
    if query is None: return True
    return any(query==_key(label) or ('/' in label and query in {_key(x) for x in label.split('/') if x.strip()}) for label in labels)


def _keys(definition):
    raw=definition.get('cwn','')
    return [x for x in raw.split('@@@') if x] if raw else []


def _definition_text(d):
    # The nine source definitions with nested F markup have the actual gloss in
    # child tails, not d.text. Do not mix internal frame labels into the gloss.
    return ''.join([d.text or '',*(c.tail or '' for c in d)])


class SourceBVFL:
    def __init__(self,path=ARCHIVE):
        self.root=read_pinned(path)
        self.exact=defaultdict(list);self.alias=defaultdict(list);self.wordnet=defaultdict(list)
        for row,e in enumerate(self.root,1):
            lemma=e.findtext('lemma') or ''
            self.exact[_key(lemma)].append(row)
            for alias in _aliases(lemma): self.alias[_key(alias)].append(row)
            for key in _keys(e.find('def')): self.wordnet[key].append(row)

    def row(self,n):
        e=self.root[n-1]; d=e.find('def'); f=e.find('F')
        return {'row_id':f'bvfl-2020:{n:05d}', 'lemma':e.findtext('lemma'),
                'definition':_definition_text(d) or None,'definition_attributes':dict(d.attrib),
                'definition_layout':'mixed_embedded_frame' if len(d) else ('plain' if _definition_text(d).strip() else 'blank'),
                'definition_tree':_tree(d) if len(d) else None,
                'embedded_definition_frame_preposition_labels':_preps(d) if len(d) else [],
                'wordnet_sense_keys':_keys(d),'explicit_preposition_labels':_preps(f),
                'frame_tree':_tree(f), 'row_position':n}

    def stats(self):
        defs=set(); nonempty=set(); identities=set(); frames=set(); skeletons=set(); labels=Counter(); maps=Counter(); keys=set()
        mapped=compound=links=no_defs=with_prep=notes=nested=definition_embedded=mixed_definitions=embedded_supplement_preps=0
        for e in self.root:
            lemma=e.findtext('lemma') or '';d=e.find('def');f=e.find('F');text=_definition_text(d);definition=(lemma,text)
            defs.add(definition)
            if text.strip():nonempty.add(definition)
            else:no_defs+=1
            ks=_keys(d)
            if ks:mapped+=1;links+=len(ks);keys.update(ks);maps[d.get('cwn')]+=1
            if len(ks)>1:compound+=1
            shape=_signature(f);frames.add(shape);identities.add(_signature(e,True))
            skeletons.add(tuple(k.tag for k in f.iter()))
            preps=_preps(f);labels.update(preps);with_prep+=bool(preps)
            notes+=bool(f.tail and f.tail.strip());nested+=sum(1 for _ in f.iter('F'))-1
            definition_embedded+=sum(1 for _ in d.iter('F'));mixed_definitions+=bool(len(d));embedded_supplement_preps+=bool(_preps(d))
        return {'source':SOURCE,'frame_description_rows':len(self.root),'distinct_source_lemma_strings':len({e.findtext('lemma') for e in self.root}),
                'distinct_normalized_lemmas':len(self.exact),'distinct_lemma_definition_groups_including_blank':len(defs),
                'distinct_nonempty_lemma_definition_groups':len(nonempty),'rows_with_blank_definition':no_defs,
                'distinct_complete_row_content_excluding_formatting_whitespace':len(identities),
                'duplicate_complete_row_content_count':len(self.root)-len(identities),
                'distinct_top_level_frame_trees_including_semantics':len(frames),'distinct_tag_sequence_skeletons':len(skeletons),
                'additional_F_elements_nested_inside_main_frames':nested,'additional_F_elements_inside_definition_markup':definition_embedded,
                'total_F_elements':len(self.root)+nested+definition_embedded,'rows_with_mixed_definition_markup':mixed_definitions,
                'rows_with_embedded_definition_preposition_labels':embedded_supplement_preps,'rows_with_nonempty_text_after_top_level_frame':notes,
                'rows_with_wordnet_mapping':mapped,'distinct_raw_mapping_values':len(maps),'rows_with_multiple_wordnet_keys':compound,
                'wordnet_links_including_repetition':links,'distinct_wordnet_sense_keys':len(keys),
                'rows_with_explicit_preposition_labels':with_prep,'distinct_raw_preposition_labels':len(labels),
                'optional_reflexive_source_lemma_count':sum(bool(_aliases(e)) for e in {x.findtext('lemma') for x in self.root}),
                'lookup_keys_including_explicit_reflexive_aliases':len(set(self.exact)|set(self.alias)),
                'lookup_key_to_source_lemma_links':sum(len({self.root[n-1].findtext('lemma') for n in self.exact.get(q,[])+self.alias.get(q,[])}) for q in set(self.exact)|set(self.alias)),
                'lookup_keys_with_exact_and_explicit_alias_collision':len(set(self.exact)&set(self.alias)),
                'counts_caveat':'Lemma strings and distinct lemma+definition strings are observed groups, not verified linguistic sense IDs. Mixed definitions preserve their embedded tree and gloss tails, but the lookup preposition filter uses the main frame only. Rows may repeat identical content; all are retained.', 'interpretation':NOTICE}



def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,required=True,help='reviewed publisher ZIP; see source notice')
    p.add_argument('--out',type=Path,default=ROOT/'data/supplements/bvfl')
    args=p.parse_args(argv)
    source=SourceBVFL(args.archive)
    stats=source.stats()
    expected={'frame_description_rows':9574,'distinct_source_lemma_strings':1895,'distinct_nonempty_lemma_definition_groups':3369,'rows_with_blank_definition':3,'distinct_complete_row_content_excluding_formatting_whitespace':9569,'distinct_top_level_frame_trees_including_semantics':9447,'total_F_elements':9604,'rows_with_mixed_definition_markup':9,'rows_with_wordnet_mapping':960,'distinct_wordnet_sense_keys':196,'rows_with_explicit_preposition_labels':3812,'distinct_raw_preposition_labels':67,'lookup_keys_including_explicit_reflexive_aliases':2548,'lookup_key_to_source_lemma_links':2549}
    for key,value in expected.items():
        if stats[key]!=value:raise ValueError('reviewed source count mismatch: '+key)
    data={'source':SOURCE,'stats':stats,'rows':[source.row(i) for i in range(1,len(source.root)+1)]}
    # Canonical JSON used by CLI and the exact same data as a browser literal.
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/'frames.json.gz').open('wb') as f:
        with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=9) as z:z.write(raw)
    browser='SUPLOAD("bvfl",'+raw.decode('utf-8').replace('\u2028','\\u2028').replace('\u2029','\\u2029')+');\n'
    (args.out/'browser.js').write_text(browser,encoding='utf-8',newline='\n')
    report={'source':SOURCE,'counts':stats,'derived_json_bytes':len(raw),'derived_json_sha256':hashlib.sha256(raw).hexdigest(),'files':{n:{'bytes':(args.out/n).stat().st_size,'sha256':hashlib.sha256((args.out/n).read_bytes()).hexdigest()} for n in ('frames.json.gz','browser.js')},'transform':'every FD row retained; generated IDs are original 1-based position in this pinned archive; complete main/embedded-definition trees and original substantive text/attributes, whitespace-only nodes omitted; no source archive or administrative README contact details published; no inference'}
    (args.out/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:report[k] for k in ('derived_json_bytes','derived_json_sha256','files')},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
