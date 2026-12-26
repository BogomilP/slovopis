#!/usr/bin/env python3
"""Build derived meaning index from the already packaged Wiktionary lexical shards (no network)."""
from collections import defaultdict, Counter
from pathlib import Path
import json
import re
from lexmean import tokens, normalize
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'
# Original, deliberately scoped concept bridges; not a licensed dictionary corpus.
ALIASES={
 'repair pipes':['plumber'],'fix pipes':['plumber'],'leaking pipes':['plumber'],'plumbing':['plumber'],'поправя тръби':['plumber'],'ремонт на тръби':['plumber'],'течащи тръби':['plumber'],'водопроводни тръби':['plumber'],
 'makes keys':['keymaker','locksmith'],'repairs locks':['locksmith','keymaker'],'fix locks':['locksmith','keymaker'],'прави ключове':['keymaker','locksmith'],'поправя ключалки':['locksmith','keymaker'],'отключва врата':['locksmith'],
 'protect from rain':['umbrella'],'protection against rain':['umbrella'],'keeps you dry in rain':['umbrella'],'предпазва от дъжд':['umbrella'],'пази от дъжда':['umbrella'],'държи над главата в дъжд':['umbrella'],
 'mark a place in a book':['bookmark'],'save my place in a book':['bookmark'],'marks page in book':['bookmark'],'къде съм стигнал в книгата':['bookmark'],'отбелязва страница':['bookmark'],'за отбелязване на страница':['bookmark'],'между страниците':['bookmark'],
 'strong wind heavy snow':['blizzard'],'heavy snow strong wind':['blizzard'],'snow storm':['blizzard'],'strong снежен вятър':['blizzard'],'сняг силен вятър':['blizzard'],'снежна буря':['blizzard'],'буря със сняг':['blizzard'],
 'small spiny animal':['hedgehog'],'animal with spikes':['hedgehog'],'animal with prickles':['hedgehog'],'животно с бодли':['hedgehog'],'бодливо животно':['hedgehog'],
 'red beetle with black spots':['ladybird','ladybug'],'red insect black spots':['ladybird','ladybug'],'червена буболечка с черни точки':['ladybird','ladybug'],'червено насекомо с черни точки':['ladybird','ladybug'],
 'keeps financial records':['accountant','bookkeeper'],'manages accounts':['accountant','bookkeeper'],'does bookkeeping':['accountant','bookkeeper'],'води счетоводството':['accountant','bookkeeper'],'води счетоводни книги':['accountant','bookkeeper'],'сметки на фирма':['accountant'],
 'works metal with hammer':['blacksmith','smith'],'makes things from iron':['blacksmith','smith'],'обработва желязо':['blacksmith','smith'],'кове метал':['blacksmith','smith'],
 'sun going down':['sunset'],'sun disappears below horizon':['sunset'],'слънцето залязва':['sunset'],'слънцето се скрива зад хоризонта':['sunset'],
 'sun comes up':['sunrise'],'слънцето изгрява':['sunrise'],
 'need to drink':['thirsty','thirst'],'desire to drink':['thirst'],'иска ми се да пия':['thirst'],'нужда да пия':['thirst'],'искам вода за пиене':['thirst'],
 'liquid used to write':['ink'],'liquid for writing':['ink'],'течност за писане':['ink'],'пише с писалка':['ink'],
 'desire for money':['greed'],'always wants more money':['greed','avarice'],'ненаситно желание за пари':['greed','avarice'],'иска още пари':['greed'],
 'helping others without reward':['selfless','altruistic'],'helps others without expecting anything':['selfless','altruistic'],'помага без отплата':['altruistic','selfless'],'помага без изгода':['altruistic','selfless'],
 'want what others have':['envy'],'wants what others have':['envy'],'иска това което друг има':['envy'],
 'sudden flash in storm':['lightning'],'flash in sky':['lightning'],'светкавица при буря':['lightning'],'проблясък в небето':['lightning'],
 'fear of heights':['acrophobia'],'страх от височини':['acrophobia'],'fear of spiders':['arachnophobia'],'страх от паяци':['arachnophobia'],
 'fear of closed spaces':['claustrophobia'],'страх от тесни пространства':['claustrophobia'],
 'measure temperature':['thermometer'],'измерва температура':['thermometer'],'измерване на температурата':['thermometer'],
 'measures air pressure':['barometer'],'измерва атмосферното налягане':['barometer'],
 'turns light into electricity':['photovoltaic','solar cell'],'превръща слънчева светлина в ток':['photovoltaic','solar cell'],
 'animal that eats meat':['carnivore'],'животно което яде месо':['carnivore'],'animal that eats plants':['herbivore'],'животно което яде растения':['herbivore'],
 'person who speaks many languages':['polyglot'],'говори много езици':['polyglot'],'language study':['linguistics'],'изучаване на езиците':['linguistics'],
 'word same meaning':['synonym'],'word opposite meaning':['antonym'],'дума със същото значение':['synonym'],'дума с противоположно значение':['antonym'],
 'word sounds same':['homophone','homonym'],'еднакво звучащи думи':['homophone','homonym'],
 'beautiful handwriting':['calligraphy'],'красив почерк':['calligraphy'],'изкуство на писането':['calligraphy'],
 'not able to read':['illiterate'],'не може да чете':['illiterate'],'loss of memory':['amnesia'],'загуба на памет':['amnesia'],
 'person who writes books':['writer','author'],'пише книги':['writer','author'],'person who draws pictures':['artist','illustrator'],'рисува картини':['artist','illustrator'],
 'protective head covering':['helmet'],'предпазва главата':['helmet'], 'water falling from height':['waterfall'],'вода пада от високо':['waterfall'],
 'land surrounded by water':['island'],'суша заобиколена от вода':['island'],'piece of land sticking into sea':['peninsula'],'суша навлиза в морето':['peninsula'],
 'person from another country':['foreigner'],'човек от друга държава':['foreigner'],
 'farm keeps bees':['beekeeper'],'raises bees':['beekeeper'],'гледа пчели':['beekeeper'],
 'cleans teeth':['toothbrush'],'миене на зъби':['toothbrush'],'clean teeth':['toothbrush'],
 'cloth for drying body':['towel'],'подсушава тялото':['towel'],'dry yourself after shower':['towel'],
 'carries water':['bucket'],'съд за носене на вода':['bucket'],
 'looks like but not real':['imitation','fake'],'прилича на истинско но не е':['imitation','fake'],
 'cannot be seen':['invisible'],'не може да се види':['invisible'],
 'opposite of hot':['cold'],'opposite of cold':['hot'],'opposite of good':['bad'],'opposite of fast':['slow'],'opposite of slow':['fast'],'opposite of dark':['light'],'противоположно на горещ':['cold'],'противоположно на студен':['hot'],
 'does not speak much':['taciturn','quiet','reserved'],'not talkative':['taciturn','quiet','reserved'],'говори малко':['taciturn','quiet'],'feeling of being very sad':['sadness','grief','sorrow'],'чувство на тъга':['sadness','sorrow'],
 'old fashioned words':['archaic','obsolete'],'старинна дума':['archaic','obsolete'],
}

