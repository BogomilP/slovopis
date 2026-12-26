from pathlib import Path
import math,json,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A5
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
P=Path(__file__).resolve().parents[1]; cards=json.loads((P/'references/editorial-cards.json').read_text());topics=json.loads((P/'references/TOPICS.json').read_text());W,H=A5
for name,f in [('Sans','DejaVuSans'),('Bold','DejaVuSans-Bold'),('Serif','DejaVuSerif'),('SerifBold','DejaVuSerif-Bold'),('Mono','DejaVuSansMono')]:
 fm.registerFont(TTFont(name,str(Path(os.environ.get('DEJAVU_DIR','/usr/share/fonts/truetype/dejavu'))/(f+'.ttf'))))
C=Canvas(str(P/'Guide-BG.pdf'),pagesize=A5,pageCompression=True,invariant=1);C.setTitle('Писмен български • Офлайн помагало и картотека');C.setAuthor('Offline writing desk • original working notes')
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
 C.setStrokeColor(HexColor('#D6CAB5'));C.line(L,27,R,27);tx(L,14,'OFFLINE WRITING DESK     /     2026.12',size=7,clr=muted);C.setFont('Sans',8);C.drawRightString(R,14,str(C.getPageNumber()));return H-70
def link(x,y,label,url):
 tx(x,y,label,'Bold',8,green);C.linkURL(url,(x,y-3,x+fm.stringWidth(label,'Bold',8),y+9),relative=0,thickness=0)
def block(y,title,body):
 y=para(y,title,'Bold',11.4,16,clr=green)-2
 return para(y,body)-13
y=pg('РЪКОВОДСТВО   /   GUIDE');y=para(y-8,'Преди да сложиш\nзапетаята.','SerifBold',29,35)-9
y=para(y,'Справочник за човек и локален агент','Bold',13,17,clr=green)-12
y=para(y,'Как се отбелязва недоверие в реплика? Къде е точката при „каза тя“? Какво показва формата книгите? Избери правилното чекмедже: правило, речникова форма или официален източник.')-17
y=block(y,'01  /  Чети тук','44 авторски бележки с примери, включително четири за пряката реч (т. 131). След тях има карта на покритието и източници. Това не е препечатка на БЕРОН.')
y=block(y,'02  /  Търси офлайн','Разархивирай целия ZIP и отвори START.html. Опиши въпроса в „Попитай“ или потърси дума по описание. За точна справка: 3520 в „Правила“, книгите в „Думи“.')
y=block(y,'03  /  За агент','Посочи папката и SKILL.md. Интерфейси: MCP през stdio или Python с JSON. Примери за настройка има в configs/. Не се изпраща текст за обработка към външен модел.')
assert y>22,y;C.showPage()
y=pg('ИЗБОР НА ИЗТОЧНИК   /   SOURCE CHECK');y=para(y,'Какво всъщност има тук?','SerifBold',19,25)-9
y=block(y,'Официална норма ≠ данни от общността','Бележките обясняват избрани факти с нови примери. Връзките водят към БЕРОН или към справка на ИБЕ. Оригиналният текст, аудиото и официалните парадигми не са локални.')
y=block(y,'Уикиречник чрез Kaikki','56 049 различни заглавни форми; 58 435 записа и 76 441 значения. Тълкуванията са на английски. Има граматични бележки, фонетични транскрипции и подбрани таблици с форми, включително исторически.')
y=block(y,'UniMorph','55 730 анализа за 2468 заглавни форми. Речникът е описателен. Ако дадена дума или форма липсва, това не я прави неправилна.')
y=block(y,'Практичен тест','„Моста освети фенерът.“ Кой осветява? Фенерът, не мостът. Този въпрос е за синтактичната роля; списък с валидни форми сам по себе си няма да избере члена.')
y=block(y,'Трите първоизточника','Следващите връзки са само за сравнение онлайн:')
for lab,url in [('Старт: beron.mon.bg','https://beron.mon.bg/'),('Предговор: /rechnik/0','https://beron.mon.bg/rechnik/0'),('Пряка реч: /rechnik/3520','https://beron.mon.bg/rechnik/3520')]:link(L,y,lab,url);y-=15
assert y>22,y;C.showPage()
def linesh(card):
 return 16+len(wrap(card['title'],K,'SerifBold',14.3))*18+len(wrap(card['body'],K,'Sans',9.4))*13+len(wrap(card['example'],K-12,'Sans',9.4))*13+51
def card_at(y,c):
 tx(L,y,c['group'].upper()+'   /   '+c['id'],'Bold',7.4,green);y-=19
 y=para(y,c['title'],'SerifBold',14.3,18)-3
 y=para(y,c['body'],'Sans',9.4,13)-5
 lines=wrap(c['example'],K-14,'Sans',9.4);height=len(lines)*13+4
 col('#EEE8D9');C.roundRect(L,y-height+10,K,height,3,fill=1,stroke=0);y=para(y,c['example'],'Sans',9.4,13,x=L+7,width=K-14)-5
 rule=c['url'].split('rechnik/')[-1].strip('/') if 'rechnik/' in c['url'] else None
 label='БЕРОН онлайн: /rechnik/'+rule if rule else 'Официална връзка онлайн'
 link(L,y,label,c['url']);return y-24
y=pg('КАРТОТЕКА   /   ORIGINAL USAGE NOTES')
for c in cards:
 if y-linesh(c)<38:
  C.showPage();y=pg('КАРТОТЕКА   /   ORIGINAL USAGE NOTES')
 y=card_at(y,c);assert y>9,(y,c['id'])
C.showPage()
y=pg('ОБХВАТ   /   COVERAGE MAP');y=para(y,'Карта на темите','SerifBold',22,28)-8
for t in topics:
 h=36+len(wrap(t['detail'],K,'Sans',9))*12+len(wrap(t['title'],K,'Bold',11))*14
 if y-h<28:C.showPage();y=pg('ОБХВАТ   /   COVERAGE MAP')
 y=para(y,t['title'],'Bold',11,14,clr=green)-3;y=para(y,t['detail'],'Sans',9,12)-2;link(L,y,'Source / '+t['coverage'],t['url']);y-=22
C.showPage()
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
 guide.embfile_add('Project-notices.txt',(P/'LICENSE.md').read_bytes(),filename='Project-notices.txt',desc='Project and original editorial content licenses')
 guide.save(str(path.with_suffix('.notices.pdf')),garbage=4,deflate=True,no_new_id=True)
path.with_suffix('.notices.pdf').replace(path)
