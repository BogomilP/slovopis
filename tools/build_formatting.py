"""Deterministic formatting scope index; source cards remain in canonical JSON."""
from pathlib import Path
import json
P=Path(__file__).resolve().parents[1]
R=P/'references'; D=P/'data'

def save_json(path,val):path.write_text(json.dumps(val,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def js(name,val):(D/(name+'.js')).write_text('BGLOAD('+json.dumps(name)+','+json.dumps(val,ensure_ascii=False,separators=(',',':')).replace('\u2028','\\u2028').replace('\u2029','\\u2029')+');\n',encoding='utf-8')
# The explicit section hierarchy uses source page identifiers, not a verbatim copy
# of their text. Counts are for our independently authored editorial coverage.
ancestry={'3082':['3083','3109','3125','3144'],'3252':['3253','3277'],'3302':['3319','3330','3355','3390','3401'],'3417':['3443','3476','3506','3486','3496','3502'],'3476':['3486','3496','3502'],'3644':['3647','3676','3709','3723','3735','3745','3748','3759'],'3745':['3748','3759']}
base_links=['3082','3083','3109','3125','3144','3175','3252','3253','3277','3302','3319','3330','3355','3390','3401','3417','3443','3476','3506','3520','3566','3581','3608','3644','3647','3676','3709','3723','3735','3745']
ancestry['3080']=list(dict.fromkeys(base_links+['3486','3496','3502','3748','3759']))
cards=json.loads((R/'editorial-cards.json').read_text(encoding='utf-8'))
entries={}
for section in ['3080']+ancestry['3080']:
 sections={section,*ancestry.get(section,[])}
 ordered=list(dict.fromkeys([section,*ancestry.get(section,[])]));ids=[c['id'] for key in ordered for c in cards if c['url']=='https://beron.mon.bg/rechnik/'+key]
 if not ids:raise ValueError('No local coverage for formatting pointer '+section)
 entries[section]={'url':'https://beron.mon.bg/rechnik/'+section,'card_ids':ids,'count':len(ids),'scope':'Original notes with source pointers; not the original text or a complete subrule transcription.'}
result={'root':'3080','checked_date':'2026-12-26','directly_linked_pages':base_links,'additional_child_pages':['3486','3496','3502','3748','3759'],'status':'Independent practical guidance for every mapped topic, not a claim of full official word-for-word or subrule coverage.','sections':entries}
save_json(R/'FORMATTING-COVERAGE.json',result)
js('formatting-scope',result)
js('cards',cards)
js('topics',json.loads((R/'TOPICS.json').read_text(encoding='utf-8')))
