/* Dependency-free reverse meaning lookup; data loaded lazily from disk. */
(function(root){
'use strict';
const STOP=new Set('a an the somebody someone something who whom which that to of for in on as by or and at with from is are was were be being been it its they their this these those use used using thing type kind word term name called mean means meaning say translate translation bulgarian english find looking need want what when where how me you i can could would one another people person man woman човек който която което които как какво кое кой дума думата нещо онова този тази тези това означава значение нарича наричат говоря кажа превод български английски и или в на от до с за по при към е са се си да че ли го я ги му ми им във със'.split(' '));
function norm(x){return x.toLowerCase().normalize('NFD').replace(/\u0301/g,'').normalize('NFC')}
function stem(t){if(!/^[a-z]+$/.test(t))return t;for(const [e,r,n] of [['ies','y',5],['ing','',6],['ers','er',6],['ed','',5],['s','',4]])if(t.endsWith(e)&&t.length>=n){t=t.slice(0,-e.length)+r;if(['ing','ed'].includes(e)&&t.length>2&&t.at(-1)===t.at(-2))t=t.slice(0,-1);break}return t}
function tokens(s){return (norm(s).match(/\p{L}+/gu)||[]).filter(t=>t.length>1&&!STOP.has(t)).map(stem)}
function uniq(a){return [...new Set(a)]}
const badTags=new Set(['archaic','obsolete','dated','dialectal','rare','nonstandard','non-standard','historical','vulgar','offensive','misspelling']); let dataset,loading;
root.BGLEXLOAD=x=>{dataset=x};
function rank(I,query,limit=8){
 if(typeof query!=='string'||query.length>500||!Number.isInteger(limit)||limit<1||limit>30)throw Error('Use query text ≤500 characters and limit 1..30');
 const d=I.d,p=I.p,B=I.b,rt=uniq(tokens(query)).slice(0,32),flat=' '+tokens(query).join(' ')+' ',bridges=[],groups=[],aliases=[]; const own=(A,k)=>Object.prototype.hasOwnProperty.call(A,k);
 for(const [key,vals] of Object.entries(I.a)){const ks=tokens(key);if(ks.length&&flat.includes(' '+ks.join(' ')+' '))bridges.push([key,vals])}
 for(const [key,vals] of bridges){const terms=uniq(vals.flatMap(tokens).filter(t=>own(p,t)));if(terms.length){groups.push([terms,3.8]);aliases.push(key)}}
 for(const t of rt){let choices=own(p,t)?[t]:[];if(/[а-яѝ]/u.test(t)){if(own(B,t))choices.push(...B[t]);if(!choices.length&&t.length>=5){for(const [key,vals] of Object.entries(B))if(key.length>=4&&((t.startsWith(key)&&t.length-key.length<=3)||(key.startsWith(t)&&key.length-t.length<=2))){choices.push(...vals.slice(0,3));if(choices.length>=10)break}}}choices=uniq(choices.filter(x=>own(p,x))).slice(0,12);if(choices.length)groups.push([choices,/^[\x00-\x7F]+$/.test(t)?1:.72])}
 const dedup=new Map();for(const [ts,w] of groups){const k=JSON.stringify(ts.slice().sort());dedup.set(k,Math.max(dedup.get(k)||0,w))}const gg=[...dedup].map(([k,w])=>[JSON.parse(k),w]);
 const scores=new Map(),hits=new Map();for(const [terms,w] of gg){const best=new Map();for(const term of terms){const post=p[term],v=(1+Math.log((d.length+1)/(post.length+1)))*w;for(const i of post)if(v>(best.get(i)||0))best.set(i,v)}for(const [i,v] of best){scores.set(i,(scores.get(i)||0)+v);hits.set(i,(hits.get(i)||0)+1)}}
 const bridgePhrases=new Set(bridges.flatMap(z=>z[1]).map(z=>tokens(z).join(' ')).filter(Boolean));const phrase=rt.join(' '),q=norm(query),rs=[];
 for(const [i,v] of scores){let score=v;const [h,pos,gloss,tags,topics,identifier,length]=d[i];if(rt.length>=2&&tokens(gloss.join(' ')).join(' ').includes(phrase))score+=3;const cov=hits.get(i)/Math.max(1,gg.length);score*=(.42+.58*cov)/(1+.012*Math.max(0,length-7));if(tags.some(t=>badTags.has(t)))score*=.58;if(tags.includes('figuratively'))score*=.87;
 if(gloss.flatMap(g=>g.split('(')[0].split(/[,;]/)).some(x=>bridgePhrases.has(tokens(x).join(' '))))score+=30;
 if(bridges.length&&(q.includes('opposite of')||q.includes('противоположно на'))&&pos==='adj')score+=6;
 if((q.includes('feeling of')||q.includes('чувство на'))&&pos==='noun')score+=4;rs.push([score,i,cov]);}
 rs.sort((a,b)=>{if(b[0]!==a[0])return b[0]-a[0];const x=d[a[1]][0],y=d[b[1]][0];return x<y?-1:x>y?1:a[1]-b[1]});const seen=new Set(),results=[];for(const [score,i,cov] of rs){const [h,pos,glosses,tags,topics,sense_id]=d[i],k=h+'\0'+pos;if(seen.has(k))continue;seen.add(k);results.push({rank:results.length+1,headword:h,pos,glosses,tags,topics,sense_id,score:Number(score.toFixed(3)),query_group_coverage:Number(cov.toFixed(3)),provenance:{source:'English Wiktionary contributors via Kaikki/Wiktextract',license:'CC BY-SA 4.0',url:'https://en.wiktionary.org/wiki/'+encodeURIComponent(h.replace(/ /g,'_'))+'#Bulgarian',official_beron:false}});if(results.length>=limit)break}
 return {query,query_groups:gg.map(x=>x[0]),concept_bridges:aliases,status:results.length?'candidate_matches':'no_match',results,caution:'Ranked descriptive senses, not a normative determination or exhaustive semantic model. Query group coverage and scores are lexical heuristics, not probabilities.'};
}
root.BGMeaningRank=rank;
root.BGMeaning=function(query,limit=8){if(dataset)return Promise.resolve(rank(dataset,query,limit));if(!loading)loading=new Promise((res,rej)=>{const a=document.createElement('script');a.src='data/semantic-lex.js';a.onload=()=>dataset?res(dataset):rej(Error('Invalid semantic index'));a.onerror=()=>rej(Error('Missing local semantic-lex.js. Extract the full archive.'));document.head.append(a)});return loading.then(I=>rank(I,query,limit))};
})(typeof globalThis!=='undefined'?globalThis:this);
