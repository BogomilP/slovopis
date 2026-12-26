#!/usr/bin/env python3
"""Stream the pinned public historical IATE full TBX into BG-centred literal terms.

No extraction of archive members, DTD retrieval, external entities, copied definitions,
notes, source references, person/document data, or other languages. Retains only terms
and narrowly validated categorical metadata. Re-review source rights/digest for updates.
"""
import argparse,collections,gzip,hashlib,io,json,re,zipfile
from pathlib import Path
from xml.parsers import expat

ROOT=Path(__file__).resolve().parents[1]
SOURCE='https://iate.europa.eu/em-api/artifacts/full-tbx'
CATALOG='https://data.europa.eu/api/hub/search/datasets/iate'
DISTRIBUTION='472aec57-7cbe-4df5-b21e-f842a5a31a6d'
LICENSE='https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng'
SHA='ac50c2a701484f3108eec6aea80ee23b5da0c0a2062fd5cc72790ac57ccf5c6f'
SIZE=112828998
MEMBER='IATE_export_26022019.tbx'
INFLATED=1859969923
ZIP_CAP=140*1024*1024
INFLATED_CAP=2*1024*1024*1024
DOMAIN=re.compile(r'[0-9]{1,6}(?:,\s*[0-9]{1,6})*\Z')
ENTRY=re.compile(r'IATE-[0-9]{1,15}\Z')
FLAG=re.compile(r'[A-Za-z][A-Za-z0-9-]{0,62}\Z')
SENSITIVE=re.compile(r'(?i)https?://|www\.|\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|\b(?:\d{3}[- .]?){3,}\d+\b')
META={
 ('termNote','termType'):'type',
 ('termNote','administrativeStatus'):'status',
 ('termNote','partOfSpeech'):'part_of_speech',
 ('descrip','reliabilityCode'):'reliability',
}

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def valid_label(s):
    # Literal single lexical label; reject unusual whitespace/length and contact-like
    # strings, never trim/rewrite stored text. XML's standard entity decoding applies.
    return bool(s and s.strip() and len(s)<=320 and '\n' not in s and '\r' not in s and '\t' not in s and not SENSITIVE.search(s) and not any(ord(c)<32 for c in s))

class Reader:
 def __init__(self,emit):
    self.emit=emit;self.stats=collections.Counter();self.flag_values=collections.defaultdict(collections.Counter)
    self.stack=[];self.entry=None;self.lang=None;self.tig=None;self.capture=None;self.buffer=[];self.count=0;self.ids=set()
    self.saw_doctype=False
 def start(self,name,a):
    self.stack.append(name)
    if len(self.stack)>40:raise ValueError('Unexpected nesting')
    if name=='termEntry':
        if self.entry is not None or not ENTRY.fullmatch(a.get('id','')):raise ValueError('Unexpected termEntry')
        id=a['id']
        if id in self.ids:raise ValueError('Duplicate concept ID')
        self.ids.add(id);self.entry={'id':id,'domains':[],'terms':{'bg':[],'en':[]}};self.stats['all_concepts']+=1
    elif name=='langSet' and self.entry is not None:
        self.lang=a.get('xml:lang','')
        if self.lang in ('bg','en'):self.stats['language_sets_'+self.lang]+=1
    elif name=='tig' and self.lang in ('bg','en'):
        self.tig={}
    elif name=='term' and self.tig is not None:
        self.capture='label';self.buffer=[]
    elif name=='descrip' and self.entry is not None and self.lang is None and a.get('type')=='subjectField':
        self.capture='domain';self.buffer=[]
    elif self.tig is not None and (name,a.get('type')) in META:
        self.capture=META[(name,a['type'])];self.buffer=[]
 def text(self,s):
    if self.capture is not None:
        self.count+=len(s)
        if self.count>8192:raise ValueError('Unexpected oversized selected field')
        self.buffer.append(s)
 def end(self,name):
    if self.capture is not None and name in ('term','termNote','descrip'):
        text=''.join(self.buffer);key=self.capture;self.capture=None;self.buffer=[];self.count=0
        if key=='domain':
            if DOMAIN.fullmatch(text):
                self.entry['domains'].append(text)
            else:self.stats['excluded_domain_metadata']+=1
        elif key=='label':
            if valid_label(text):
                if 'label' in self.tig:raise ValueError('Duplicate literal term within tig')
                self.tig['label']=text
            else:self.stats['excluded_term_labels_'+self.lang]+=1
        else:
            if key=='reliability':
                valid=text in ('1','2','3','4')
            else:valid=bool(FLAG.fullmatch(text))
            if valid:
                self.tig[key]=text;self.flag_values[key][text]+=1
            else:self.stats['excluded_categorical_metadata']+=1
    if name=='tig' and self.lang in ('bg','en'):
        self.stats['all_literal_tigs_'+self.lang]+=1
        if self.tig and 'label' in self.tig:self.entry['terms'][self.lang].append(self.tig)
        self.tig=None
    elif name=='langSet':
        self.lang=None
    elif name=='termEntry':
        bg=self.entry['terms']['bg'];en=self.entry['terms']['en']
        if bg:
            self.stats['included_concepts']+=1
            self.stats['included_bilingual_concepts' if en else 'included_bg_only_concepts']+=1
            self.stats['included_terms_bg']+=len(bg);self.stats['included_terms_en']+=len(en)
            self.stats['included_domains']+=len(self.entry['domains'])
            self.emit(self.entry)
        elif en:self.stats['excluded_en_only_concepts']+=1
        else:self.stats['excluded_no_eligible_bg_en_concepts']+=1
        self.entry=None
    if not self.stack or self.stack[-1]!=name:raise ValueError('Invalid element nesting')
    self.stack.pop()
 def doctype(self,name,sysid,pubid,internal):
    # Known source has a fixed external DTD citation. Keep declaration inert:
    # no external resource fetching, internal subset or custom entity definitions.
    if self.saw_doctype or (name,sysid,pubid,internal)!=('martif','TBXcoreStructV02.dtd',None,0):
        raise ValueError('Unexpected DTD')
    self.saw_doctype=True
 def forbidden(self,*_):raise ValueError('Entity declarations or external entity references forbidden')
 def parse(self,z):
    p=expat.ParserCreate()
    p.buffer_text=True;p.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    p.StartDoctypeDeclHandler=self.doctype;p.EntityDeclHandler=self.forbidden;p.ExternalEntityRefHandler=self.forbidden
    p.StartElementHandler=self.start;p.EndElementHandler=self.end;p.CharacterDataHandler=self.text
    size=0
    with z.open(MEMBER) as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            size+=len(chunk)
            if size>INFLATED_CAP:raise ValueError('Uncompressed cap exceeded')
            p.Parse(chunk,False)
        p.Parse(b'',True)
    if size!=INFLATED or self.entry is not None or self.stack or not self.saw_doctype:raise ValueError('Incomplete or unexpected source document')

