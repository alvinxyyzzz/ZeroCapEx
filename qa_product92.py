"""Regression gate: every public evidence card has one purposeful path into planning."""
from pathlib import Path
import json,re,html
D=Path(__file__).parent/'dist'
m=json.loads((D/'manifest.json').read_text());c=json.loads((D/'catalog.json').read_text())
assert m['counts']['fullActions']==len(c['cases'])+m['counts']['extraActions']
for row in c['cases']:
 s=(D/'cases'/row['slug']/'index.html').read_text()
 assert s.count('Add to Action Plan →')==1,row['id']
 assert s.count('Find related actions →')==1,row['id']
 assert 'workspace/?reference='+row['id']+'#plan' in s,row['id']
 assert 'Use this case in a roadmap' not in s and 'Compare similar cases →' not in s,row['id']
n=0
for path in (D/'archive').glob('*/index.html'):
 s=path.read_text();a=s.count('<article class="panel archiveCase"')
 assert a and s.count('Add to Action Plan →')==a and s.count('Find related actions →')==a,path
 n+=a
assert n==m['counts']['extraActions']
guides=list((D/'practices').glob('*/index.html'))
supported=[f.parent.name for f in guides if 'Check my facility →' in f.read_text()]
assert set(supported)=={'air-leaks','lighting'},supported
for f in guides:assert f.read_text().count('Find related actions →')==1,f
w=(D/'workspace/index.html').read_text()
assert 'id="zc-match-full"' not in w and 'id="dw-snap-energy"' not in w
a=(D/m['assets']['app.js']['filename']).read_text();r=(D/m['assets']['roadmap6.js']['filename']).read_text()
assert 'Compare similar cases →' not in a and 'View evidence →' not in a
assert 'zr-case-query' not in r and 'Search public cases' not in r
assert 'zerocapex.roadmap.tab.v1' in r
assert 'From evidence<br><em>to a plan.</em>' in (D/'index.html').read_text()
print(f'Business flow QA: {len(c["cases"]):,} individual case pages, {n:,} archive records, {len(guides)} field guides and four workspace tools.')
