"""Apply a version-bound vector update to a NEW local optional model-pack directory.

No downloads, model execution, global installation or changes to the old pack.
Require the SHA-256 printed for the update archive in the matching release notes.
"""
from pathlib import Path
import argparse,hashlib,json,re,shutil,sys,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(ROOT/'tools'))
from semantic_intent import (local_dir,corpus,sha,ROOT,CORPUS,REV,MODEL_SHA,TOKENIZER_SHA,MAX_TOKENS,SCHEMA,VECTORS,MANIFEST,DIM)
from setup_semantic_pack import FILES,NOTICE,verified

MEMBERS={'semantic-update/pack.json','semantic-update/passages.npy','semantic-update/README.txt'}
MAX_ARCHIVE=4*1024*1024

def upgrade(old,update,dest,expected_sha):
    old=local_dir(old)
    zpath=Path(update).expanduser()
    if not zpath.is_absolute() or zpath.is_symlink() or not zpath.is_file() or str(zpath).startswith(('\\\\','//')):
        raise ValueError('Provide an explicit absolute local update ZIP')
    if not re.fullmatch('[a-fA-F0-9]{64}',expected_sha) or zpath.stat().st_size>MAX_ARCHIVE or sha(zpath)!=expected_sha.lower():
        raise ValueError('Update ZIP exceeds size or differs from expected release SHA-256')
    d=Path(dest).expanduser()
    if not d.is_absolute() or str(d).startswith(('\\\\','//')) or d.exists() or d.is_symlink() or not d.parent.is_dir():
        raise ValueError('Destination must be a NEW absolute local directory with an existing parent')
    d=d.parent.resolve()/d.name
    if d==old or old in d.parents:raise ValueError('Do not write inside the old pack')
    with zipfile.ZipFile(zpath) as z:
        info=z.infolist()
        if len(info)!=len(MEMBERS) or {i.filename for i in info}!=MEMBERS or sum(i.file_size for i in info)>MAX_ARCHIVE:
            raise ValueError('Unexpected update ZIP members or uncompressed size')
        m_raw=z.read('semantic-update/'+MANIFEST)
        v_raw=z.read('semantic-update/'+VECTORS)
    if len(m_raw)>100000:raise ValueError('Oversized update manifest')
    m=json.loads(m_raw.decode('utf-8'));docs,_=corpus()
    expected_corpus={n:sha(ROOT/n) for n in CORPUS}
    if m.get('schema')!=SCHEMA or m.get('model_revision')!=REV or m.get('model_sha256')!=MODEL_SHA or m.get('tokenizer_sha256')!=TOKENIZER_SHA or m.get('maximum_tokens')!=MAX_TOKENS or m.get('dimensions')!=DIM or m.get('views')!=2 or m.get('corpus_sha256')!=expected_corpus or m.get('doc_ids')!=[x['id'] for x in docs]:
        raise ValueError('Update is not for this exact installed reference and model revision')
    if m.get('vectors_bytes')!=len(v_raw) or hashlib.sha256(v_raw).hexdigest()!=m.get('vectors_sha256') or not len(docs)*2*DIM*4<=len(v_raw)<=len(docs)*2*DIM*4+1024:
        raise ValueError('Unexpected vector file or checksum')
    # Verify all immutable model files and provenance notices before creating a new path.
    for _,name,size,digest,blob in FILES:
        if not verified(old/name,size,digest,blob):raise ValueError('Old pack immutable file mismatch: '+name)
    notice=old/'NOTICE-MODEL.txt'
    if not notice.is_file() or notice.is_symlink() or notice.read_text(encoding='utf-8')!=NOTICE:
        raise ValueError('Old pack notice absent or modified')
    # Copy to a deliberately new directory; never replace any old files or model.
    d.mkdir(exist_ok=False)
    for _,name,size,digest,blob in FILES:
        shutil.copyfile(old/name,d/name)
        if not verified(d/name,size,digest,blob):raise ValueError('New copy verification failed: '+name)
    shutil.copyfile(notice,d/notice.name)
    (d/MANIFEST).write_bytes(m_raw);(d/VECTORS).write_bytes(v_raw)
    return {'status':'copied_verified','documents':len(docs),'model_files_reused':True,'network_used':False,'old_pack_unchanged':True,'caution':'No hardware execution test performed by updater. Use the new pack in an explicit separate CLI/MCP registration and verify before migration.'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--from-pack',required=True);p.add_argument('--vector-update',required=True);p.add_argument('--to-pack',required=True);p.add_argument('--sha256',required=True);a=p.parse_args()
    print(json.dumps(upgrade(a.from_pack,a.vector_update,a.to_pack,a.sha256),ensure_ascii=False,indent=2))