def build(source,out):
    if source.stat().st_size>ZIP_CAP or source.stat().st_size!=SIZE or digest(source)!=SHA:raise ValueError('Unreviewed source archive size/SHA-256')
    out.mkdir(parents=True,exist_ok=True)
    file=out/'literal-terms-bg-en.jsonl.gz'
    temp=out/'.literal-terms-bg-en.jsonl.gz.tmp'
    try:
        with zipfile.ZipFile(source) as z:
            infos=z.infolist()
            if len(infos)!=1 or infos[0].filename!=MEMBER or infos[0].file_size!=INFLATED or infos[0].flag_bits&1:raise ValueError('Unreviewed ZIP archive structure')
            with temp.open('wb') as raw:
                with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=9) as gz:
                    with io.TextIOWrapper(gz,encoding='utf-8',newline='\n') as f:
                        def emit(r):
                            f.write(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
                        reader=Reader(emit);reader.parse(z)
        temp.replace(file)
    except BaseException:
        temp.unlink(missing_ok=True);raise
    report={
      'source':'IATE (InterActive Terminology for Europe), historical full TBX export 2019-02-26',
      'publisher':'European Union institutions and bodies; IATE',
      'source_url':SOURCE,'catalog_url':CATALOG,'catalog_distribution_id':DISTRIBUTION,
      'source_license':'European Commission reuse notice (COM_REUSE), Decision 2011/833/EU','license_url':LICENSE,
      'source_size_bytes':SIZE,'source_sha256':SHA,'source_archive_member':MEMBER,'source_member_uncompressed_bytes':INFLATED,
      'source_archive_date':'2019-02-26','source_http_last_modified':'2019-09-30',
      'source_archive_notice':'Single TBX member. No separate license notice. TBX header says downloaded from the IATE website. Catalog explicitly assigns COM_REUSE to the ZIP distribution.',
      'changes':'Historical BG-centred subset: retain only concepts with an eligible Bulgarian literal, original concept identifiers, raw subject field strings and English/Bulgarian terms with safe categorical metadata. Omit all other languages, English-only concepts, definitions, notes, context, references, personal and other metadata. Exclude long, multiline, contact-like and control-character labels; stored eligible labels are unchanged apart from standard XML character decoding.',
      'counts':dict(reader.stats),
      'observed_categorical_metadata_values_bg_en_all_parsed':{k:dict(v) for k,v in reader.flag_values.items()},
      'derived_filename':file.name,'derived_size_bytes':file.stat().st_size,'derived_sha256':digest(file),
      'scope':'Descriptive specialist terminology only; no modern, general-language, normative, legal, synonym, or authoritative translation claim. Different concepts and reliability codes must remain distinct.',
    }
    (out/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('--out',type=Path,default=ROOT/'data/supplements/iate')
    args=p.parse_args();print(json.dumps(build(args.source,args.out),ensure_ascii=False,indent=2))
