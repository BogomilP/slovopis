"""Rebuild domain-specific offline LSA matrix from original bundled editor notes. Build-only: numpy 2.x."""
from pathlib import Path
import math,json,re,sys
from collections import Counter
import numpy as np
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'scripts'))
from intent import words
def js(name,obj):(P/'data'/(name+'.js')).write_text('BGLOAD("'+name+'",'+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+');\n',encoding='utf8')
stop=set("""a an the to of in on for by is my his her theirs do does it i me am are that which when something someone somebody about would should find get put I where can know like as with and just there them need using use one out be at how has have as want an idea tell right Bulgarian give says want some which needs what will else example need write writing if form version of a it’s it's person с в от на да като как кое коя кой какво със във от към се си ми са по е не е или и а какво е ли мога можеш трябва искам това този тази за заради при че съм когато къде какъв дали един една оно някакъв нещо ще има думата дума текст думите думата ако без ми много защо пък ли имам който бих било ми ми може пише пишем пишат пиша пишеш някой many best better most good gonna very really still дали просто всичко кое повече""".lower().split())
cards=json.loads((P/'references/editorial-cards.json').read_text());topics=json.loads((P/'references/TOPICS.json').read_text());aliases=json.loads((P/'references/intent-aliases.json').read_text());docs=[];counts=[];df=Counter()
for i,c in enumerate(cards+topics):
 iscard=i<len(cards);id=c['id'] if iscard else 'map-'+str(i-len(cards)+1).zfill(2)
 doc={'kind':'card','id':id,'title':c['title'],'body':c['body'],'example':c['example'],'url':c['url'],'group':c['group']} if iscard else {'kind':'topic','id':id,'title':c['title'],'body':c['detail'],'coverage':c['coverage'],'url':c['url']}
 if iscard:
  doc['authority']=c.get('authority','Original source-linked guidance; not the official text.')
  if c.get('supporting_urls'):doc['supporting_urls']=c['supporting_urls']
 counts0=Counter()
 for s,weight in [(c['title'],2.3),(c.get('en',''),2.1),(c.get('tags',''),1.8),(aliases.get(id,''),2.6),(c.get('body',c.get('detail','')),.72),(c.get('example',''),.38),(c['url'].rstrip('/').split('/')[-1] if c['url'].rstrip('/').split('/')[-1].isdigit() else '',3.)]:
  for w,n in Counter(t for t in words(s) if t not in stop).items():counts0[w]=max(counts0[w],weight*(1+.12*min(3,n-1)))
 df.update(counts0.keys());counts.append(counts0);docs.append(doc)
terms=sorted(df);idf={w:round(math.log(1+(len(docs)-df[w]+.5)/(df[w]+.5)),5) for w in terms};M=np.array([[row.get(t,0)*idf[t] for t in terms] for row in counts],dtype=np.float64)
U,S,V=np.linalg.svd(M,full_matrices=False);n=24;U=U[:,:n];S=S[:n];V=V[:n,:]
# Term/document latent vectors. Fix each sign for reproducible coordinates.
for i in range(n):
 j=int(abs(V[i]).argmax())
 if V[i,j]<0:V[i]*=-1;U[:,i]*=-1
docv=U*S;docv/=np.maximum(np.linalg.norm(docv,axis=1)[:,None],1e-12);termv=V.T*np.sqrt(S);termv/=np.maximum(np.linalg.norm(termv,axis=1)[:,None],1e-12);quant=lambda x:np.round(100*x).astype(int).tolist()
for i,x in enumerate(docs):x.update(weights=counts[i],vector=quant(docv[i]))
routes=json.loads((P/'references/formatting-intent-routes.json').read_text(encoding='utf-8'))+json.loads((P/'references/core-intent-routes.json').read_text(encoding='utf-8'))
assert all(t in {d['id'] for d in docs} for r in routes for t in r['targets'])
js('intent',dict(routes=routes,stop=sorted(stop),dimensions=n,documents=docs,vocab=idf,latent={t:quant(termv[i]) for i,t in enumerate(terms)},domain_anchors=['write', 'writ*', 'spell*', 'grammar', 'grammat*', 'language', 'linguistic*', 'vocabulary', 'orthograph*', 'punctuat*', 'typograph*', 'format*', 'word*', 'letter*', 'alphabet*', 'capital*', 'comma*', 'clause*', 'sentence*', 'verb*', 'noun*', 'adjectiv*', 'adverb*', 'pronoun*', 'article*', 'plural*', 'singular*', 'agreement', 'conjugat*', 'inflect*', 'syntax', 'syllab*', 'hyphen*', 'quote*', 'dialogue', 'dialog*', 'speaker*', 'speech', 'speak*', 'author*', 'quotation*', 'question*', 'translat*', 'translit*', 'abbrev*', 'sign*', 'фраз*', 'думи', 'дум*', 'букв*', 'изпис*', 'писан*', 'пиш*', 'текст*', 'грамат*', 'правопис*', 'пунктуац*', 'запета*', 'изреч*', 'глагол*', 'съществ*', 'прилагат*', 'нареч*', 'местоим*', 'членув*', 'член', 'сричк*', 'съюз*', 'тире', 'дефис', 'кавич*', 'реплик*', 'цитат*', 'въпросител*', 'говор*', 'автор*', 'реч', 'превод*', 'транслит*', 'съкращ*', 'спреж*', 'падеж*', 'подлог', 'сказуем*', 'бройн*', 'множ*', 'единствен*', 'главн*', 'малк*', 'обръщ*', 'съгласув*'],target_topics=['map-04','map-09','map-10','map-18','map-19','map-20']))
