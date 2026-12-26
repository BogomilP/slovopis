from pathlib import Path
import hashlib,sys
root=Path(__file__).resolve().parents[1]
errors=[]
for row in (root/'CHECKSUMS.sha256').read_text(encoding='ascii').splitlines():
 expected,path=row.split('  ',1);p=root/path
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=expected:errors.append(path)
print('Integrity: '+ ('OK' if not errors else 'changed/missing: '+', '.join(errors)))
sys.exit(bool(errors))
