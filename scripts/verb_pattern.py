"""Offline, source-scoped reference to the 2024 Stancheva thematic-class grid.

Matches explicitly supplied morphological features; performs no surface-form
analysis, lexical type assignment, generation, grammatical verdict or editing.
"""
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
REFERENCE=ROOT/'references/VERB-THEMATIC-CLASSES-2024.json'
EXPECTED_SHA='f0343ba299794ca269708455310f362f71df25b1f564bdef67a55f4229e424d3'
FIELDS=('present','aorist','imperfect','aspect','transitivity')
TYPED_VALUES={
 'present':('е','и','а','я','unknown','ambiguous'),
 'aorist':('а','о','и','Ø','е','я','unknown','ambiguous'),
 'imperfect':('а','е','я','unknown','ambiguous'),
 'aspect':('imperfective','perfective','unknown','ambiguous'),
 'transitivity':('transitive','intransitive','unknown','ambiguous')
}
DESCRIPTIONS={
 'present':'Already analyzed thematic vowel value in present third-person singular, not a surface form.',
 'aorist':'Already analyzed aorist first-person singular thematic value. Ø means actual zero; е and я trigger clarification, not automatic aliasing.',
 'imperfect':'Already analyzed imperfect first-person singular thematic value. Written я is not automatically mapped.',
 'aspect':'Caller-verified lexical-sense aspect; unknown means omit, ambiguous requests clarification.',
 'transitivity':'Caller-verified lexical-sense transitivity; unknown means omit, ambiguous requests clarification.'
}
def validate_field(field,value):
 if field not in TYPED_VALUES or not isinstance(value,str) or value not in TYPED_VALUES[field]:raise ValueError(field+' must be an explicit supported feature value, unknown or ambiguous; never a surface word')
 return value
def load_reference(path=REFERENCE):
 raw=Path(path).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=EXPECTED_SHA:raise ValueError('Historical thematic reference bytes differ from source-reviewed edition')
 d=json.loads(raw)
 if d.get('schema_version')!=1 or d['source']['license']!='CC BY 4.0' or len(d['classes'])!=10 or len(d['profiles'])!=4 or [c['class_id']for c in d['classes']]!=list(range(1,11)) or len({tuple(c['thematic_values'][f]for f in FIELDS[:3])for c in d['classes']})!=10 or len({(p['transitivity'],p['aspect'])for p in d['profiles']})!=4 or d['historical_reported_counts']['macrotype_combinations']!=40:raise ValueError('Unexpected historical class/profile inventory')
 return d
def lookup(*,present=None,aorist=None,imperfect=None,aspect=None,transitivity=None):
 provided={k:validate_field(k,w)for k,w in zip(FIELDS,(present,aorist,imperfect,aspect,transitivity))if w is not None}
 data=load_reference();clarifications=[]
 for k,w in provided.items():
  if w=='ambiguous':clarifications.append({'field':k,'reason':'The caller identified ambiguity; resolve the lexical sense and feature analysis before matching.'})
  elif w=='я':clarifications.append({'field':k,'reason':'Graphic я alone is not the normalized thematic value а; confirm independently rather than silently substitute.'})
  elif k=='aorist' and w=='е':clarifications.append({'field':k,'reason':'The prose groups possible е/о, but Table 19 uses о in the two relevant triples; no raw alias is inferred.'})
 actual={k:w for k,w in provided.items()if w!='unknown'}
 results=[]
 if not clarifications:
  for c in data['classes']:
   if any(actual.get(k,c['thematic_values'][k])!=c['thematic_values'][k] for k in FIELDS[:3]):continue
   for p in data['profiles']:
    if any(actual.get(k,p[k])!=p[k]for k in FIELDS[3:]):continue
    results.append({'id':'class-%02d/%s'%(c['class_id'],p['profile_id']),'class_id':c['class_id'],'thematic_values':c['thematic_values'],'explicit_graphic_variants':c['explicit_graphic_variants'],'class_source_url':c['source_url'],'class_printed_page':c['printed_page'],'profile':p,'evidence_kind':'historical_class_macrotype_reference_not_lexeme_assignment'})
 status='clarify_input' if clarifications else 'no_table_match' if not results else 'exact_macrotype_reference' if len(actual)==5 and len(results)==1 else 'partial_candidates'
 action={'clarify_input':'Resolve input ambiguity before matching; do not infer a class or correction.','no_table_match':'The provided values do not match this historical table. Check the analysis and edition; absence is not an error.','exact_macrotype_reference':'Inspect the historical source row; this is not a lexical type assignment and says nothing about subtype or normative correctness.','partial_candidates':'Inspect the listed historical combinations; omitted or unknown features remain open.'}[status]
 return {'query_features':provided,'status':status,'candidate_count':len(results),'results':results,'clarifications':clarifications,'recommended_action':action,'source':data['source'],'representative_slots':data['representative_slots'],'historical_reported_counts':data['historical_reported_counts'],'scope_limits':data['scope_limits'],'requires_context_verification':True,'normative_correctness_assessed':False,'automatic_edit_authorized':False,'official_type_assignment':False,'complete_refined_type_inventory_bundled':False,'surface_lemma_analysis_performed':False}
