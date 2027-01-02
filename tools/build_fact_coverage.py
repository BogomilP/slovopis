"""Build static read-only independently organized coverage review and exact machine-readable inventory."""
from pathlib import Path
import sys,json,html
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from fact_coverage import make_matrix

def render(x,p):
 e=html.escape;n=x['navigation_summary'];c=x['counts'];s=['<!doctype html><html lang="bg"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Slovopis · What we actually cover</title><style>body{margin:0;background:#f3efe3;color:#193b34;font:16px/1.5 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:2rem}h1,h2,h3{font-family:Georgia,serif}a{color:#176552;overflow-wrap:anywhere}header{border-bottom:1px solid #b8c5b2;margin-bottom:1rem}section,details{background:#fffaf0;border:1px solid #c7d0bc;padding:1rem;border-radius:10px;margin-bottom:1rem}summary{cursor:pointer;font-weight:bold}table{border-collapse:collapse;width:100%;margin:1rem 0}td,th{padding:.55rem;border-bottom:1px solid #c7d0bc;text-align:left;vertical-align:top}code{overflow-wrap:anywhere}.tag{display:inline-block;background:#e4eadc;font:13px system-ui;padding:.25rem .4rem;border-radius:4px}.gap{background:#fae3c9}.unknown{background:#e8e2d5}.small{font-size:.87rem}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:.75rem}.metric{border:1px solid #c7d0bc;border-radius:8px;padding:.7rem}.metric b{display:block;font:2rem Georgia} @media(max-width:680px){main{padding:1rem}td,th{font-size:.83rem}table{display:block;overflow-x:auto}}</style><main><header><p>ПИСМЕН БЪЛГАРСКИ · '+e(x['edition'])+'</p><h1>Какво знаем и какво още проверяваме</h1><p>Доказателства за избрани правила и точно очертани пропуски. <a href="START.html">Търсене</a> · <a href="BERON-COVERAGE.html">Отчет за препратките</a> · <a href="references/FACT-COVERAGE.json">JSON за агенти</a></p></header>']
 if x.get('errata'):s[0]=s[0].replace('</style>','dd{overflow-wrap:anywhere;margin-inline-start:1rem}</style>')
 s.append('<section><h2>Finite review, not a universal denominator</h2><p>102 named review questions are <strong>not the total number of Bulgarian language rules</strong>. A rule can contain multiple conditions, lexical instances and exceptions. We do not know a verified complete official fact denominator. A source link is not a proof of full fact coverage.</p><div class="grid">')
 for label,value in [('Local original notes',c['original_notes']),('Scoped notes',c['scoped_notes']),('Orientation/source notes',c['orientation_notes']),('Review themes',c['themes']),('Named checks',c['review_checks']),('Explicit scoped checks',c['check_statuses']['explicit_selected_fact']),('Source-checked gaps',c['check_statuses']['source_checked_gap']),('Other unresolved or related checks',c['check_statuses']['uncertain']+c['check_statuses']['related_only']+c['check_statuses']['external_dataset_missing'])]:s.append(f'<div class="metric"><b>{value}</b>{e(label)}</div>')
 s.append('</div><p>'+str(c['scoped_notes'])+' notes have thematic scopes; '+str(c['orientation_notes'])+' orientation/source notes remain separately indexed. No automatic editing, no correctness verdict.</p></section><section><h2>БЕРОН — отделен навигационен отчет</h2><p>'+e(n['interpretation'])+'</p><p><strong>'+str(n['structured_navigation'])+'/'+str(n['observed_navigation'])+'</strong> structured navigation locators; '+str(n['structured_content'])+'/'+str(n['observed_content'])+' content-bearing locators; '+str(n['structured_terminal'])+'/'+str(n['observed_terminal'])+' terminal citations, plus '+str(n['bridge_only_terminal'])+' selective bridge-only references. '+str(n['uncited_nonterminal_navigation'])+' nonterminal navigation IDs lack a structured locator. Same dated audit as v0.18; no new enumeration.</p><table><thead><tr><th>Тема</th><th>Navigation</th><th>Content</th><th>Terminal + bridge</th><th>Uncited internal</th></tr></thead><tbody>')
 if x.get('source_note_append_summary'):s[-1]=s[-1].replace('Same dated audit as v0.18; no new enumeration.','Exact inherited v0.21.1 navigation audit; no fresh numbered navigation metadata check or enumeration.')
 for r in x['navigation_roots']:s.append(f'<tr><td><a href="{e(r["source_url"],quote=True)}">{e(r["label_bg"])}</a></td><td>{r["structured_navigation"]}/{r["observed_navigation"]}</td><td>{r["structured_content"]}/{r["observed_content"]}</td><td>{r["structured_terminal"]}+{r["bridge_only_terminal"]}/{r["observed_terminal"]}</td><td>{r["uncited_nonterminal_navigation"]}</td></tr>')
 s.append('</tbody></table></section>')
 # Authority records have different units and denominators; render exact factual metadata as escaped, nested markup, not an aggregated progress indicator.
 def field(v):
  if isinstance(v,dict):return '<dl>'+''.join('<dt><strong>'+e(str(k).replace('_',' '))+'</strong></dt><dd>'+field(a)+'</dd>' for k,a in v.items())+'</dl>'
  if isinstance(v,list):return '<ul>'+''.join('<li>'+field(a)+'</li>' for a in v)+'</ul>'
  if v is None:return 'Not verified / unknown'
  if isinstance(v,str) and v.startswith('https://'):return f'<a href="{e(v,quote=True)}">{e(v)}</a>'
  return e(str(v))
 s.append('<section><h2>Authority domains · separate units of measurement</h2><p>Publisher-reported quantities, historical type counts, independent morphology rows and syntax evidence cannot be added or treated as a percentage of complete Bulgarian grammar. <a href="references/MORPHOSYNTAX-AUTHORITY.md">Source summary</a> · <a href="references/MORPHOSYNTAX-AUTHORITY-AUDIT.json">Exact source-audit records</a></p>')
 for r in x['authority_domains']:
  s.append('<details><summary>'+e(r['label_bg'])+'</summary>'+field(r)+'</details>')
 s.append('</section><section><h2>Selected check closures · '+str(len(x['closure']))+'</h2><p>Every closure is limited to the named question and cited branches. Prior statuses and exact new references remain auditable; no claim about all official exceptions or factual completeness. <a href="references/FACT-CLOSURE-v200.json">Closure ledger</a> · <a href="references/FACT-REVIEW-CHECKS-v190.json">Prior checklist</a></p>')
 for r in x['closure']:
  s.append('<details><summary>'+e(r['check_id'])+' · '+e(r['current_check']['question_bg'])+'</summary>'+field(r)+'</details>')
 s.append('</section>')
 if x.get('source_note_append_summary'):
  a=x['source_note_append_summary']
  s.append('<section><h2>Допълнен локален корпус / Reviewed source-note append</h2><p>'+str(a['new_original_notes'])+' separately source-reviewed original notes; '+str(a['retained_review_questions'])+' historical selected questions and '+str(a['retained_historical_closures'])+' historical closures are unchanged. New review questions: '+str(a['new_review_questions'])+'. New closures: '+str(a['new_check_closures'])+'. No fresh numbered navigation metadata review.</p><p>'+e(a['interpretation'])+'</p><p><a href="references/FACT-SOURCE-NOTE-APPEND-v212.json">Exact append ledger</a> · <a href="references/FACT-COVERAGE-v211.json">Exact inherited v0.21.1 matrix</a>.</p></section>')
 if x.get('errata'):
  previous_errata=[r for r in x['errata'] if r['id']!=x.get('cardinal_correction_summary',{}).get('corrected_card_id')]
  s.append('<section><h2>Correction epoch · '+str(len(previous_errata))+' in-place corrections</h2><p>Official Ministry/БЕРОН codified rules precede other sources; a consultation clarifies rather than overrides the rule, and scholarly commentary is subordinate and scoped. Historical conflicting source metadata is retained here only for transparency, <strong>not normative support</strong>. The obsolete prior body is not displayed. These corrections add no notes or selected-check closures. <a href="references/CORRECTION-EPOCH-v211.json">Exact correction ledger</a> · <a href="references/FACT-COVERAGE-v200.json">Archived knowledge matrix used in v0.20 and v0.21.0</a> · <a href="references/HISTORICAL-RESTORE-v211.json.gz">Opt-in historical restoration archive (obsolete records; not normative guidance)</a>. SHA-256: <code>'+e(x['correction_summary']['historical_restore_archive']['sha256'])+'</code></p>')
  if x.get('source_note_append_summary'):s[-1]=s[-1].replace('Correction epoch ·','Historical v0.21.1 correction epoch ·',1).replace('These corrections add no notes or selected-check closures.','That correction epoch added no notes or selected-check closures.',1)
  for r in previous_errata:
   s.append('<details><summary>'+e(r['id'])+' · '+e(r['kind'])+'</summary><p><strong>Current corrected record only. Superseded wording is available only in the opt-in historical archive; its source conflict is not normative support.</strong></p>'+field(r)+'</details>')
  s.append('</section>')
 if x.get('cardinal_correction_summary'):
  a=x['cardinal_correction_summary'];r=next(z for z in x['errata'] if z['id']==a['corrected_card_id'])
  s.append('<section><h2>Поправка във v0.21.3 / Cardinal erratum</h2><p>'+e(a['interpretation'])+'</p><p>'+e(a['source_role'])+'</p><p><a href="references/CORRECTION-EPOCH-v213.json">Exact correction ledger</a> · <a href="references/FACT-CARDINAL-CORRECTION-v213.json">Exact fact lineage ledger</a> · <a href="references/FACT-COVERAGE-v212.json">Exact inherited v0.21.2 matrix</a> · <a href="references/HISTORICAL-RESTORE-v213.json.gz">Opt-in archival restoration; obsolete wording is not current advice</a>.</p><details><summary>'+e(r['id'])+' · '+e(r['kind'])+'</summary>'+field(r)+'</details></section>')
 s.append('<h2>Тематични проверки · '+str(c['themes'])+' области</h2>')
 labels={'explicit_selected_fact':'Изрично разгледан случай','related_only':'Свързана опора','source_checked_gap':'Проверен пропуск','uncertain':'Нужна проверка','external_dataset_missing':'Липсващ официален ресурс'}
 for t in x['themes']:
  s.append(f'<details id="{e(t["id"])}"><summary>{e(t["title_bg"])} · {len(t["checks"])} проверки</summary>')
  for z in t['checks']:
   status=z['status'];cls=' gap' if status=='source_checked_gap' else ' unknown'if status!='explicit_selected_fact'else''
   s.append(f'<article><p><span class="tag{cls}">{e(labels[status])}</span> <code>{e(z["id"])}</code> · {e(z["question_bg"])}</p><p class="small">{e(z["depth_notice"])}</p>')
   if z['card_ids']:s.append('<p class="small">Local cards: '+', '.join('<code>'+e(i)+'</code>' for i in z['card_ids'])+'</p>')
   urls=z['local_note_source_urls'];extra=z['additional_source_urls'];
   if urls:s.append('<p class="small">Local source locators: '+' · '.join(f'<a href="{e(u,quote=True)}">{i+1}</a>'for i,u in enumerate(urls))+'</p>')
   if extra:s.append('<p class="small">Additional checked pointers (not new canonical cards): '+' · '.join(f'<a href="{e(u,quote=True)}">{i+1}</a>'for i,u in enumerate(extra))+'</p>')
   s.append('</article>')
  s.append('</details>')
 s.append('<details><summary>Exact inventory of all '+str(c['original_notes'])+' independent notes</summary><table><thead><tr><th>ID / title</th><th>Scope</th><th>Exact source</th></tr></thead><tbody>')
 for z in x['inventory']:s.append(f'<tr><td><code>{e(z["id"])}</code><br>{e(z["title_bg"])}</td><td>{e(", ".join(z["scopes"]) or "Orientation")}</td><td><a href="{e(z["primary_url"],quote=True)}">{e(z["source_family"])}</a>{" (descriptive)" if z["descriptive_scope"] else ""}</td></tr>')
 s.append('</tbody></table></details><section><h2>Ограничения</h2><ul>'+''.join('<li>'+e(t)+'</li>'for t in x['limitations'])+'</ul><p>Offline CLI: <code>python -B scripts/bgref.py fact-coverage gaps</code>. MCP: <code>bg_fact_coverage</code>. Search one review question, scope, source or card ID without sending text outside your computer.</p></section></main></html>');Path(p).write_text(''.join(s)+'\n',encoding='utf-8')
def main():
 x=make_matrix(ROOT);(ROOT/'references/FACT-COVERAGE.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');render(x,ROOT/'FACT-COVERAGE.html');print('finite reviewed checks',x['counts']['review_checks'],'original notes',x['counts']['original_notes'])
if __name__=='__main__':main()
