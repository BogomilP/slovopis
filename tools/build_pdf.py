from pathlib import Path
import math,json,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A5
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
P=Path(__file__).resolve().parents[1]; VERSION=(P/'VERSION').read_text().strip(); cards=json.loads((P/'references/editorial-cards.json').read_text());topics=json.loads((P/'references/TOPICS.json').read_text());W,H=A5
for name,f in [('Sans','DejaVuSans'),('Bold','DejaVuSans-Bold'),('Serif','DejaVuSerif'),('SerifBold','DejaVuSerif-Bold'),('Mono','DejaVuSansMono')]:
 fm.registerFont(TTFont(name,str(Path(os.environ.get('DEJAVU_DIR','/usr/share/fonts/truetype/dejavu'))/(f+'.ttf'))))
C=Canvas(str(P/'Guide-BG.pdf'),pagesize=A5,pageCompression=True,invariant=1);C.setTitle('Словопис • Офлайн помагало за писмен български');C.setAuthor('Offline writing desk • original working notes')
green='#006653';ink='#183735';muted='#465C5C';paper='#FAF8F1';gold='#AD742E';L=26;R=W-26;K=R-L
def col(h):C.setFillColor(HexColor(h))
def tx(x,y,s,font='Sans',size=9,clr=ink):
 C.setFont(font,size);col(clr);C.drawString(x,y,s)
def wrap(s,width,font,size):
 lines=[]
 for para in str(s).split('\n'):
  line=''
  for word in para.split():
   new=(line+' '+word).strip()
   if fm.stringWidth(new,font,size)>width and line:
    lines.append(line);line=word
   else:line=new
  lines.append(line)
 return lines
def para(y,s,font='Sans',size=9.7,leading=14,x=L,width=K,clr=ink):
 for line in wrap(s,width,font,size):tx(x,y,line,font,size,clr);y-=leading
 return y
def pg(label):
 col(paper);C.rect(0,0,W,H,fill=1,stroke=0);tx(L,H-27,'П И С М Е Н   Б Ъ Л Г А Р С К И', 'Bold',8,green);tx(L,H-43,label,'Sans',8,muted)
 C.setStrokeColor(HexColor('#D6CAB5'));C.line(L,27,R,27);tx(L,14,f'SLOVOPIS     /     v{VERSION}',size=7,clr=muted);C.setFont('Sans',8);C.drawRightString(R,14,str(C.getPageNumber()));return H-70
def link(x,y,label,url):
 tx(x,y,label,'Bold',8,green);C.linkURL(url,(x,y-3,x+fm.stringWidth(label,'Bold',8),y+9),relative=0,thickness=0)
def block(y,title,body):
 y=para(y,title,'Bold',11.4,16,clr=green)-2
 return para(y,body)-13
C.bookmarkPage('guide');C.addOutlineEntry('Ръководство','guide',0,False);y=pg('РЪКОВОДСТВО   /   GUIDE');y=para(y-8,'Словопис.\nПреди да пишеш.','SerifBold',29,35)-9
y=para(y,'Справочник за човек и локален агент','Bold',13,17,clr=green)-12
y=para(y,'Кой е правилният член? Слято ли се пише думата? Къде се поставя запетаята? Как се оформя репликата? Избери подходящата справка: правило, словоформа или официален източник.')-17
y=block(y,'01  /  Чети тук',f'{len(cards)} авторски бележки с примери: правопис, граматика, пунктуация, главни букви, сложни думи, имена, употреба на думи и оформяне на текст. Запазен е отделният обхват от 73 бележки по раздел 3080. Това не е препечатка на БЕРОН.{" Правилата са от v0.20.0." if VERSION=="0.21.0" else " Две поправки." if VERSION=="0.21.1" else " Добавени са 30 авторски бележки." if VERSION=="0.21.2" else " 30 допълнения; една поправка." if VERSION=="0.21.3" else ""}')
y=block(y,'02  /  Търси офлайн','Разархивирай целия ZIP и отвори START.html. Опиши въпроса в „Попитай“. В Lexicon.html потърси значение, синоним, словоформа, пренасяне, честота, засвидетелствано значение, термин или глаголна конструкция. За оформянето потърси 3080 в „Правила“.')
y=block(y,'03  /  За агент',f'Посочи папката и SKILL.md. Интерфейси: {24 if VERSION in ("0.21.0","0.21.1","0.21.2","0.21.3") else 23} стандартни MCP инструмента само за четене през stdio или Python с JSON. Примери за настройка има в configs/. При известна тема избери scope. При труден казус пробвай и ranking=fielded; стандартното търсене се запазва. Провери обхвата чрез fact-coverage и датата на препратките чрез beron-coverage. Локалните справки не изпращат текст към външен модел. Провери смисъла и източника: търсенето не дава автоматична присъда.')
assert y>22,y;C.showPage()
C.bookmarkPage('areas');C.addOutlineEntry('Области на помагалото','areas',0,False);y=pg('КАКВО ДА ТЪРСИШ   /   TOPIC OVERVIEW');y=para(y,'От въпроса към правилото','SerifBold',20,26)-10
for lab,txt,url in [
 ('Правопис и звукове','Гласни и съгласни, променливо я, изпадане и вметване, удвояване, предлози, словоформи, пренасяне на нов ред.','https://beron.mon.bg/rechnik/15'),
 ('Граматика','Членуване, числителни, местоимения, съгласуване, учтивост, звателни и глаголни форми.','https://beron.mon.bg/rechnik/288'),
 ('Основна пунктуация','Запетаи в простото и сложното изречение, вметнати части, двоеточие, тире, кавички, скоби и числови означения.','https://beron.mon.bg/rechnik/1944'),
 ('Главни букви','Собствени названия, учреждения, документи, титли и учтиво обръщение.','https://beron.mon.bg/rechnik/821'),
 ('Сложни думи','Слято, полуслято и разделно писане; частици и съединени означения.','https://beron.mon.bg/rechnik/1213'),
 ('Имена и латиница','Чужди имена, установени изписвания, предаване на гласни, апострофи, превод и българска латиница.','https://beron.mon.bg/rechnik/588'),
 ('Употреба на думи','Често смесвани думи, значения, допустими варианти, регистър, род и форми.','https://ibl.bas.bg/pishi_pravilno/paronimiya-i-tchetene/'),
 ('Оформяне на текст','73 бележки в раздел 3080, от които 9 за диалог; също цитати, рубрики, сценичен текст, бележки и знаци в края на изречението.','https://beron.mon.bg/rechnik/3080')]:
 y=para(y,lab,'Bold',11.0,15,clr=green)-2;y=para(y,txt,'Sans',9.4,12)-2;link(L,y,'Официална справка онлайн ↗',url);y-=16
