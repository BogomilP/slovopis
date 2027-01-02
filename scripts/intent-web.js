/* Domain-local bilingual retrieval; data/intent.js, no connections. */
function iNorm(s){return String(s).toLowerCase().trim().replaceAll('’',"'").normalize('NFC')}
function iWords(s){return iNorm(s).match(/[\p{L}\p{N}]+/gu)||[]}
function iGram(t){let x='$'+t+'$',s=new Set();for(let i=0;i<t.length;i++)s.add(x.slice(i,i+3));return s}
function iSim(a,b){if(a===b)return 1;if(Math.min(a.length,b.length)<4||a[0]!==b[0]||Math.abs(a.length-b.length)>5)return 0;let x=iGram(a),y=iGram(b),n=0;for(let t of x)if(y.has(t))n++;let z=2*n/(x.size+y.size||1),p=0;while(p<Math.min(a.length,b.length)&&a[p]===b[p])p++;if(p>=4&&p===Math.min(a.length,b.length))z=Math.max(z,.77);return z>=.56?z:0}
/* Scope is an explicit caller choice, never inferred. Uses the same local registry as CLI. */
function iScope(q,scope=null){
 if(scope==null)return {ids:null,meta:null};
 const groups=db['language-scope'].groups;
 if(typeof scope!=='string'||!Object.hasOwn(groups,scope))throw Error('Unknown or invalid local scope');
 const g=groups[scope],ids=new Set(g.card_ids),docs=db.intent.documents,allids=new Set(docs.filter(x=>x.kind==='card').map(x=>x.id));
 if(ids.size!==g.count||!ids.size||[...ids].some(id=>!allids.has(id)))throw Error('Local intent scope registry is invalid or stale.');
 const query=iNorm(q).replace(/\/+$/,'');
 const exact=docs.filter(x=>query===x.id||[x.url||'',...(x.supporting_urls||[])].some(u=>query&&(query===u.replace(/\/+$/,'').toLowerCase()||(/^\d+$/.test(q.trim())&&u.replace(/\/+$/,'')==='https://beron.mon.bg/rechnik/'+q.trim())))).map(x=>x.id);
 const outside=!!exact.length&&!exact.some(id=>ids.has(id));
 return {ids:ids,meta:{group:scope,label:g.label,cards_in_scope:ids.size,explicit_caller_choice:true,online_topic_pointers_excluded:true,exact_reference_outside_scope:outside,note:'Explicit restriction to original cards in the selected local group, not a normative decision or completeness claim. A miss in this scope does not imply absence from other groups or the official source.'}};
}
function iAskLegacy(q,limit=5,scope=null){let sc=iScope(q,scope);if(sc.meta&&sc.meta.exact_reference_outside_scope)return [];let d=db.intent,raw=iWords(q),stop=new Set(d.stop),qs=[...new Set(raw.filter(t=>!stop.has(t)))],fe=d.vocab,iq=new Map(),why=new Map();
for(const t of qs){const cand=Object.hasOwn(fe,t)?[[1,t]]:Object.keys(fe).filter(x=>t.length>=4&&x[0]===t[0]).map(x=>[iSim(t,x),x]).sort((a,b)=>b[0]-a[0]||((a[1]<b[1])?-1:1)).slice(0,2);for(let [s,k] of cand)if(s>0){iq.set(k,(iq.get(k)||0)+s*s);why.set(k,t)}}
let qv=Array(d.dimensions).fill(0);for(let [t,w] of iq)for(let j=0;j<qv.length;j++)qv[j]+=d.latent[t][j]*w*fe[t];let m=Math.sqrt(qv.reduce((a,b)=>a+b*b,0))||1;qv=qv.map(x=>x/m);let r=[];
for (let x of d.documents){if(sc.ids&&!sc.ids.has(x.id))continue;const refs=[x.url,...(x.supporting_urls||[])],exact=iNorm(q)===x.id||refs.some(u=>iNorm(q).replace(/\/$/,'')===u.replace(/\/$/,'').toLowerCase()||(/^\d+$/.test(q.trim())&&u.replace(/\/$/,'')==='https://beron.mon.bg/rechnik/'+q.trim()));let hits=[...iq.keys()].filter(k=>Object.hasOwn(x.weights,k)), terms=[...new Set(hits.map(t=>why.get(t)))];const routed=(d.routes||[]).filter(rule=>rule.targets.includes(x.id)&&rule.groups.every(group=>group.some(c=>raw.some(t=>c.endsWith('*')?t.startsWith(c.slice(0,-1)):t===c)))).map(rule=>rule.boost);if(!hits.length&&!routed.length&&!exact)continue;
let lex=hits.reduce((s,t)=>s+iq.get(t)*x.weights[t]*fe[t],0),cos=Math.max(0,qv.reduce((s,v,i)=>s+v*x.vector[i],0)/100);let score=lex*(.7+.3*terms.length/(qs.length||1))+3.8*cos+Math.max(0,...routed);
if(exact)score+=200;
if(x.kind==='topic'&&!d.target_topics.includes(x.id))score*=.63;if(score<2.8)continue;
let exactCount=qs.filter(t=>Object.hasOwn(fe,t)&&Object.hasOwn(x.weights,t)).length;
r.push({...x,_exactCount:exactCount,_routed:!!routed.length||exact,why:terms.concat(routed.length?['domain context cues']:[]),score:Math.round(score*100)/100,confidence:exact||(exactCount>=2&&score>=10)||(routed.length&&score>=16)?'strong match':'possible match'})}
r.sort((a,b)=>b.score-a.score||(a.id<b.id?-1:1));const domain=raw.some(t=>(d.domain_anchors||[]).some(c=>c.endsWith('*')?t.startsWith(c.slice(0,-1)):t===c));if(raw.length>=5&&!domain&&r.length&&!r[0]._routed&&r[0]._exactCount<2)return [];return r.slice(0,limit).map(({_exactCount,_routed,...x})=>x)}

