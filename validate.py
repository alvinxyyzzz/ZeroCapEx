#!/usr/bin/env python3
"""Release QA: fails if public fields, URLs, crosslinks or critical reference values drift."""
from pathlib import Path
import json, re, hashlib
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
D=Path(__file__).resolve().parent/'dist';p=json.loads((D/'catalog.json').read_text());man=json.loads((D/'manifest.json').read_text());idx=json.loads((D/man.get('assets',{}).get('search-index.json',{}).get('filename','search-index.json')).read_text())
rows=p['cases'];s={x['id']:x for x in p['sources']};assert len(rows)==len(idx['cases'])==man['counts']['actions'];assert len(rows)==len(set(x['id'] for x in rows))
canon=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',(D/'actions/index.html').read_text()).group(1))['url']
prefix=urlsplit(canon).path.rstrip('/')
def rel(x):return x[len(prefix):].lstrip('/') if prefix and x.startswith(prefix+'/') else x.lstrip('/')
class Linker(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('href','').startswith('/'):self.links.append(rel(urlsplit(a['href']).path))
nlinks=0;paths=list(D.rglob('*.html'));indexed=0
for path in paths:
 text=path.read_text();h=Linker();h.feed(text);assert re.search(r'<h1(?:\s|>)',text) and 'rel="canonical"' in text,path
 for x in set(h.links):
  assert (D/x).exists(),(path,x);nlinks+=1
 for bad in ['drive.google.com','docs.google.com','/workspace/','/home/agent/','@outlook.com','@hotmail.com','RESET Carbon','Bearer ','-----BEGIN','PRIVATE KEY']:
  assert bad not in text.replace(prefix+'/workspace/','/PUBLIC-DECISION-PAGE/'),(path,bad)
for r in rows:
 assert (D/'cases'/r['slug']/'index.html').exists()
 assert r['sourceId'] in s and r['locator'] and r['scope'] and r['stage'] and r['status'],r['id']
 assert all(e.get('value') is not None and e.get('unit') for e in r.get('energy',[]))
 assert r['investment'] is None or isinstance(r['investment'],(int,float,dict))
ca=next(r for r in rows if r['id']=='IN-COND-CA01')
assert ca['investment']==813.01 and ca['annualBenefit']==1560.98 and abs(ca['paybackYears']-.5)<1e-7 and ca['energy'][0]['value']==17.28 and ca.get('ghg') is None
assert 'air-leaks' in ca['practices'];assert man['sha256_catalog']==hashlib.sha256((D/'catalog.json').read_bytes()).hexdigest()
plain=(D/'catalog.json').read_text();assert not any(x in plain for x in ('drive.google.com','docs.google.com','/workspace/','/home/agent/','PRIVATE KEY','@outlook.com','@hotmail.com','RESET Carbon'))
if man.get('assets'):
 for n,a in man['assets'].items():
  f=D/a['filename'];assert f.exists() and hashlib.sha256(f.read_bytes()).hexdigest()==a['sha256'],n
  assert not (D/n).exists(), ('obsolete public alias',n)
 # Every regenerated page uses the same content-hashed CSS and SVG icon.
 # Only the canonical dynamically enhanced homepage includes the JS scripts.
 for f in paths:
  t=f.read_text()
  for n in ['style.css','icon.svg']:
   a=man['assets'][n];assert '/'+a['filename']+'"' in t,(f,n)
   assert not re.search(r'(?:href|src)="[^"]*/'+re.escape(n)+r'"',t),(f,n)
  if f!=D/'launch-v3-1/index.html':
   assert '/'+man['assets']['navigation.js']['filename']+'"' in t,f
   assert (('/'+man['assets']['practice.js']['filename']+'"') in t)==f.is_relative_to(D/'practices'),f
  if f!=D/'launch-v3-1/index.html':
   for url in re.findall(r'<a\b[^>]*?\shref="([^"]*)"',t):
    if url.startswith(prefix+'/'):
     assert not re.search(r'[?&](?:amp;)?v=',url),(f,url)
   assert '<meta name="zc-build" content="'+man['build']+'">' in t,f
  if f==D/'workspace/index.html':
   for n in ['decision-calc.js','decision-plan.js','decision-discover.js','plan41.js','roadmap6.js','decision-nav.js']:
    assert '/'+man['assets'][n]['filename']+'"' in t,(f,n)
   for k in ['discover','fit','calculate','finance','plan','scenario','roadmap']:assert 'id="'+k+'"' in t,k
  for n in ['app.js','intro.js']:
   assert not re.search(r'src="[^"]*/'+re.escape(n)+r'"',t),(f,n)
   if f==D/'index.html':
    assert (('/'+man['assets'][n]['filename']+'"') in t)==(n=='intro.js'),(f,n)
   if f==D/'actions/index.html':
    assert (('/'+man['assets'][n]['filename']+'"') in t)==(n=='app.js'),(f,n)
 # Public data payload is not rewritten; fingerprint the search indexes too.
 redirect=(D/'launch-v3-1/index.html').read_text();assert 'http-equiv="refresh"' in redirect and '0;url='+prefix+'/' in redirect and '?v=' not in redirect and 'name="robots" content="noindex,follow"' in redirect and 'entry-hero' not in redirect and '<script src=' not in redirect
print(json.dumps({'release':man['version'],'validated_html_pages':len(paths),'checked_distinct_page_target_pairs':nlinks,'source_sets':len(s),'action_records':len(rows),'briefs':len(p['practices']),'country_records':man['coverage'],'public_catalog_sha256':man['sha256_catalog'],'all_checks':'pass'},indent=2))

# Data-product regression gate.
import runpy
runpy.run_path(str(Path(__file__).parent / "qa_taxonomy9.py"),run_name="__main__")

runpy.run_path(str(Path(__file__).parent / "qa_product92.py"),run_name="__main__")