assert y>28,y;C.showPage()
C.bookmarkPage('sources');C.addOutlineEntry('Видове източници','sources',0,False);y=pg('ИЗБОР НА ИЗТОЧНИК   /   SOURCE CHECK');y=para(y,'Какво всъщност има тук?','SerifBold',19,25)-9
y=block(y,'Официална норма ≠ данни от общността','Бележките обясняват избрани факти с нови примери. Връзките водят към БЕРОН или към справка на ИБЕ. Оригиналният текст, аудиото и официалните парадигми не са локални.')
y=block(y,'Уикиречник чрез Kaikki','56 049 различни заглавни форми; 58 435 записа и 76 441 значения. Тълкуванията са на английски. Има граматични бележки, фонетични транскрипции и подбрани таблици с форми, включително исторически.')
y=block(y,'UniMorph','55 730 анализа за 2468 заглавни форми. Речникът е описателен. Ако дадена дума или форма липсва, това не я прави неправилна.')
y=block(y,'Практичен тест','„Моста освети фенерът.“ Кой осветява? Фенерът, не мостът. Този въпрос е за синтактичната роля; списък с валидни форми сам по себе си няма да избере члена.')
y=block(y,'Отправни точки' ,'Следващите връзки са само за сравнение онлайн:')
for lab,url in [('Старт: beron.mon.bg','https://beron.mon.bg/'),('Предговор: /rechnik/0','https://beron.mon.bg/rechnik/0'),('Пряка реч: /rechnik/3520','https://beron.mon.bg/rechnik/3520'),('Оформяне на текст: /rechnik/3080','https://beron.mon.bg/rechnik/3080')]:link(L,y,lab,url);y-=15
assert y>22,y;C.showPage()
def example_wrap(text,width):
 import re
 result=[]
 for row in text.split('\n'):
  indent=re.match(r'^ *',row).group();line=indent
  for word in row[len(indent):].split(' '):
   nxt=(line+' ' if line.strip() else line)+word
   if fm.stringWidth(nxt,'Mono',8.4)>width and line.strip():result.append(line);line=indent+word
   else:line=nxt
  result.append(line)
 return result

def support_rows(urls):
 rows=[];row=[];x=L
 for i,url in enumerate(urls,1):
  label=f'Доп. източник {i} ↗';width=fm.stringWidth(label,'Bold',8)
  if row and x+width>R:
   rows.append(row);row=[];x=L
  assert x+width<=R,(label,width)
  row.append((x,label,url));x+=width+12
 if row:rows.append(row)
 return rows
def linesh(card):
 return 16+len(wrap(card['title'],K,'SerifBold',14.3))*18+len(wrap(card['body'],K,'Sans',9.4))*13+len(example_wrap(card['example'],K-14))*12+51+15*len(support_rows(card.get('supporting_urls',[])))
def card_at(y,c):
 lab=c['group'].upper()+'   /   '+c['id'];size=7.4
 while fm.stringWidth(lab,'Bold',size)>K and size>5.5:size-=.2
 tx(L,y,lab,'Bold',size,green);y-=19
 y=para(y,c['title'],'SerifBold',14.3,18)-3
 y=para(y,c['body'],'Sans',9.4,13)-5
 lines=example_wrap(c['example'],K-14);height=len(lines)*12+4
 col('#EEE8D9');C.roundRect(L,y-height+10,K,height,3,fill=1,stroke=0)
 for line in lines:tx(L+7,y,line,'Mono',8.4);y-=12
 y-=5
 rule=c['url'].split('rechnik/')[-1].strip('/') if 'rechnik/' in c['url'] else None
 label='БЕРОН онлайн: /rechnik/'+rule if rule else ('БЕРОН — словникова справка ↗' if c['url'].startswith('https://beron.mon.bg/leksema/') else ('Научен/описателен източник ↗' if 'descriptive' in c.get('authority','').lower() or not c['url'].startswith('https://ibl.bas.bg/') else 'Официална езикова справка ↗'))
 if VERSION=='0.21.3' and c['id']=='gram-v050-cardinal-definite':label='ИБЕ: обяснителна статия ↗'
 link(L,y,label,c['url'])
 for row in support_rows(c.get('supporting_urls',[])):
  y-=15
  for x,label,url in row:link(x,y,label,url)
 return y-24
C.bookmarkPage('cards');C.addOutlineEntry('Картотека — всички бележки','cards',0,True);y=pg('КАРТОТЕКА   /   ORIGINAL USAGE NOTES')
for c in cards:
 if y-linesh(c)<38:
  C.showPage();y=pg('КАРТОТЕКА   /   ORIGINAL USAGE NOTES')
 key='card:'+c['id'];C.bookmarkHorizontalAbsolute(key,y+12);C.addOutlineEntry(c['title'],key,1,False)
 y=card_at(y,c);assert y>9,(y,c['id'])
C.showPage()
C.bookmarkPage('coverage');C.addOutlineEntry('Карта на темите','coverage',0,False);y=pg('ОБХВАТ   /   COVERAGE MAP');y=para(y,'Карта на темите','SerifBold',22,28)-8
for t in topics:
 h=36+len(wrap(t['detail'],K,'Sans',9))*12+len(wrap(t['title'],K,'Bold',11))*14
 if y-h<28:C.showPage();y=pg('ОБХВАТ   /   COVERAGE MAP')
 y=para(y,t['title'],'Bold',11,14,clr=green)-3;y=para(y,t['detail'],'Sans',9,12)-2;link(L,y,'Source / '+t['coverage'],t['url']);y-=22
C.showPage()
C.bookmarkPage('beron-audit');C.addOutlineEntry('БЕРОН: проверка на препратките','beron-audit',0,False)
report=json.loads((P/'references/BERON-COVERAGE.json').read_text(encoding='utf-8'));m=report['metrics'];base=report.get('previous_metrics',report['baseline_0_6_0_metrics']);y=pg('ПРОВЕРКА НА ПРЕПРАТКИТЕ  /  CITATION AUDIT')
y=para(y,'БЕРОН: какво е проверено?','SerifBold',20,26)-10
if VERSION=='0.21.0':
 y=para(y,'Непроменен обхват на правилата: v0.20.0.','Bold',9.2,12,clr=green)-5
elif VERSION=='0.21.1':
 y=para(y,'Поправено издание v0.21.1; основа v0.20.0.','Bold',9.2,12,clr=green)-5