/* Exact primary URL family; descriptive provenance, not a normative verdict. */
function iSourceFamily(url){
 if(typeof url!=='string'||!url||/[\x00-\x20\x7f\\]/.test(url))return 'unclassified';
 if(url==='https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf')return 'bipm_si_quantity_standard';
 if(url==='https://www.balgarskiezik.eu/4-2019/10-Ez-kultura_BG_str.%20169-171.pdf#page=2')return 'ibe_bulgarian_language_journal_research';
 // Exact independently reviewed metadata locators only; no host-wide classification.
 const reviewedExact=new Map([
  ["https://www.slav.uni-sofia.bg/grammar/morf30.html","su_practical_grammar_descriptive"],
  ["https://commission.europa.eu/document/download/468ff0a1-eb68-4d61-8bc1-c40bdff61ade_bg?filename=Bulgarian+Style+guide_0.pdf#page=31","ec_dgt_bg_translation_style_guide"],
  ["https://www.balgarskiezik.eu/p-2015/BE-PRILOZHENIE-2015.pdf#page=158","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/4-2019/5-KUNEVA_PASKALEV_BG_str.%20104-112.pdf#page=3","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/4-2019/5-KUNEVA_PASKALEV_BG_str.%20104-112.pdf#page=5","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/4-2019/5-KUNEVA_PASKALEV_BG_str.%20104-112.pdf#page=7","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/4-2019/6-MILEN%20TOMOV_BG_str.%20113-123.pdf#page=4","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/4-2019/6-MILEN%20TOMOV_BG_str.%20113-123.pdf#page=7","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/4-2019/3-CHARALOZOVA_BG_str.%2063-79.pdf#page=3","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/4-2019/4-TANYA_BG_str.%2080-103.pdf#page=11","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/4-2019/4-TANYA_BG_str.%2080-103.pdf#page=13","ibe_bulgarian_language_journal_research"],
  ["https://slav.uni-sofia.bg/grammar/morf32.html","su_practical_grammar_descriptive"],
  ["https://slav.uni-sofia.bg/grammar/morf30.html","su_practical_grammar_descriptive"],
  ["https://bgrech.eu/archiv-bg/godina-2019-xxv/broy-2-3-2019/osobenosti-na-slovoreda-pri-glagolnite-klitiki-v-mezdinnia-bulgarski-ezik","bulgarian_rech_journal_research"],
  ["https://www.slav.uni-sofia.bg/grammar/morf16.html","su_practical_grammar_descriptive"],
  ["https://www.balgarskiezik.eu/p-2026/0_0_4_ILIYANA%20KRAPOVA_69-91_BG.pdf#page=8","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/p-2025/0_0_19_TATYANA%20ALEXANDROVA_283-297_BG.pdf#page=8","ibe_bulgarian_language_journal_research"],
  ["https://slav.uni-sofia.bg/grammar/morf22.html","su_practical_grammar_descriptive"],
  ["https://www.balgarskiezik.eu/p-2025/0_0_19_TATYANA%20ALEXANDROVA_283-297_BG.pdf#page=9","ibe_bulgarian_language_journal_research"],
  ["https://www.balgarskiezik.eu/p-2025/0_0_19_TATYANA%20ALEXANDROVA_283-297_BG.pdf#page=10","ibe_bulgarian_language_journal_research"],
  ["https://slav.uni-sofia.bg/grammar/morf31.html","su_practical_grammar_descriptive"],
  ["https://slav.uni-sofia.bg/grammar/morf26.html","su_practical_grammar_descriptive"],
  ["https://slav.uni-sofia.bg/grammar/synt4.html","su_practical_grammar_descriptive"],
  ["https://azbuki.bg/wp-content/uploads/2025/10/gramar_bg_italy_web.pdf#page=71","azbuki_bulgarian_grammar_teaching"],
  ["https://slav.uni-sofia.bg/grammar/synt16.html","su_practical_grammar_descriptive"],
  ["https://slav.uni-sofia.bg/wp-content/uploads/2024/06/Stilian_Stoychev_Za_Sinkretizma.pdf#page=13","su_contrastive_linguistics_research"],
  ["https://slav.uni-sofia.bg/grammar/synt13.html","su_practical_grammar_descriptive"],
  ["https://www.balgarskiezik.eu/1-2024/0_10_EZIKOVA%20KULTURA_str._111-113_BG.pdf#page=2","ibe_bulgarian_language_journal_research"],
 ]);
 if(reviewedExact.has(url))return reviewedExact.get(url);
 const m=/^https:\/\/(beron\.mon\.bg|ibl\.bas\.bg|dv\.parliament\.bg)(\/[^?#]*)?(?:\?[^#]*)?(?:#[^\n]*)?$/.exec(url);
 if(!m)return 'unclassified';
 const host=m[1],path=m[2]||'/';
 if(/\/(?:\.|\.\.)(?:\/|$)|%(?:2e|2f|5c|25)|%(?![0-9a-f]{2})/i.test(path))return 'unclassified';
 if(host==='dv.parliament.bg')return url==='https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16943'?'state_transliteration_act':'unclassified';
 if(host==='beron.mon.bg'){
  const section=/^\/rechnik\/([0-9]+)\/?$/.exec(path);
  if(section)return section[1]==='0'?'beron_preface':'beron_codified_reference';
  if(path.startsWith('/leksema/'))return 'beron_lexical_reference';
  return 'beron_project_reference';
 }
 if(path.startsWith('/ezikovispravki/'))return 'ibe_consultation';
 if(path.startsWith('/pishi_pravilno/'))return 'ibe_explainer';
 if(path.startsWith('/rbe/'))return 'ibe_lexical_reference';
 return 'ibe_research_or_other';
}
/* Advisory evidence metadata mirrors Python assess_query. No ranking changes. */
function iAssess(q,results,scope=null){
 const strip=s=>String(s).replace(/\/+$/,'');const query=strip(iNorm(q));let exact=false;
 const evidence=results.slice(0,3).map(x=>{
  const refs=[x.url||'',...(x.supporting_urls||[])];let basis='lexical_cues';
  if(query===x.id){basis='exact_card_id';exact=true}
  else if(refs.some(u=>query&&(query===strip(u).toLowerCase()||(/^\d+$/.test(q.trim())&&strip(u)==='https://beron.mon.bg/rechnik/'+q.trim())))){basis='exact_section_or_url';exact=true}
  else if(Object.hasOwn(x,'lexical_rank'))basis=x.lexical_rank==null?'semantic_only':'lexical_and_model';
  const url=x.url||'';
  const source=url.startsWith('https://beron.mon.bg/')?'official_beron_pointer':url.startsWith('https://ibl.bas.bg/pishi_pravilno/')||url.startsWith('https://ibl.bas.bg/ezikovispravki/')?'ibe_language_pointer':'other_source_pointer';
  return {id:x.id,match_basis:basis,source_kind:source,source_family:iSourceFamily(url),source_url:url,independent_note:x.kind==='card',online_pointer_only:x.kind==='topic',official_text_bundled:false,descriptive_scope:(x.authority||'').toLowerCase().includes('descriptive')}
 });
 let selection,action;
 if(!results.length){selection='no_candidates';action='abstain_request_context'}
 else if(exact){selection='exact_reference';action='inspect_exact_reference'}
 else{selection='inferred_candidates';let weak=!['strong match','strong lexical match'].includes(results[0].confidence)||evidence[0].match_basis==='semantic_only'||evidence[0].online_pointer_only;action=weak?'clarify_or_verify':'inspect_candidates_confirm_context'}
 const ret={schema_version:1,selection:selection,recommended_action:action,requires_context_verification:true,normative_correctness_assessed:false,automatic_edit_authorized:false,evidence:evidence,note:'A reference match cannot determine which rule applies to your sentence. Confirm intended meaning, grammatical function, register and source scope; if those are unclear, request a concrete example. Scores are not probabilities.'};
 if(scope!=null){const meta=iScope(q,scope).meta;Object.assign(ret,{scope_restricted:true,scope_group:meta.group,scope_note:'Scope was explicitly selected by the caller. If no relevant evidence appears, remove the restriction or inspect an exact source outside this group; do not infer a spelling error or missing official rule.'})}
 return ret;
}