def main():
 docs=[];post=defaultdict(list);b=defaultdict(Counter)
 for p in sorted((DATA/'shards').glob('e*.js')):
  obj=json.loads(p.read_text(encoding='utf-8').strip().split(',',1)[1][:-2])
  for arr in obj.values():
   for e in arr:
    if e.get('source')!='wiktionary':continue
    for s in e.get('senses',[]):
     g=s.get('glosses',[])
     if not g or s.get('form_of') or 'form-of' in s.get('tags',[]):continue
     # No quotations/examples. Retain the already shipped open gloss, tags, topics, source ID.
     ts=tokens(' '.join(g)); idx=len(docs)
     if not ts:continue
     h=e['headword'];tags=s.get('tags',[]);topics=s.get('topics',[]);docs.append([h,e['pos'],g,tags,topics,s.get('id',''),len(ts)])
     for t in sorted(set(ts)):post[t].append(idx)
     if re.fullmatch('[а-яѝ]+',normalize(h)) and len(ts)<=4 and not ('obsolete' in tags or 'archaic' in tags or 'dialectal' in tags):
      for t in ts:
       if re.fullmatch('[a-z]+',t):b[normalize(h)][t]+=1
 bb={k:[t for t,v in sorted(c.items(),key=lambda x:(-x[1],x[0]))[:5]] for k,c in sorted(b.items())}
 data={'schema':1,'d':docs,'p':dict(sorted(post.items())),'b':bb,'a':ALIASES,'scope':{'definition_senses':len(docs),'tokens':len(post),'bg_translation_heads':len(bb),'curated_bridges':len(ALIASES),'source':'Wiktionary via Kaikki/Wiktextract / CC BY-SA 4.0; original curated intent aliases; no examples or quotations'}}
 p=DATA/'semantic-lex.js';p.write_text('BGLEXLOAD('+json.dumps(data,ensure_ascii=False,separators=(',',':'))+');\n',encoding='utf-8');print(json.dumps(data['scope'],ensure_ascii=False));print(p.stat().st_size)
if __name__=='__main__':main()
