/* Domain-local bilingual retrieval; data/intent.js, no connections. */
function iNorm(s){return String(s).toLowerCase().trim().replaceAll('’',"'").normalize('NFC')}
function iWords(s){return iNorm(s).match(/[\p{L}\p{N}]+/gu)||[]}
function iGram(t){let x='$'+t+'$',s=new Set();for(let i=0;i<t.length;i++)s.add(x.slice(i,i+3));return s}
function iSim(a,b){if(a===b)return 1;if(Math.min(a.length,b.length)<4||a[0]!==b[0]||Math.abs(a.length-b.length)>5)return 0;let x=iGram(a),y=iGram(b),n=0;for(let t of x)if(y.has(t))n++;let z=2*n/(x.size+y.size||1),p=0;while(p<Math.min(a.length,b.length)&&a[p]===b[p])p++;if(p>=4&&p===Math.min(a.length,b.length))z=Math.max(z,.77);return z>=.56?z:0}
function iAsk(q,limit=5){let d=db.intent,raw=iWords(q),stop=new Set(d.stop),qs=[...new Set(raw.filter(t=>!stop.has(t)))],fe=d.vocab,iq=new Map(),why=new Map();
for(const t of qs){const cand=Object.hasOwn(fe,t)?[[1,t]]:Object.keys(fe).filter(x=>t.length>=4&&x[0]===t[0]).map(x=>[iSim(t,x),x]).sort((a,b)=>b[0]-a[0]||((a[1]<b[1])?-1:1)).slice(0,2);for(let [s,k] of cand)if(s>0){iq.set(k,(iq.get(k)||0)+s*s);why.set(k,t)}}
let qv=Array(d.dimensions).fill(0);for(let [t,w] of iq)for(let j=0;j<qv.length;j++)qv[j]+=d.latent[t][j]*w*fe[t];let m=Math.sqrt(qv.reduce((a,b)=>a+b*b,0))||1;qv=qv.map(x=>x/m);let r=[];
for (let x of d.documents){const refs=[x.url,...(x.supporting_urls||[])],exact=iNorm(q)===x.id||refs.some(u=>iNorm(q).replace(/\/$/,'')===u.replace(/\/$/,'').toLowerCase()||(/^\d+$/.test(q.trim())&&u.replace(/\/$/,'')==='https://beron.mon.bg/rechnik/'+q.trim()));let hits=[...iq.keys()].filter(k=>Object.hasOwn(x.weights,k)), terms=[...new Set(hits.map(t=>why.get(t)))];const routed=(d.routes||[]).filter(rule=>rule.targets.includes(x.id)&&rule.groups.every(group=>group.some(c=>raw.some(t=>c.endsWith('*')?t.startsWith(c.slice(0,-1)):t===c)))).map(rule=>rule.boost);if(!hits.length&&!routed.length&&!exact)continue;
let lex=hits.reduce((s,t)=>s+iq.get(t)*x.weights[t]*fe[t],0),cos=Math.max(0,qv.reduce((s,v,i)=>s+v*x.vector[i],0)/100);let score=lex*(.7+.3*terms.length/(qs.length||1))+3.8*cos+Math.max(0,...routed);
if(exact)score+=200;
if(x.kind==='topic'&&!d.target_topics.includes(x.id))score*=.63;if(score<2.8)continue;
let exactCount=qs.filter(t=>Object.hasOwn(fe,t)&&Object.hasOwn(x.weights,t)).length;
r.push({...x,_exactCount:exactCount,_routed:!!routed.length||exact,why:terms.concat(routed.length?['domain context cues']:[]),score:Math.round(score*100)/100,confidence:exact||(exactCount>=2&&score>=10)||(routed.length&&score>=16)?'strong match':'possible match'})}
r.sort((a,b)=>b.score-a.score||(a.id<b.id?-1:1));const domain=raw.some(t=>(d.domain_anchors||[]).some(c=>c.endsWith('*')?t.startsWith(c.slice(0,-1)):t===c));if(raw.length>=5&&!domain&&r.length&&!r[0]._routed&&r[0]._exactCount<2)return [];return r.slice(0,limit).map(({_exactCount,_routed,...x})=>x)}