elif VERSION=='0.21.2':
 y=para(y,'30 добавени авторски бележки; основа v0.21.1.','Bold',9.2,12,clr=green)-5
elif VERSION=='0.21.3':
 y=para(y,'Една поправена бележка; основа v0.21.2.','Bold',9.2,12,clr=green)-5
y=block(y,'Препратки ≠ извлечени правила',f"Към {report['checked_utc'][:10]} г. има {m['cited_cards_or_topics_ids']} от {m['navigation_nodes']} различни навигационни ID, цитирани в нашите карти и онлайн препратки. В предходното издание са {base['cited_cards_or_topics_ids']}. Това не е процент на извлечени правила, тяхната пълнота или точност.")
if report.get('incremental_delta'):
 delta=report['incremental_delta'];previous=report['previous_edition'];full=report.get('full_navigation_baseline_edition',previous);date=report['source_navigation_snapshot_checked_utc'][:10];promotions=len(delta.get('promoted_pointer_ids',[]));promotion_text='една съществуваща препратка, добавена и към карта' if promotions==1 else f'{promotions} съществуващи препратки, добавени и към карти'
 if delta.get('corrected_corpus_epoch') is True:
  audit_note=f'Пълният навигационен обзор е от v{full} ({date}). Във v{report["edition"]} е проверена една нова некрайна препратка (/840); няма ново пълно преброяване. Две уточнени карти са проследими до непроменения архив от v{previous}.'
 elif delta.get('rule_navigation_append_unchanged') is True:
  audit_note=f'Навигационната основа е от v{full} ({date}), с независима проверка на броя във v0.14.0 и последна проверена препратка във v{delta["previous_source_check_edition"]}. Във v{report["edition"]} има 12 нови авторски бележки, включително отделна словникова справка. Няма нова номерирана препратка, проверка на навигацията или преброяване.'
 elif delta.get('non_beron_append_unchanged') is True:
  audit_note=f'Пълният навигационен обзор е от v{full} ({date}); проверките до архивираното v{previous} са пренесени без промяна. {delta.get("appended_ibl_card_count", len(cards)-delta["previous_card_count"])} нови авторски бележки са от ИБЕ, без нови препратки към БЕРОН или нова проверка на неговата навигация.'
 elif delta.get('in_place_correction_epoch') is True:
  audit_note=f'Навигационната основа от v{full} ({date}), независимото преброяване във v0.14.0 и целевата проверка във v0.17.0 са запазени. Поправени са 2 от 637 бележки по вече цитирани /491 и /540. Няма нова проверка на навигацията или преброяване; 11 бележки по 10 избрани въпроса са от v0.20.0.'
 elif delta.get('ledger_gap_append_unchanged') is True:
  audit_note=f'Навигационната основа от v{full} ({date}), независимото преброяване във v0.14.0 и целевата проверка във v0.17.0 са запазени. Във v{report["edition"]} са добавени 11 бележки по 10 избрани въпроса от ИБЕ. Няма нова проверка на навигацията или преброяване, нови номерирани препратки или прехвърляне на указатели към карти.'
 elif delta.get('technical_review_carry_unchanged') is True:
  audit_note=f'Навигационната основа от v{full} ({date}), независимото преброяване във v0.14.0 и целевата проверка във v0.17.0 са запазени. Във v{report["edition"]} авторските бележки са непроменени; добавен е отделен преглед на избрани правила. Няма нова проверка на навигацията или преброяване.'
 elif delta.get('carry_forward_unchanged') is True:
  audit_note=f'Пълният навигационен обзор е от v{full} ({date}); проверките до архивираното v{previous} са пренесени без промяна във v{report["edition"]}. Няма нова проверка на източници, нови препратки или ново преброяване.'
 elif delta.get('previous_audit_was_carry_forward') is True:
  audit_note=f'Пълният навигационен обзор е от v{full} ({date}); проверките до v{delta["previous_source_check_edition"]} са запазени без промяна във v{previous}. Във v{report["edition"]} са проверени {len(delta["new_reference_ids"])} нови крайни препратки; няма ново пълно преброяване.'
 elif delta.get('reviewed_source_note_append_epoch') is True:
  audit_note=f'Навигационната основа от v{full} ({date}), независимото преброяване във v0.14.0 и целевата проверка във v0.17.0 са запазени. Добавени са 30 авторски бележки. Девет позовавания са към седем вече цитирани номера; една нова бележка има основна номерирана препратка. Няма ново ID, прехвърляне на указател или проверка на навигацията.'
 elif delta.get('reviewed_cardinal_correction_epoch') is True:
  audit_note=f'Навигационната основа от v{full} ({date}), независимото преброяване във v0.14.0 и целевата проверка във v0.17.0 са запазени. Поправена е една бележка за бройните числителни, без нови карти, номерирани ID, прехвърляне на указатели или нова проверка. Точно е възстановена предходната картотека от 667 бележки.'
 elif report.get('separate_source_crosswalk'):
  audit_note=f'Пазим навигационната основа от v{full} ({date}); в v{report["edition"]} три нови препратки са свързани с авторски карти. Отделна проверка само на публичните метаданни потвърди броя, без запазен оригинален списък или текст.'
 else:
  audit_note=f'Пълният навигационен обзор е от v{full} ({date}); натрупващи проверки през архивираното v{previous} и v{report["edition"]}: {len(delta["new_reference_ids"])} нови крайни препратки и {promotion_text}. Не е извършено ново пълно преброяване.'
 y=para(y,audit_note,size=9.0,leading=12)-9
y=block(y,'Наличност на съдържание',f"Цитирани са {m['cited_content_ids']} от {m['content_nodes']} възела със собствено съдържание и {m['cited_leaf_ids']} от {m['leaf_nodes']} крайни навигационни възела. Един възел може да съдържа повече от едно правило или особени случаи.")
y=block(y,'Отделен официален словник','Сайтът посочва около 2 400 000 официални словоформи и 746 формоизменителни типа. Това не е размерът на нашите независимо лицензирани речници. Пълният официален словник, текстове, аудио и бележки за изключения не са включени.')
link(L,y,'Публичен индекс на БЕРОН ↗',report['source']);y-=17
link(L,y,'Описание на официалните ресурси ↗',report['official_publisher_reported_scale']['source']);y-=17
y=block(y,'Локален отчет','BERON-COVERAGE.html и командата beron-coverage показват числата по области. Агентът може да използва bg_beron_coverage. Отчетът е снимка към посочената дата, а не проверка в реално време.')
assert y>28,y;C.showPage()
C.bookmarkPage('fact-review');C.addOutlineEntry('Проверени въпроси и оставащи пропуски','fact-review',0,False);y=pg('ЛОКАЛЕН ПРЕГЛЕД  /  FACT REVIEW');y=para(y,'Какво знаем, какво още проверяваме','SerifBold',20,26)-10
facts=json.loads((P/'references/FACT-COVERAGE.json').read_text(encoding='utf-8'));fc=facts['counts'];st=fc['check_statuses']
if VERSION=='0.21.0':
 y=para(y,'Непроменен обхват на правилата: v0.20.0.','Bold',9.2,12,clr=green)-5
