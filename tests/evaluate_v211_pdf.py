"""Verify shipped Bulgarian human guide, exact card locators, source links and page bounds."""
from pathlib import Path
import argparse,hashlib,json
import fitz
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--contact',type=Path);a=p.parse_args();f=ROOT/'Guide-BG.pdf';doc=fitz.open(f);cards=json.loads((ROOT/'references/editorial-cards.json').read_bytes());cross=json.loads((ROOT/'references/BERON-SOURCE-CROSSWALK.json').read_bytes());pages=[page.get_text()for page in doc];links=[{l.get('uri')for l in page.get_links() if l.get('uri')}for page in doc];known=set().union(*links);bounds=[];mapping={}
 for c in cards:
  # The printed monospace identifier is an exact full token, not another ID prefix.
  import re
  occurrences=[n for n,txt in enumerate(pages)if 'ORIGINAL USAGE NOTES' in txt and re.search(r'/\s+'+re.escape(c['id'])+r'\s*\n',txt)]
  match=[n for n in occurrences if set([c['url'],*c.get('supporting_urls',[])])<=links[n]]
  assert len(match)==1,(c['id'],occurrences,match);mapping[c['id']]=match[0]+1
 for n,page in enumerate(doc):
  for b in page.get_text('dict')['blocks']:
   for line in b.get('lines',[]):
    for span in line['spans']:
     r=fitz.Rect(span['bbox']);padded=fitz.Rect(-0.2,-0.2,page.rect.x1+.2,page.rect.y1+.2)
     if not padded.contains(r):bounds.append((n+1,'text',str(r),span['text'][:30]))
  for annot in page.get_links():
   if not page.rect.contains(annot['from']):bounds.append((n+1,'url',str(annot['from'])))
 assert not bounds,bounds[:10]
 assert all(x['source_url']in known for x in cross['rows'])
 assert set(doc.embfile_names())=={'DejaVu-notice.txt','Project-notices.txt','BVFL-source-notice.md'}
 authority=[i+1 for i,t in enumerate(pages)if 'AUTHORITATIVE EVIDENCE' in t and 'BIPM' in t];audit=[i+1 for i,t in enumerate(pages)if '267 от 339' in t and '263 от 321' in t and '11 бележки по 10 избрани въпроса' in t and 'Поправено издание v0.21.1; основа v0.20.0.' in t and 'Няма нова проверка на навигацията' in ' '.join(t.split())];assert authority and audit
 assert all('0.21.1' in pages[i] for i in [0,len(doc)-1]);assert len(cards)==637;assert hashlib.sha256((ROOT/'references/editorial-cards.json').read_bytes()).hexdigest()=='21dc0b8e02818ecfbb347f20b6202251c27da64bbbcf8e2de236b24eac5ef7f8'
 assert 'БЕРОН — словникова справка' in pages[mapping['gram-v180-conditional-person-agreement']-1]
 review=[i+1 for i,t in enumerate(pages)if 'FACT REVIEW' in t and all(v in ' '.join(t.split()) for v in ('102 избрани конкретни въпроса','75 разгледани','27 въпроса','634 по области','39 описателни','841 позовавания','585 различни адреса','10 предишни пропуска','Поправено издание v0.21.1; основа v0.20.0.'))];assert review
 morph=[i+1 for i,t in enumerate(pages)if 'MORPHOSYNTAX AUDIT' in t];assert len(morph)==2
 assert all(v in ' '.join(pages[morph[0]-1].split()) for v in ('746 формоизменителни типа','2,400,000 словоформи','90,000 лексеми','282 типа глаголи'))
 assert all(v in ' '.join(pages[morph[1]-1].split()) for v in ('55 730 анализа','55 199 реда','93 226 реда','323 848 реда','9,574 описателни рамки','1,895 леми'))
 sources=json.loads((ROOT/'references/MORPHOSYNTAX-AUTHORITY-AUDIT.json').read_bytes())['domains'];byid={d['id']:d for d in sources};assert {byid['official-inflection-types']['publisher_source'],byid['grammatical-dictionary-2025']['publisher_source'],byid['verb-types-study-2024']['primary_source'],byid['syntax-and-valency']['project_source'],byid['syntax-and-valency']['example_research_source']}<=set.union(*(links[n-1]for n in morph))
 verb=[i+1 for i,t in enumerate(pages)if 'HISTORICAL VERB PATTERNS' in t];assert len(verb)==1
 assert all(v in ' '.join(pages[verb[0]-1].split()) for v in ('10 класа × 4 профила = 40 комбинации','282 е обявеният брой','няма пълен списък','официално членство','CC BY 4.0','bg_verb_pattern'))
 verb_src=json.loads((ROOT/'references/VERB-THEMATIC-CLASSES-2024.json').read_bytes())['source'];assert set([*verb_src['table_locators'],verb_src['license_url']])<=links[verb[0]-1]
 errata=[i+1 for i,t in enumerate(pages)if 'SOURCE ERRATUM' in t];assert len(errata)==1
 e=' '.join(pages[errata[0]-1].split());ledger=json.loads((ROOT/'references/CORRECTION-EPOCH-v211.json').read_bytes());assert all(v in e for v in ('БЕРОН на МОН са първостепенни','не отменят официални правила','2017 г. противоречи','2018 г.','без нови карти или нови номерирани препратки'))
 for row in ledger['replacements']:
  c=row['corrected_record'];assert c['id'] in e;assert ' '.join(c['example'].split()) in ' '.join(pages[mapping[c['id']]-1].split());assert set([c['url'],*c['supporting_urls']])<=links[errata[0]-1]
 assert ledger['replacements'][1]['historical_conflict']['url'] in links[errata[0]-1]
 assert '24 стандартни MCP инструмента само за четене' in ' '.join(pages[0].split())
 sample=sorted({1,len(doc),*authority,*audit,*review,*morph,*verb,*errata,*(mapping[r['id']]for r in ledger['replacements']),mapping['tag'],mapping['gram-v110-article-direct-address'],*(mapping[c['id']]for c in cards[614:])})
 if a.contact:
  from PIL import Image,ImageDraw
  per=4;tile=(280,410);sheet=Image.new('RGB',(per*tile[0],((len(sample)+per-1)//per)*tile[1]),(236,236,237));draw=ImageDraw.Draw(sheet)
  for i,n in enumerate(sample):
   pix=doc[n-1].get_pixmap(matrix=fitz.Matrix(.61,.61),alpha=False);im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);xy=((i%per)*tile[0]+(tile[0]-pix.width)//2,(i//per)*tile[1]+18);sheet.paste(im,xy);draw.text((xy[0],xy[1]-14),str(n),fill='black')
  sheet.save(a.contact)
 result={'pages':len(doc),'link_annotations':sum(len(p.get_links())for p in doc),'distinct_uris':len(known),'all_card_ids_and_same_page_main_and_supporting_urls_verified':len(mapping),'authority_page':authority,'audit_page':audit,'finite_review_page':review,'morphosyntax_audit_pages':morph,'historical_verb_pattern_page':verb,'rule_knowledge_edition':'0.21.1','erratum_page':errata,'corrected_v211_pages':{r['id']:mapping[r['id']]for r in ledger['replacements']},'rule_corpus_sha256':hashlib.sha256((ROOT/'references/editorial-cards.json').read_bytes()).hexdigest(),'v200_new_note_pages':sorted({mapping[c['id']]for c in cards[626:637]}),'v180_retained_note_pages':sorted({mapping[c['id']]for c in cards[614:626]}),'corrected_note_pages':{k:mapping[k]for k in ('tag','gram-v110-article-direct-address')},'source_crosswalk_exact_urls_verified':len(cross['rows']),'out_of_bounds_spans_or_links':len(bounds),'embedded_notices':doc.embfile_names(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'rendered_visual_sample':sample}
 a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result)
if __name__=='__main__':main()
