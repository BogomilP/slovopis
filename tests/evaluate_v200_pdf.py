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
 authority=[i+1 for i,t in enumerate(pages)if 'AUTHORITATIVE EVIDENCE' in t and 'BIPM' in t];audit=[i+1 for i,t in enumerate(pages)if '267 от 339' in t and '263 от 321' in t and '11 бележки по 10 избрани въпроса' in t and 'Няма нова проверка на навигацията' in ' '.join(t.split())];assert authority and audit
 assert all('0.20.0' in pages[i] for i in [0,len(doc)-1]);assert len(cards)==637
 assert 'БЕРОН — словникова справка' in pages[mapping['gram-v180-conditional-person-agreement']-1]
 review=[i+1 for i,t in enumerate(pages)if 'FACT REVIEW' in t and all(v in ' '.join(t.split()) for v in ('102 избрани конкретни въпроса','75 разгледани','27 въпроса','634 по области','39 описателни','839 позовавания','584 различни адреса'))];assert review
 morph=[i+1 for i,t in enumerate(pages)if 'MORPHOSYNTAX AUDIT' in t];assert len(morph)==2
 assert all(v in ' '.join(pages[morph[0]-1].split()) for v in ('746 формоизменителни типа','2,400,000 словоформи','90,000 лексеми','282 типа глаголи'))
 assert all(v in ' '.join(pages[morph[1]-1].split()) for v in ('55 730 анализа','55 199 реда','93 226 реда','323 848 реда','9,574 описателни рамки','1,895 леми'))
 sources=json.loads((ROOT/'references/MORPHOSYNTAX-AUTHORITY-AUDIT.json').read_bytes())['domains'];byid={d['id']:d for d in sources};assert {byid['official-inflection-types']['publisher_source'],byid['grammatical-dictionary-2025']['publisher_source'],byid['verb-types-study-2024']['primary_source'],byid['syntax-and-valency']['project_source'],byid['syntax-and-valency']['example_research_source']}<=set.union(*(links[n-1]for n in morph))
 sample=sorted({1,len(doc),*authority,*audit,*review,*morph,mapping['tag'],mapping['gram-v110-article-direct-address'],*(mapping[c['id']]for c in cards[614:])})
 if a.contact:
  from PIL import Image,ImageDraw
  per=4;tile=(280,410);sheet=Image.new('RGB',(per*tile[0],((len(sample)+per-1)//per)*tile[1]),(236,236,237));draw=ImageDraw.Draw(sheet)
  for i,n in enumerate(sample):
   pix=doc[n-1].get_pixmap(matrix=fitz.Matrix(.61,.61),alpha=False);im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);xy=((i%per)*tile[0]+(tile[0]-pix.width)//2,(i//per)*tile[1]+18);sheet.paste(im,xy);draw.text((xy[0],xy[1]-14),str(n),fill='black')
  sheet.save(a.contact)
 result={'pages':len(doc),'link_annotations':sum(len(p.get_links())for p in doc),'distinct_uris':len(known),'all_card_ids_and_same_page_main_and_supporting_urls_verified':len(mapping),'authority_page':authority,'audit_page':audit,'finite_review_page':review,'morphosyntax_audit_pages':morph,'v200_new_note_pages':sorted({mapping[c['id']]for c in cards[626:]}),'v180_retained_note_pages':sorted({mapping[c['id']]for c in cards[614:626]}),'corrected_note_pages':{k:mapping[k]for k in ('tag','gram-v110-article-direct-address')},'source_crosswalk_exact_urls_verified':len(cross['rows']),'out_of_bounds_spans_or_links':len(bounds),'embedded_notices':doc.embfile_names(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'rendered_visual_sample':sample}
 a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result)
if __name__=='__main__':main()