elif VERSION=='0.21.1':
 y=para(y,'Поправено издание v0.21.1; основа v0.20.0.','Bold',9.2,12,clr=green)-5
elif VERSION=='0.21.2':
 y=para(y,'30 добавени авторски бележки; основа v0.21.1.','Bold',9.2,12,clr=green)-5
elif VERSION=='0.21.3':
 y=para(y,'Една поправена бележка; основа v0.21.2.','Bold',9.2,12,clr=green)-5
y=block(y,'Отделен краен списък на проверките',f"{fc['themes']} тематични области и {fc['review_checks']} избрани конкретни въпроса. {st['explicit_selected_fact']} разгледани в локални бележки, {st['source_checked_gap']} проверени пропуска, {st['related_only']} свързани, {st['uncertain']} нуждаещи се от проверка и {st['external_dataset_missing']} липсващи официални ресурса. Това НЕ е общият брой на правилата и изключенията на българския език.")
if VERSION in ('0.20.0','0.21.0','0.21.1'):
 y=block(y,'Резултат от избрания преглед',f"10 предишни пропуска са разгледани в 11 нови бележки от ИБЕ. Остават {fc['review_checks']-st['explicit_selected_fact']} въпроса извън изрично разгледаните факти. Общо {fc['original_notes']} бележки, {fc['scoped_notes']} по области и {fc['descriptive_notes']} описателни; {fc['structured_source_occurrences']} позовавания към {fc['distinct_structured_source_urls']} различни адреса.")
elif VERSION=='0.21.2':
 y=block(y,'Допълнен локален корпус',f"Добавени са 30 авторски бележки; предишните 102 въпроса и 10 приключени проверки са запазени. Няма нови въпроси или приключени проверки. Общо {fc['original_notes']} бележки, {fc['scoped_notes']} по области и {fc['descriptive_notes']} описателни; {fc['structured_source_occurrences']} позовавания към {fc['distinct_structured_source_urls']} различни адреса.")
elif VERSION=='0.21.3':
 y=block(y,'Поправена бележка',f"Една поправка в корпуса от v0.21.2; запазени са 30-те допълнения, предишните 102 въпроса и 10 приключени проверки. Общо {fc['original_notes']} бележки, {fc['scoped_notes']} по области и {fc['descriptive_notes']} описателни; {fc['structured_source_occurrences']} позовавания към {fc['distinct_structured_source_urls']} различни адреса.")
y=block(y,'Официалната навигация е различна','Отделните 20 мостови препратки дават свързани или частични бележки. 52 вътрешни навигационни ID нямат структурирана препратка. Нито една препратка не удостоверява изчерпателна фактическа опора. Не е извършено ново преброяване.')
y=block(y,'За човек и агент','Отвори FACT-COVERAGE.html или използвай fact-coverage gaps. При неясна роля или значение поискай контекст. Не се извежда оценка за правилност или автоматична редакция и не се използва външен модел.')
assert y>28,y;C.showPage()
if VERSION in ('0.21.1','0.21.2','0.21.3'):
 C.bookmarkPage('correction-v211');C.addOutlineEntry('Две поправени бележки — v0.21.1','correction-v211',0,False);y=pg('ПОПРАВКИ  /  SOURCE ERRATUM');y=para(y,'Две уточнения по източници','SerifBold',20,26)-10
 y=block(y,'Официалната норма е водеща','Правилата в БЕРОН на МОН са първостепенни. Справките на ИБЕ и научните публикации поясняват контекста; не отменят официални правила. Две бележки са поправени, без нови карти или нови номерирани препратки.' if VERSION=='0.21.1' else 'Правилата в БЕРОН на МОН са първостепенни. Справките на ИБЕ и научните публикации поясняват контекста; не отменят официални правила. В предходното v0.21.1 са поправени две бележки, без нови карти или номерирани препратки.'.replace('В предходното v0.21.1','Във v0.21.1' if VERSION=='0.21.3' else 'В предходното v0.21.1'))
 y=para(y,'gram-v110-reflexive-short-speaker','Mono',8.4,12,clr=green)-3
 y=para(y,'При собствено притежание на подлога в 1. и 2. лице (ед. и мн. ч.) кратката форма си не е единствен избор. В 3. лице за собственото притежание е необходимо свой или си. Ограничителният съвет от 2017 г. противоречи по този въпрос на обхвата в БЕРОН и на пряката справка на ИБЕ от 2018 г.; не го прилагаме като норма.',size=9.4,leading=13)-9
 link(L,y,'БЕРОН: §21.2, /540 ↗','https://beron.mon.bg/rechnik/540');y-=16
 link(L,y,'ИБЕ: пряка справка /926, 2018 ↗','https://ibl.bas.bg/ezikovispravki/vaprosi/moy-i-svoy-mi-i-si-negov-ili-svoy-mu-ili-si-1/926');y-=16
 link(L,y,'Историческият противоречив съвет, 2017 ↗','https://ibl.bas.bg/pishi_pravilno/toy-se-obadi-na-zhena-mu/');y-=24
 y=para(y,'gram-count-broken','Mono',8.4,12,clr=green)-3
 y=para(y,'Разграничаваме самостоятелна предложна група от разширено съгласувано определение, в което има предлог. Вложеният предлог сам по себе си не прекъсва количествената връзка. Това е контекстуално пояснение на Кунева, а не промяна на официалната норма.',size=9.4,leading=13)-9
 link(L,y,'БЕРОН: §19.2.3.2–3, /491 ↗','https://beron.mon.bg/rechnik/491');y-=16
 link(L,y,'И. Кунева, 2019, с. 170 ↗','https://www.balgarskiezik.eu/4-2019/10-Ez-kultura_BG_str.%20169-171.pdf#page=2');y-=22
 y=para(y,'Поправените примери са в картотеката. CORRECTION-EPOCH-v211.json пази точните предишни и нови бележки, източниците и границите на уточненията.' if VERSION=='0.21.1' else 'Поправените примери са в картотеката. CORRECTION-EPOCH-v211.json пази поправените бележки, хешовете и източниците; предишните записи са в отделния архив HISTORICAL-RESTORE-v211.json.gz и не служат като текуща норма.',size=9,leading=12,clr=muted);assert y>28,y;C.showPage()
