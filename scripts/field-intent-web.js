/* Frozen field-only lexical candidate, local data; preserves legacy abstention,
   exact reference handling, explicit scope and advisory evidence. */
const iFieldWeights=Object.freeze([['title',2.4],['en',2.1],['cue',1.45],['body',1.0],['example',1.1]]);
const iFieldK=1.2,iFieldB=.60,iFieldQuote=1.35;
function iFieldCodepointCompare(a,b){
 if(a===b)return 0;const aa=Array.from(a),bb=Array.from(b),n=Math.min(aa.length,bb.length);
 for(let j=0;j<n;j++){const x=aa[j].codePointAt(0),y=bb[j].codePointAt(0);if(x!==y)return x-y}return aa.length-bb.length;
}
function iFieldSimilarity(a,b){
 // The old engine uses UTF-16 offsets. For BMP words use its identical
 // similarity function; the field candidate must count Unicode code points.
 const aa=Array.from(a),bb=Array.from(b);
 if(a.length===aa.length&&b.length===bb.length)return iSim(a,b);
 if(a===b)return 1;if(Math.min(aa.length,bb.length)<4||aa[0]!==bb[0]||Math.abs(aa.length-bb.length)>5)return 0;
 function grams(chars){const arr=['$',...chars,'$'],set=new Set();for(let j=0;j<chars.length;j++)set.add(arr.slice(j,j+3).join(''));return set}
 const x=grams(aa),y=grams(bb);let n=0,p=0;for(const t of x)if(y.has(t))n++;while(p<Math.min(aa.length,bb.length)&&aa[p]===bb[p])p++;
 let z=2*n/(x.size+y.size||1);if(p>=4&&p===Math.min(aa.length,bb.length))z=Math.max(z,.77);return z>=.56?z:0;
}
function iFieldRound(score){
 // Python round(x, 2): binary-exact half-cent values use ties-to-even.
 const z=score*100,f=Math.floor(z);if(Number.isInteger(score*8)&&z-f===.5)return (f+(f%2))/100;
 return Number(score.toFixed(2));
}
function iFieldRecord(v){return v!==null&&typeof v==='object'&&!Array.isArray(v)}
function iFieldRegistry(){
 const d=db['field-intent'],legacy=db.intent,hashKeys=['references/editorial-cards.json','references/TOPICS.json','references/intent-aliases.json','data/intent.js'];
 if(!iFieldRecord(d)||d.schema_version!==1||!iFieldRecord(d.input_sha256)||Object.keys(d.input_sha256).length!==hashKeys.length||hashKeys.some(k=>!Object.hasOwn(d.input_sha256,k)||typeof d.input_sha256[k]!=='string'||!/^[0-9a-f]{64}$/.test(d.input_sha256[k]))||!iFieldRecord(d.vocabulary)||!iFieldRecord(d.means)||!Array.isArray(d.documents)||d.documents.length!==legacy.documents.length||!d.documents.length)return null;
 const keys=iFieldWeights.map(([key])=>key),totals=Object.fromEntries(keys.map(k=>[k,0])),terms=new Set(),first=new Map();
 if(Object.keys(d.means).length!==keys.length||keys.some(k=>!Object.hasOwn(d.means,k)||!Number.isFinite(d.means[k])||d.means[k]<=0))return null;
 for(const [t,idf] of Object.entries(d.vocabulary)){if(!t||!Number.isFinite(idf)||idf<=0)return null;const c=Array.from(t)[0];if(!first.has(c))first.set(c,[]);first.get(c).push(t)}
 for(let j=0;j<d.documents.length;j++){
  const row=d.documents[j],old=legacy.documents[j];
  if(!iFieldRecord(row)||row.id!==old.id||row.kind!==old.kind||!iFieldRecord(row.fields)||!iFieldRecord(row.lengths)||Object.keys(row.fields).length!==keys.length||Object.keys(row.lengths).length!==keys.length)return null;
  for(const key of keys){
   if(!Object.hasOwn(row.fields,key)||!Object.hasOwn(row.lengths,key)||!iFieldRecord(row.fields[key])||!Number.isSafeInteger(row.lengths[key])||row.lengths[key]<0)return null;
   let sum=0;for(const [term,n] of Object.entries(row.fields[key])){if(!Object.hasOwn(d.vocabulary,term)||!Number.isSafeInteger(n)||n<=0)return null;sum+=n;terms.add(term)}
   if(!Number.isSafeInteger(sum)||sum!==row.lengths[key])return null;totals[key]+=sum;
  }
 }
 if(terms.size!==Object.keys(d.vocabulary).length||keys.some(k=>(totals[k]/d.documents.length||1)!==d.means[k]))return null;
 return {data:d,first};
}
function iFieldExpansions(term,registry){
 const vocab=registry.data.vocabulary,chars=Array.from(term),out=[];
 if(Object.hasOwn(vocab,term))out.push([term,1]);
 if(chars.length>=4){const rel=[];for(const tok of registry.first.get(chars[0])||[]){if(tok===term)continue;const val=iFieldSimilarity(term,tok);if(val>0)rel.push([tok,val])}rel.sort((a,b)=>b[1]-a[1]||iFieldCodepointCompare(a[0],b[0]));out.push(...rel.slice(0,5))}return out;
}
function iFieldQuoteTerms(q){
 const out=new Set();const re=/„([^“”]{1,160})[“”]|“([^”]{1,160})”|"([^"]{1,160})"|«([^»]{1,160})»|`([^`]{1,160})`/gu;
 for(const m of q.matchAll(re)){const span=m.slice(1).find(x=>x!==undefined);for(const token of iWords(span))out.add(token)}return out;
}
function iRank(q,limit=5,scope=null,ranking='classic'){
 if(ranking!=='classic'&&ranking!=='fielded')throw Error('Unknown local ranking. Choose classic or fielded.');
 if(ranking==='classic')return {rows:iAskLegacy(q,limit,scope),ranking:'classic',status:'classic',effective_ranking:'classic',reason:'explicit_classic'};
 const base=iAskLegacy(q,25,scope),unchanged=(reason,status='not_reranked')=>({rows:base.slice(0,limit),ranking:'fielded',status,effective_ranking:'classic',reason});
 if(Array.from(q).length>512)return unchanged('query_bound');
 if(!base.length)return unchanged('no_legacy_candidates');
 if(iAssess(q,base,scope).selection==='exact_reference')return unchanged('exact_reference');
 const raw=iWords(q).slice(0,120),stop=new Set(db.intent.stop),qs=[...new Set(raw.filter(t=>!stop.has(t)))];if(!qs.length)return unchanged('no_content_terms');
 let registry;try{registry=iFieldRegistry()}catch(_){return unchanged('index_unavailable','fallback')}if(!registry)return unchanged('index_unavailable','fallback');
 const {data}=registry,exp=new Map(qs.map(t=>[t,iFieldExpansions(t,registry)])),quote=iFieldQuoteTerms(q),eligible=iScope(q,scope).ids,targets=new Set(db.intent.target_topics),rows=[];
 for(let j=0;j<data.documents.length;j++){
  const row=data.documents[j];if(eligible&&!eligible.has(row.id))continue;
  let sum=0;const matched=[];
  for(const term of qs){
   let best=0;
   for(const [tok,sim] of exp.get(term)){
    let tf=0;
    for(const [key,weight] of iFieldWeights){const bag=row.fields[key];if(Object.hasOwn(bag,tok)){const norm=(1-iFieldB)+iFieldB*row.lengths[key]/data.means[key];tf+=weight*bag[tok]/norm}}
    if(tf>0){let val=data.vocabulary[tok]*(sim**2)*tf*(iFieldK+1)/(tf+iFieldK);if(quote.has(term))val*=iFieldQuote;if(val>best)best=val}
   }
   if(best>0){sum+=best;matched.push(term)}
  }
  if(!matched.length)continue;
  let score=sum*(.55+.45*matched.length/qs.length);if(row.kind==='topic'&&!targets.has(row.id))score*=.63;
  if(score>0)rows.push({j,id:row.id,score,matched});
 }
 rows.sort((a,b)=>b.score-a.score||iFieldCodepointCompare(a.id,b.id));
 return {rows:rows.slice(0,25).slice(0,limit).map(({j,score,matched})=>{const {weights,vector,...doc}=db.intent.documents[j];return {...doc,score:iFieldRound(score),confidence:'possible match',why:[...matched,'fielded lexical evidence']}}),ranking:'fielded',status:'active',effective_ranking:'fielded',reason:'fielded_lexical'};
}
function iAsk(q,limit=5,scope=null,ranking='classic'){return iRank(q,limit,scope,ranking).rows}
