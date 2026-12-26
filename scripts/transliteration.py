"""Factual letter correspondences from Bulgaria's Transliteration Act, arts. 4–6.
No legal identity/name certification, inverse conversion, translation, or geographic
term classification is claimed. This is a local deterministic aid only.
"""
import re,unicodedata
LAW='https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16943'
TABLE=dict(zip('абвгдежзийклмнопрстуфхцчшщъьюя',['a','b','v','g','d','e','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','h','ts','ch','sh','sht','a','y','yu','ya']))
TABLE['ѝ']='i' # practical folding of the stressed pronoun's letter, not separate alphabet entry
PAIRS={'дж':'dzh','дз':'dz','ьо':'yo','йо':'yo'}
def proper_case(token,out):return out.upper() if token.isupper() else out[:1].upper()+out[1:] if token[:1].isupper() else out

def word_translit(token):
 low=token.lower()
 if low=='българия':return proper_case(token,'bulgaria')
 out=[];pos=0
 while pos<len(token):
  c=token[pos];pair=low[pos:pos+2]
  if pair=='ия' and pos+2==len(token):o='ia';k=2
  elif pair in PAIRS:o=PAIRS[pair];k=2
  elif low[pos] in TABLE:o=TABLE[low[pos]];k=1
  else:o=c;k=1
  out.append(proper_case(token[pos:pos+k],o) if k>1 else (o[:1].upper()+o[1:] if c.isupper() else o));pos+=k
 return ''.join(out).upper() if len(token)>1 and token.isupper() and all(x in TABLE for x in low) else ''.join(out)

def transliterate(query):
 normalized=unicodedata.normalize('NFC',unicodedata.normalize('NFD',query).replace('\u0301',''))
 unsupported=sorted({c for c in normalized if 'CYRILLIC' in unicodedata.name(c,'') and c.lower() not in TABLE})
 result=re.sub(r'[^\W\d_]+',lambda m:word_translit(m.group()) if any(c.lower() in TABLE for c in m.group()) else m.group(),normalized,flags=re.UNICODE)
 return dict(query=query,results=[dict(transliteration=result,unsupported_cyrillic=unsupported,provenance={'source':'Bulgarian Transliteration Act (ДВ 19/2009), arts. 4–6','url':LAW,'official_beron':False,'evidence_type':'statutory letter mappings; independently implemented'})],caution='Letter-based aid only. Personal-document names may have established spellings; geographic terms may require translation; legal/official use requires applicable current rules and exact existing identity spelling. Non-Bulgarian Cyrillic is left unchanged, if unsupported. Not reversible.')