if VERSION=='0.21.3':
 C.bookmarkPage('correction-v213');C.addOutlineEntry('Поправка при членуване на бройни числителни','correction-v213',0,False);y=pg('ПОПРАВКА  /  CARDINAL ERRATUM');y=para(y,'Членуване на бройни числителни','SerifBold',20,26)-10
 y=block(y,'Една поправена бележка','Официалната кодифицирана норма е водеща. Обобщението за съставните бройни числителни в старата бележка е било твърде широко; уточнението следва статия на ИБЕ и научна публикация. Няма нова карта или нов проверен номериран навигационен ID.')
 y=para(y,'gram-v050-cardinal-definite','Mono',8.4,12,clr=green)-3
 y=para(y,'При съставно бройно числително със събиране членът по правило е на последната съставка. При крайно един, една или едно се членува предходният клас количество. Съхраняваме разграничението от редните числителни и правилата за множествена или бройна форма.',size=9.4,leading=13)-9
 y=para(y,'Трийсет и шестте пакета са готови. Трийсетте и един пакета са готови.',size=9.4,leading=13)-12
 link(L,y,'Г. Митринов, ИБЕ, 2020 ↗','https://ibl.bas.bg/pishi_pravilno/za-edna-osobenost-v-upotrebata-na-tchislitelnite-imena/');y-=16
 link(L,y,'А. Георгиев, 2024, с. 112 ↗','https://www.balgarskiezik.eu/1-2024/0_10_EZIKOVA%20KULTURA_str._111-113_BG.pdf#page=2');y-=16
 link(L,y,'ИБЕ: конкретна справка /2127 ↗','https://ibl.bas.bg/ezikovispravki/vaprosi/chislitelni-imena-sheyset-i-shestdeset-7-klas-7-i-klas-vii-klas-39-oto-2014-a-5/2127');y-=22
 y=para(y,'CORRECTION-EPOCH-v213.json описва поправката и източниците. HISTORICAL-RESTORE-v213.json.gz пази стария запис само за точно възстановяване на предходната картотека; той не служи като текуща норма.',size=9,leading=12,clr=muted);assert y>28,y;C.showPage()
if VERSION in ('0.20.0','0.21.0','0.21.1','0.21.2','0.21.3'):
 morph=json.loads((P/'references/MORPHOSYNTAX-AUTHORITY-AUDIT.json').read_text(encoding='utf-8'));dom={d['id']:d for d in morph['domains']};official=dom['official-inflection-types'];book=dom['grammatical-dictionary-2025'];study=dom['verb-types-study-2024'];syn=dom['syntax-and-valency']
 C.bookmarkPage('morph-audit');C.addOutlineEntry('Морфология: отделни мерки','morph-audit',0,False);y=pg('МОРФОЛОГИЯ  /  MORPHOSYNTAX AUDIT');y=para(y,'Различни мерки, различни източници','SerifBold',20,26)-10
 y=block(y,'БЕРОН: обявен от издателя мащаб',f"{official['website_reported_type_count']} формоизменителни типа и около {official['website_reported_approximate_word_form_count']:,} словоформи. Това не е независимо преброяване. Пълните официални типове, членство, парадигми и изключения не са включени.");link(L,y,'БЕРОН: описание на ресурсите ↗',official['publisher_source']);y-=19
 y=block(y,'Академичен граматичен речник, 2025',f"Първо издание (ISBN {book['isbn']}), над {book['publisher_reported_lexeme_lower_bound_exclusive']:,} лексеми според издателя. Пълният брой типове в това издание не е проверен. Безплатният достъп не е лиценз за повторно разпространение; книгата не е приложена.");link(L,y,'Академично издателство на БАН ↗',book['publisher_source']);y-=17;link(L,y,'Отчет на ИБЕ за 2025 г. ↗',book['source_evidence'][1]['source_url']);y-=19
 y=block(y,'Исторически брой от изследване, 2024',f"{study['reported_verb_type_count']} типа глаголи, около {study['reported_verb_lemmas_approximate']:,} глаголни леми и {study['reported_verb_singleton_types']} едночленни типа. Броят принадлежи на конкретното изследване, не на изданието от 2025 г. или целия БЕРОН.");link(L,y,'Изследване на Р. Станчева ↗',study['primary_source']);y-=15;assert y>28,y;C.showPage()
 C.bookmarkPage('syntax-audit');C.addOutlineEntry('Синтаксис и локални описателни данни','syntax-audit',0,False);y=pg('СИНТАКСИС  /  MORPHOSYNTAX AUDIT');y=para(y,'Описателни данни и синтаксис','SerifBold',20,26)-10
 y=block(y,'Локални независими морфологии','UniMorph: 55 730 анализа; MULTEXT: 55 199 реда; Apertium: 93 226 реда; Kaikki: 323 848 реда с форми. Различни единици, припокривания и обхват: числата не се събират и не са официални типове.')
 y=block(y,'Синтаксисът е самостоятелна област','Проектът на ИБЕ за нормативна граматика разглежда синтактичните групи и изречението. Отчетът за 2025 г. описва завършен етап на изследване. Не е установен пълен публикуван брой на синтактични правила или изключения.');link(L,y,'Проект на ИБЕ ↗',syn['project_source']);y-=17;link(L,y,'Отчет на ИБЕ за 2025 г. ↗',syn['project_stage_report_source']);y-=19
 y=block(y,'Глаголна съчетаемост',f"Локалният ресурс BVFL има {syn['local_independent_bvfl_frame_description_rows']:,} описателни рамки за {syn['local_independent_bvfl_source_lemma_strings']:,} леми. Това не е брой нормативни правила. Изследването от 2021 г. е ограничено до конкретни синтактични групи.");link(L,y,'Изследване на синтактични групи ↗',syn['example_research_source']);y-=15
 y=para(y,'Нито една от тези мерки не е процент на граматична пълнота. Подробности: MORPHOSYNTAX-AUTHORITY-AUDIT.json.',size=9.0,leading=12,clr=muted);assert y>28,y;C.showPage()
