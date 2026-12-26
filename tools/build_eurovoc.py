"""Deterministic BG/EN concept-label extraction from the pinned EuroVoc SKOS_CORE ZIP.
No external resource resolution or network; reject changed, oversized or DTD-bearing inputs.
"""
from pathlib import Path
import hashlib, gzip, json, zipfile, re, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
ZIP=ROOT/'source-downloads/eurovoc/eurovoc_in_skos_core_concepts.zip'
CATALOG=ZIP.parent/'catalog.json'
OUT=ROOT/'data/supplements/eurovoc'
ZIP_SHA='91bdb24e833ba431707f3980a19f475434ea8dcddb2b4d5e32e79e9fc1a0ca2f'
SIZE=8567290; RDF_SIZE=60691531
MEMBER='eurovoc_in_skos_core_concepts.rdf'
R='{http://www.w3.org/1999/02/22-rdf-syntax-ns#}'
S='{http://www.w3.org/2004/02/skos/core#}'
X='{http://www.w3.org/XML/1998/namespace}'
DIST='ef668325-8a5d-45a2-9db8-163c3fb32ce1'
LAW='https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng'

def sha(data): return hashlib.sha256(data).hexdigest()
def parse(raw):
    if len(raw)>RDF_SIZE or b'\x00' in raw or re.search(br'<!\s*(DOCTYPE|ENTITY)\b',raw,re.I):
        raise ValueError('Unsafe XML or size limit')
    # The pinned distribution is UTF-8. Reject alternative encodings and entities.
    raw.decode('utf-8',errors='strict')
    root=ET.fromstring(raw)
    if root.tag!=R+'RDF': raise ValueError('Unexpected root')
    results=[]; seen=set(); schemes=0
    for el in root:
        if el.tag!=R+'Description': raise ValueError('Unexpected RDF shape')
        typ=[v.get(R+'resource') for v in el.findall(R+'type')]
        if S[1:-1]+'ConceptScheme' in typ: schemes+=1; continue
        if S[1:-1]+'Concept' not in typ: continue
        uri=el.get(R+'about','')
        if not re.fullmatch(r'http://eurovoc\.europa\.eu/(?:[0-9]+|c_[0-9a-f]{8})',uri) or uri in seen: raise ValueError('Unexpected or duplicate URI')
        seen.add(uri)
        labels={}
        for lang in ('bg','en'):
            labels[lang]={k:sorted({v.text for v in el.findall(S+t) if v.get(X+'lang')==lang and v.text is not None}) for k,t in [('preferred','prefLabel'),('alternative','altLabel')]}
        rel={k:sorted({v.get(R+'resource') for v in el.findall(S+t) if v.get(R+'resource')}) for k,t in [('broader','broader'),('schemes','inScheme')]}
        results.append({'uri':uri,'labels':labels,**rel})
    return sorted(results,key=lambda c:c['uri']),schemes

def main():
    if ZIP.stat().st_size!=SIZE: raise ValueError('ZIP size mismatch')
    blob=ZIP.read_bytes()
    if sha(blob)!=ZIP_SHA: raise ValueError('ZIP SHA-256 mismatch; cannot continue')
    if CATALOG.stat().st_size>1_000_000: raise ValueError('Oversized catalog')
    catalog=json.loads(CATALOG.read_bytes())['result']
    matches=[d for d in catalog['distributions'] if d['id']==DIST]
    if len(matches)!=1 or matches[0]['license']['id']!='COM_REUSE' or catalog['version_info']!='4.24': raise ValueError('Unexpected catalog release or license')
    d=matches[0]; url=d['download_url'][0]
    if not url.startswith('https://op.europa.eu/') or 'fileName=eurovoc_in_skos_core_concepts.zip' not in url: raise ValueError('Unexpected download URL')
    with zipfile.ZipFile(ZIP) as z:
        members=z.infolist()
        if len(members)!=1 or members[0].filename!=MEMBER or members[0].file_size!=RDF_SIZE: raise ValueError('Unexpected ZIP members')
        with z.open(members[0]) as src: raw=src.read(RDF_SIZE+1)
    if len(raw)!=RDF_SIZE: raise ValueError('RDF size mismatch')
    records,schemes=parse(raw)
    plaintext=('\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':'),sort_keys=True) for r in records)+'\n').encode('utf-8')
    OUT.mkdir(parents=True,exist_ok=True)
    dest=OUT/'concepts-bg-en.jsonl.gz'
    with dest.open('wb') as f:
        with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0,compresslevel=9) as gz:gz.write(plaintext)
    report={'source':'Publications Office of the European Union, EuroVoc SKOS_CORE distribution 4.24','catalog_version':'4.24','catalog_distribution_id':DIST,'catalog_distribution_issued':d['issued'],'license_id':'COM_REUSE','license_url':LAW,'download_url':url,'source_zip_sha256':ZIP_SHA,'source_rdf_sha256':sha(raw),'source_zip_bytes':SIZE,'source_rdf_bytes':RDF_SIZE,'records':len(records),'concept_schemes_excluded':schemes,'concepts_with_preferred_bg':sum(bool(c['labels']['bg']['preferred']) for c in records),'concepts_with_preferred_en':sum(bool(c['labels']['en']['preferred']) for c in records),'labels':{lang:{k:sum(len(c['labels'][lang][k]) for c in records) for k in ('preferred','alternative')} for lang in ('bg','en')},'broader_links':sum(len(c['broader']) for c in records),'scheme_links':sum(len(c['schemes']) for c in records),'subset_sha256':sha(dest.read_bytes()),'uncompressed_sha256':sha(plaintext),'scope':'BG and EN raw preferred/alternative labels, original concept URIs, explicit broader and inScheme URI links. Other languages, schemes as records, notes, definitions, other properties, media and translations not included. No modification of label wording; no official spelling or translation judgment.'}
    (OUT/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Independent browser payload for SUPLOAD. JSON string preserves all raw labels.
    wrapper='SUPLOAD("eurovoc",'+json.dumps({dest.name:plaintext.decode('utf-8')},ensure_ascii=False,separators=(',',':'))+');\n'
    (OUT/'browser.js').write_text(wrapper,encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
