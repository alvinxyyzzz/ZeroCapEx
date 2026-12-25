"""Deterministic rebuild from only the source-attributed public release -- no external data fetch."""
from pathlib import Path
import gzip,hashlib,json,zipfile,sys,subprocess,shutil
B=Path(__file__).resolve().parent
manifest=json.loads((B/'data/input-manifest.json').read_text())
bundle=B/'data/public-snapshot.zip'
parts=manifest.get('parts') or []
bb=bundle.read_bytes() if bundle.exists() else b''.join((B/'data'/x['file']).read_bytes() for x in parts)
assert hashlib.sha256(bb).hexdigest()==manifest['sha256'], 'Public snapshot hash mismatch'
from io import BytesIO
with zipfile.ZipFile(BytesIO(bb)) as z:
 for name in ['source-public.json','uk-extra.json','full-source.zip']:
  data=z.read(name);assert hashlib.sha256(data).hexdigest()==manifest['inputs'][name]['sha256'];(B/name).write_bytes(data)
regional=gzip.decompress((B/'data/regional.json.gz').read_bytes())
assert hashlib.sha256(regional).hexdigest()=='ac3e6cd7ab513245b2848fc44461c21012680d1157f7a97820e89d7ad9f4d7d8', 'Regional source checksum mismatch'
(B/'data/regional.json').write_bytes(regional)
# Always build forward from a clean generated publish directory. Inputs and
# editable source are outside dist/ and are never removed by this cleanup.
dist=B/'dist'
if dist.is_symlink():
 raise RuntimeError('Refusing to clear a symlinked publish directory')
if dist.exists():
 assert dist.is_dir() and ((dist/'manifest.json').is_file() or not any(dist.iterdir())), 'Refusing to clear unrecognized dist/'
 shutil.rmtree(dist)
origin=sys.argv[1] if len(sys.argv)>1 else 'https://alvinxyyzzz.github.io/ZeroCapEx'
subprocess.run([sys.executable,'build.py','source-public.json',origin],cwd=B,check=True)
subprocess.run([sys.executable,'extend.py','full-source.zip'],cwd=B,check=True)