if VERSION in ('0.21.0','0.21.1','0.21.2','0.21.3'):
 verb=json.loads((P/'references/VERB-THEMATIC-CLASSES-2024.json').read_text(encoding='utf-8'));vs=verb['source'];vc=verb['historical_reported_counts']
 C.bookmarkPage('verb-patterns-2024');C.addOutlineEntry('Глаголни модели: исторически източник, 2024','verb-patterns-2024',0,False);y=pg('ГЛАГОЛНИ МОДЕЛИ  /  HISTORICAL VERB PATTERNS');y=para(y,'Глаголна тематична рамка','SerifBold',20,26)-10
 y=block(y,'Изследване от 2024 г.',f"Руска Станчева, Известия на ИБЕ, XXXVII, с. 7–56, DOI {vs['doi']}. Авторската публикация е CC BY 4.0; тук има нормализирана фактологична адаптация, а не препечатан текст или речникови таблици.");link(L,y,'Публикация, таблица 19 ↗',vs['table_locators'][0]);y-=17;link(L,y,'Допълнение към таблицата ↗',vs['table_locators'][1]);y-=17;link(L,y,'Лиценз CC BY 4.0 ↗',vs['license_url']);y-=19
 y=block(y,'10 класа × 4 профила = 40 комбинации',f"Тематичните стойности за сегашно време, аорист и имперфект, видът и преходността образуват концептуална рамка. Това не са проверени членове на всеки клас. {vc['reported_total_verb_types']} е обявеният брой уточнени глаголни типове в изследването; няма пълен списък на тези типове или официално членство на лемите. ")
 y=block(y,'Само справка, не автоматично определяне','VERB-PATTERNS.html, командата verb-pattern и инструментът bg_verb_pattern работят с вече анализирани признаци. Не отгатват тематична гласна от произволна форма, не разрешават вариантни парадигми, не генерират форми и не присъждат норма. Историческата рамка не е пълният речник от 2025 г. или текущите официални типове на БЕРОН.');assert y>28,y;C.showPage()
crosspath=P/'references/BERON-SOURCE-CROSSWALK.json'
if crosspath.is_file():
 cross=json.loads(crosspath.read_text(encoding='utf-8'));rows=cross['rows'];C.bookmarkPage('source-bridge');C.addOutlineEntry('Проверени навигационни мостове','source-bridge',0,False)
 y=pg('ИЗТОЧНИК ↔ БЕЛЕЖКА   /   SOURCE BRIDGE');y=para(y,'Мост към локална справка','SerifBold',20,26)-10
 y=block(y,'23 прегледани крайни препратки','Три са свързани с две авторски бележки от v0.14; 20 са само мостове към съществуващи, извън числата за цитирани ID. В режим „Правила“ или „Обхват“ въведи номера или точния адрес. Агент: bg_section или bg_coverage.')
 y=para(y,'Свързани = релевантна бележка, не еквивалент; частична = ограничена опора; ново = ново авторско уточнение. Нито една връзка не удостоверява пълното официално правило или правилността на конкретно изречение.',size=9.0,leading=12,clr=muted)-12
 names={'related':'Свързани','partial':'Частична','new_note':'Ново уточнение'}
 for row in rows:
  head=f"/{row['source_id']} · {row['topic_bg']}";body=row['scope_note_bg'];h=15*len(wrap(head,K,'Bold',10.4))+12*len(wrap(body,K,'Sans',8.9))+36
  if y-h<30:C.showPage();y=pg('ИЗТОЧНИК ↔ БЕЛЕЖКА   /   SOURCE BRIDGE')
  y=para(y,head,'Bold',10.4,15,clr=green)-2;y=para(y,body,'Sans',8.9,12)-2
  link(L,y,f"{names[row['status']]} · {len(row['card_ids'])} локални бележки · Източник ↗",row['source_url']);y-=21
 assert y>27,y;C.showPage()
