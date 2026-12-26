/* BVFL offline UI, matching source strings only. Source data CC BY 3.0. */
'use strict';
const BVFL_WEB=(()=>{
 const PAGE_SIZE=12;
 const NOTICE='Описателни лексикални данни, не БЕРОН и не нормативна присъда. / Descriptive lexical evidence, not a normative verdict. Рамките не са изречения, честоти или доказателство за задължителност. Липса на рамка не означава грешка. / Frames are not sentence attestations or frequency counts; no proof of obligatoriness. Missing is not wrong. Предложният филтър гледа само главната рамка и вложените в нея подрамки, не тази в дефиницията.';
 const SOURCE='https://clada-bg.eu/dictionaries-and-lexical-bases/';
 const LICENSE='https://creativecommons.org/licenses/by/3.0/';
 const ARCHIVE='https://clada.iict.bas.bg/LanguageResourcesBG/BVFL/ValencyLexicon-BG-ver1.0.zip';
 // Source normalization: whitespace collapse, NFC, casefold-like comparison.
 // Bulgarian Cyrillic and all ASCII letters have the same fold as lowercasing;
 // the two common additional Unicode case folds are handled explicitly.
 const key=s=>String(s??'').normalize('NFC').trim().replace(/\s+/gu,' ').toLowerCase().replace(/ß/g,'ss').replace(/ς/g,'σ');
 const checked=(s,name,optional=false)=>{
  if(optional&&!s.trim())return null;
  if(!s.trim()||[...s].length>256||/[\p{Cc}\p{Cf}\p{Cs}\p{Zl}\p{Zp}]/u.test(s))throw Error(name+' / nonempty, single-line, max 256 characters');
  return s.trim();
 };
 let cachedRaw=null,cachedIndex=null;
 function index(raw){
  if(cachedRaw===raw&&cachedIndex)return cachedIndex;
  if(!Array.isArray(raw?.rows))throw Error('Invalid local BVFL data');
  const exact=new Map(),alias=new Map(),wn=new Map();
  const append=(m,k,r)=>{if(!m.has(k))m.set(k,[]);m.get(k).push(r)};
  for(const row of raw.rows){
   append(exact,key(row.lemma),row);
   const v=/^(.+) \((се|си)\)$/u.exec(row.lemma);
   if(v)for(const a of [v[1],v[1]+' '+v[2]])append(alias,key(a),row);
   for(const k of row.wordnet_sense_keys||[])append(wn,k,row);
  }
  cachedRaw=raw;cachedIndex={exact,alias,wn};return cachedIndex;
 }
 function lookup(raw,input,preposition='',gloss=''){
  const ix=index(raw),q=checked(input,'Лема или WordNet ключ'),p=checked(preposition,'Предлог',true),g=checked(gloss,'Текст в дефиницията',true);
  const isKey=ix.wn.has(q)||/^[^%\s]+%[1-5]:[0-9]{2}:[0-9]{2}:[^:\s]*:[^:\s]*$/u.test(q),exact=isKey?ix.wn.get(q)||[]:ix.exact.get(key(q))||[],alias=isKey?[]:ix.alias.get(key(q))||[];
  const seen=new Set(),candidates=[];
  for(const row of [...exact,...alias]){
   if(seen.has(row.row_id))continue;seen.add(row.row_id);
   candidates.push({row,match:isKey?'exact_source_wordnet_key':exact.includes(row)?'exact_source_lemma':'explicit_optional_reflexive_alias'});
  }
  const prepKey=p===null?null:key(p),glossKey=g===null?null:key(g);
  const chosen=candidates.filter(({row:r})=>(prepKey===null||(r.explicit_preposition_labels||[]).some(a=>key(a)===prepKey||(a.includes('/')&&a.split('/').filter(b=>b.trim()).some(b=>key(b)===prepKey))))&&(glossKey===null||key(r.definition).includes(glossKey)));
  return {query:q,mode:isKey?'wordnet_key':'lemma',candidateRows:candidates.length,rows:chosen,source:raw.source,status:chosen.length?'found':candidates.length?'no_matching_frames':'not_found'};
 }
 const make=(parent,tag,text='')=>{const el=document.createElement(tag);el.textContent=text;parent.append(el);return el};
 function safeLink(parent,url,label){const a=make(parent,'a',label);a.href=url;return a}
 function sourceInfo(parent,source){
  const c=make(parent,'small',(source?.name||'Bulgarian Valency Frame Lexicon (BVFL)')+' · '+(source?.credit||'© 2020 BulTreeBank Group, IICT–BAS')+' · CC BY 3.0');
  const links=make(parent,'p');safeLink(links,SOURCE,'Първоизточник / Resource catalogue');links.append(' · ');safeLink(links,LICENSE,'CC BY 3.0');links.append(' · ');safeLink(links,ARCHIVE,'Оригинален архив / Source archive');
  return c;
 }
 const list=(a,title,values)=>make(a,'p',title+': '+((values||[]).length?values.join(' · '):'—'));
 function rawTree(a,label,value){
  const d=make(a,'details');make(d,'summary',label);const pre=make(d,'pre',JSON.stringify(value,null,2));pre.tabIndex=0;pre.className='bvfl-raw';pre.setAttribute('aria-label',label);
 }
 function renderRow(parent,item,source){
  const r=item.row,a=make(parent,'article');a.dataset.rowId=r.row_id;a.dataset.match=item.match;
  make(a,'small','Bulgarian Valency Frame Lexicon (BVFL) · CC BY 3.0');
  make(a,'h2',r.lemma);make(a,'small',r.row_id+' · '+r.row_position);
  make(a,'p',item.match==='explicit_optional_reflexive_alias'?'Съвпадение чрез изрично обозначена алтернативна форма (се/си) / Explicit parenthetical reflexive alias':item.match==='exact_source_wordnet_key'?'Точен изходен WordNet ключ / Exact source WordNet key':'Точна изходна лема / Exact source lemma');
  make(a,'h3','Дефиниция / Source gloss');
  if(typeof r.definition==='string'&&r.definition.trim())make(a,'p',r.definition);
  else make(a,'p','Няма текстова дефиниция в записа / No source gloss (not a verdict).');
  if(r.definition_layout==='mixed_embedded_frame')make(a,'p','Смесена дефиниция с вложена рамка / Mixed gloss and embedded frame. Виж пълното дърво по-долу.');
  list(a,'WordNet sense keys',r.wordnet_sense_keys);
  list(a,'Явни предложни етикети (главна рамка) / Explicit labels in main frame',r.explicit_preposition_labels);
  if((r.embedded_definition_frame_preposition_labels||[]).length)list(a,'Етикети във вложената дефиниция (извън филтъра) / Definition-embedded labels (not filtered)',r.embedded_definition_frame_preposition_labels);
  rawTree(a,'Пълно дърво на главната рамка / Raw main-frame tree',r.frame_tree);
  if(r.definition_tree!==null&&r.definition_tree!==undefined)rawTree(a,'Пълно смесено дърво на дефиницията / Raw mixed definition tree',r.definition_tree);
  if(Object.keys(r.definition_attributes||{}).length)rawTree(a,'Атрибути на дефиницията / Definition attributes',r.definition_attributes);
  const links=make(a,'p');safeLink(links,SOURCE,'Източник / Source');
 }
 function renderPage(parent,pageEl,resultEl,statusEl,offset){
  const n=pageEl.rows.length,start=Math.max(0,Math.min(offset,Math.max(0,Math.floor((n-1)/PAGE_SIZE)*PAGE_SIZE))),slice=pageEl.rows.slice(start,start+PAGE_SIZE);
  resultEl.replaceChildren();
  statusEl.textContent=(pageEl.status==='not_found'?'Няма точна лема/ключ / No exact lemma/key. ':pageEl.status==='no_matching_frames'?'Намерени са изходни записи, но филтрите не съвпадат / Source rows exist, none match filters. ':'')+n+' съвпадащи рамки / matched rows · '+pageEl.candidateRows+' изходни записа / candidate rows. '+(n?'Показани / Showing '+(start+1)+'–'+(start+slice.length)+' от / of '+n+'. ':'')+NOTICE;
  const sourceCard=make(resultEl,'section');sourceInfo(sourceCard,pageEl.source);
  for(const row of slice)renderRow(resultEl,row,pageEl.source);
  parent.hidden=n<=PAGE_SIZE;return {offset:start,total:n,returned:slice.length,hasPrevious:start>0,hasNext:start+slice.length<n};
 }
 return {PAGE_SIZE,NOTICE,lookup,renderPage};
})();