C.bookmarkPage('supplements');C.addOutlineEntry('Допълнителни речници','supplements',0,False)
y=pg('РАЗШИРЕН РЕЧНИК   /   LEXICAL EVIDENCE');y=para(y,'Думите отблизо','SerifBold',22,28)-8
y=block(y,'LibreOffice • GPL-2.0-only','78 238 речникови реда, 1626 наставъчни правила, 6622 модела за пренасяне. Синонимен речник: 22 889 заглавни форми и 51 763 групи. Източник за справка, не нормативно правописно решение.')
y=block(y,'BulTreeBank WordNet • CC BY 3.0','4969 български тълкувания и 8936 лемни връзки към 4959 синсета. Търси с позната дума или описание на значението. Примери от оригиналния корпус не са включени.')
y=block(y,'FrequencyWords 2018 • CC BY-SA 3.0','50 000 честотни токена от субтитри. Често срещана дума не е непременно книжовна или подходяща в художествен текст.')
y=block(y,'Как да ги използваш','Отвори Lexicon.html. За агент: synonyms красив, define-bg сграда за книги, spelling книгите, affix-forms книга, hyphenate литература, frequency книга. Всеки отговор отбелязва източника.')
y=block(y,'Съпоставка с официалната норма','При противоречие търси конкретна справка и контекст. Не използвай липсата на дума като доказателство за грешка. Лицензите са разделени в data/supplements/.');assert y>22,y;C.showPage()
C.bookmarkPage('morphology');C.addOutlineEntry('Морфологични справки','morphology',0,False)
y=pg('МОРФОЛОГИЯ   /   MORPHOLOGICAL EVIDENCE');y=para(y,'Една дума, много форми','SerifBold',20,26)-10
y=block(y,'MULTEXT-East • CC BY-SA 4.0','Български речник, версия 4: 55 199 записа, 40 909 различни изписвания и 22 981 лемни низа. Прочети оригиналния MSD код и избраните разчетени граматични признаци. Езиковата спецификация е отделен източник (CC BY-SA 3.0).')
link(L,y,'Издание на CLARIN.SI ↗','https://hdl.handle.net/11356/1041');y-=15
link(L,y,'Българска MSD спецификация ↗','https://nl.ijs.si/ME/Vault/V4/msd/html/msd-bg.html');y-=21
y=block(y,'Apertium Bulgarian • GPLv3','93 226 уникални реда от ограничено разгъване на крайни словоформи: 90 887 и в двете посоки, 1683 само за анализ, 656 само за генериране. Не е пълният езиков трансдюсер. Суровият речник и лицензът са запазени отделно.')
link(L,y,'Речник в точната фиксирана версия ↗','https://github.com/apertium/apertium-bul/tree/eb63c022e6f86134ee9b41ed5e16f49dc954fd65');y-=14
y=para(y,'eb63c022e6f86134ee9b41ed5e16f49dc954fd65','Mono',8.4,12,clr=muted)-8
y=block(y,'Защо източниците се разминават?','Системите имат различни означения на леми (например пиша или пише), различни тагове и непълен обхват. Наличието на форма не доказва книжовна употреба; липсата не доказва грешка. Търси конкретната граматична роля и нормативната справка.')
y=para(y,'Команда за агент: morphology пишем','Bold',10.2,15,clr=green)
assert y>28,y;C.showPage()
C.bookmarkPage('sense-terms');C.addOutlineEntry('Значения и терминология','sense-terms',0,False)
y=pg('ЗНАЧЕНИЯ И ТЕРМИНИ   /   SENSES & TERMS');y=para(y,'Смисълът в две справки','SerifBold',20,26)-10
y=block(y,'BulSemCor • CC BY-SA 4.0','Български семантично анотиран корпус, издание 03.01.2023: 25 540 филтрирани обобщени реда (23 147 единични форми и 2393 многословни единици). Запазени са отчетените стойности и идентификаторите на значенията; няма откъси от документи, изречения или речникови тълкувания.')
link(L,y,'ИБЕ – описание на корпуса ↗','https://dcl.bas.bg/en/resources_list/bulsemcor/');y-=15
link(L,y,'Оригинален архив ↗','https://dcl.bas.bg/resources/BulSemCor-20230103.zip');y-=19
y=block(y,'EuroVoc 4.24 • COM_REUSE','Терминологичен речник на Службата за публикации на ЕС: 7536 понятия, 10 428 български и 17 452 английски означения. Запазени са предпочетените и алтернативните термини и първичните идентификатори. Условията са тези на Решение 2011/833/ЕС, не лиценз Creative Commons.')
link(L,y,'EuroVoc – издание на ЕС ↗','https://data.europa.eu/data/datasets/eurovoc');y-=15
link(L,y,'Условия за повторна употреба ↗','https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng');y-=21
y=block(y,'Употреба и граници','В Lexicon.html или като команда: sense-context, terminology, iate-terms. Честотата на засвидетелстване не е тълкуване; предпочетен термин не е универсален синоним, правно заверен превод или правописна норма. Не допълваме липсващите преводи автоматично.')
assert y>28,y;C.showPage()
C.bookmarkPage('iate-terms');C.addOutlineEntry('Специализирана терминология: IATE','iate-terms',0,False)
y=pg('ТЕРМИНОЛОГИЯ   /   SPECIALIST TERMS');y=para(y,'Историческият IATE','SerifBold',22,28)-10
y=block(y,'IATE • издание 26.02.2019','Терминологична база на институциите и органите на Европейския съюз. Включени са 37 036 понятия с български означения, от които 36 249 имат и английски. Запазени са 45 561 български и 58 271 английски реда с оригинални означения; не са непременно различни думи.')
link(L,y,'Оригинален каталог на набора ↗','https://data.europa.eu/api/hub/search/datasets/iate');y-=15
link(L,y,'Източник на пълния TBX архив ↗','https://iate.europa.eu/em-api/artifacts/full-tbx');y-=20
y=block(y,'COM_REUSE • отделни условия','Към тази архивна дистрибуция каталогът посочва европейските условия за повторна употреба по Решение 2011/833/ЕС. Поднаборът съдържа оригинални идентификатори, предметни области, термини и налични кодове за надеждност, вид или статус. Не са включени определения, бележки, контекст или лични сведения.')
link(L,y,'Условия за повторна употреба ↗','https://eur-lex.europa.eu/eli/dec/2011/833/oj/eng');y-=20
y=block(y,'Не е текущ правен речник','Потърси термин с iate-terms или bg_iate_terms. Сверявай различните понятия и кодове за надеждност. Архивът от 2019 г. не удостоверява днешната терминология или законовата валидност; не е универсален синонимен речник и не заверява преводи.')
assert y>28,y;C.showPage()
C.bookmarkPage('valency');C.addOutlineEntry('Глаголни конструкции: BVFL','valency',0,False)
y=pg('ГЛАГОЛНИ КОНСТРУКЦИИ   /   VALENCY EVIDENCE');y=para(y,'Глаголът в контекст','SerifBold',22,28)-10
y=block(y,'BulTreeBank BVFL • CC BY 3.0','Провереният набор на CLaDA от 2020 г. съдържа 9 574 оригинални записа за рамки, 1 895 различни лемни низа и 3 369 непразни групи лема + тълкуване. Запазени са основните и вложените рамки, 196 различни WordNet ключа и оригиналните означения.')
link(L,y,'CLaDA • речници и лексикални бази ↗','https://clada-bg.eu/dictionaries-and-lexical-bases/');y-=15
link(L,y,'CC BY 3.0 • условия за повторна употреба ↗','https://creativecommons.org/licenses/by/3.0/');y-=15
link(L,y,'Методика на авторите (LREC 2012) ↗','https://aclanthology.org/L12-1421/');y-=20
y=block(y,'Как се търси','В Lexicon.html избери „Глаголни конструкции“. За агент: valency помагам --preposition на или bg_valency с query и preposition. При помагам + на са намерени 24 записа, при завися + от – 10. Чети тълкуването и рамката; няколко рамки могат да принадлежат към едно значение.')
y=block(y,'Свидетелство, не присъда','Това не е БЕРОН, честота на употреба или задължителен списък от допълнения. Някои глаголи липсват. Отсъствие на рамка не означава грешка. Лицензът и точните източникови данни са в data/supplements/bvfl/.')
assert y>28,y;C.showPage()
C.bookmarkPage('benchmark');C.addOutlineEntry('Проверки, оценяване и граници','benchmark',0,False)
y=pg('ПРОВЕРКА   /   INDEPENDENT EVALUATION');y=para(y,'Как измерваме справката','SerifBold',20,26)-10
y=block(y,'Исторически тест v0.5.0: BulMMLU','Използван е обособеният тест за български правопис и граматика: 118 задачи с множествен избор. Съпоставянето с наличните авторски бележки се определя предварително. Търсенето получава оригиналния въпрос и вариантите, но никога ключа с правилния отговор.')
link(L,y,'Източник на набора (CC BY 4.0) ↗','https://github.com/DCL-IBL/BulMMLU-Dataset/tree/6400a54722da54c45c09fafdcf81a5761fdd4e63');y-=21
y=block(y,'Справка ≠ решение на задачата','Измерваме дали подходяща или частично подходяща бележка е сред първите резултати. Това не измерва вярно решени тестови въпроси, цялостна граматична компетентност или автоматична редакция. Липсващите локални теми се отбелязват отделно; тестът не обхваща всяка норма.')
y=block(y,'Защита на теста и обхвата','В публикуваните файлове за тази проверка няма въпроси, варианти или ключове, а само показатели, индекси и методика. Те не участват в търсенето. Командата coverage показва наличните авторски бележки, източниците и явно описаните пропуски.')
y=block(y,'Допълнителен локален режим','Семантичният режим E5 изисква отделен местен пакет; теглата и векторите според версията не са в основното издание. Не е необходим за стандартните 22 MCP инструмента и не е заместител на проверката на източника.')
assert y>28,y;C.showPage()
C.bookmarkPage('translit');C.addOutlineEntry('Транслитерация','translit',0,False)
y=pg('ТРАНСЛИТЕРАЦИЯ   /   LETTER MAPPING');y=para(y,'Кирилица на латиница','SerifBold',23,30)-10
y=block(y,'Самостоятелна офлайн операция','Детерминистично предаване на букви и някои буквосъчетания по Закона за транслитерацията, чл. 4–6 (ДВ, бр. 19 от 2009 г.). Включва особените съчетания, краесловно -ия и установеното изписване на България.')
link(L,y,'Обнародван закон (Държавен вестник) ↗','https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16943');y-=24
y=block(y,'Пример','Щъркел → Shtarkel; София → Sofia; България → Bulgaria. Използвай команда transliterate или bg_transliterate чрез MCP.')
y=block(y,'Какво НЕ прави операцията','Не превежда географски термини, не определя вече установеното изписване в личен документ, не проверява законовото приложение към отделния случай и не гарантира обратимо преобразуване. За юридически цели провери действащите разпоредби и официалните документи.')
y=block(y,'Работа с различни азбуки','Неподдържаните кирилски знаци се отбелязват. Инструментът не е транслитератор за всички славянски езици. Предназначен е за практически справки, без изпращане на текст към външна услуга.')
assert y>28,y;C.showPage()
C.bookmarkPage('source-authority');C.addOutlineEntry('Източници и тяхната роля','source-authority',0,False)
y=pg('ИЗТОЧНИЦИ   /   AUTHORITATIVE EVIDENCE');y=para(y,'Кой източник за какво?','SerifBold',20,27)-10
for lab,txt,url in [
 ('БЕРОН · официален речник','За кодифицираните правила по правопис и пунктуация и конкретните речникови форми. Провери точната справка и контекста.','https://beron.mon.bg/rechnik/0'),
 ('ИБЕ–БАН · Езикови справки','Експертни отговори по конкретни граматични, правописни, лексикални и пунктуационни казуси.','https://ibl.bas.bg/ezikovispravki/'),
 ('ИБЕ–БАН · Пиши правилно!','Разяснява приложението, ограниченията и допустимите варианти; не замества точния кодифициран източник.','https://ibl.bas.bg/pishi_pravilno/'),
 ('ИБЕ–БАН · Речник на българския език','Значения, форми и регистри, включително историческа и диалектна лексика. Засвидетелстваната употреба не винаги е съвременна норма.','https://ibl.bas.bg/rbe/'),
 ('BIPM · Международна система единици (SI)','Техническа опора за записване на величини; не е източник на общата българска правописна норма.','https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf')]:
  y=para(y,lab,'Bold',10.7,14,clr=green)-2;y=para(y,txt,'Sans',9.3,13)-1;link(L,y,'Отвори първоизточника ↗',url);y-=20
y=block(y,'Ако източниците се разминават','Сравни изданието, областта, точните условия и смисъла. Няма автоматична правописна присъда. Модели, корпуси и честоти са описателна помощ.');assert y>23,y;C.showPage()
C.bookmarkPage('provenance');C.addOutlineEntry('Произход и лицензи','provenance',0,False)
y=pg('ПРОИЗХОД И ЛОКАЛНИ ФАЙЛОВЕ   /   PROVENANCE');y=para(y,'Проследима справка','SerifBold',21,27)-11
for lab,txt,url in [
 ('Официалният източник','ИБЕ към БАН и МОН. Платформата посочва свободен онлайн достъп. Не открихме официално отворено издание или лиценз за изтегляне и възпроизвеждане на целия редакционен корпус.','https://beron.mon.bg/beron'),
 ('Проверка за експорт','През 2024 г. МОН описва планиран програмен интерфейс; предходен отговор посочва, че много форми се генерират динамично. Това не удостоверява наличен днес публичен експорт.','https://pitai.government.bg/application/12062/view'),
 ('Wiktionary / Kaikki • CC BY-SA 4.0','Български записи от английското издание на Wiktionary, обработени с Wiktextract. При корекция пази историята на конкретната дума, езиковите означения и източника.','https://kaikki.org/dictionary/Bulgarian/'),
 ('UniMorph • CC BY-SA 3.0','Българският набор съдържа лема, форма и граматични признаци. Пълните лицензи, версията и хешовете са в ZIP.','https://github.com/unimorph/bul')]:
  y=para(y,lab,'Bold',10.7,14,clr=green)-2;y=para(y,txt,'Sans',9.3,13)-1;link(L,y,'Отвори първоизточника ↗',url);y-=22
y=block(y,'Ако получиш официален файл','Внеси само файл, за който имаш необходимите права. Командата import-file пази извлечения текст само локално. За сурови оригинали, медии и сканирани издания виж README.md.');assert y>22,y;C.showPage();C.save()

# Keep the font notice with the PDF even when it is downloaded on its own.
import fitz
font_note=(P/'licenses/DejaVu-notice.txt').read_bytes()
path=P/'Guide-BG.pdf'
with fitz.open(path) as guide:
 guide.embfile_add('DejaVu-notice.txt',font_note,filename='DejaVu-notice.txt',desc='Embedded DejaVu font copyright notice and permission')
 guide.embfile_add('Project-notices.txt',(P/'LICENSE.md').read_bytes(),filename='Project-notices.txt',desc='Project, editorial content and data licenses')
 guide.embfile_add('BVFL-source-notice.md',(P/'data/supplements/bvfl/README.md').read_bytes(),filename='BVFL-source-notice.md',desc='BVFL CLaDA 2020 source attribution, CC BY 3.0 and scope')
 guide.save(str(path.with_suffix('.notices.pdf')),garbage=4,deflate=True,no_new_id=True)
path.with_suffix('.notices.pdf').replace(path)
