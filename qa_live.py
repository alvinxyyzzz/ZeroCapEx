"""Verify the *unparameterized* production HTML against the locally built release.
Only public, read-only HTTPS requests; never publish a stale success.
"""
import json, os, sys, time
from urllib.request import Request, urlopen
root=sys.argv[1].rstrip('/')+'/'
build=os.environ['ZC_BUILD']
def read(url):
 with urlopen(Request(url,headers={'User-Agent':'ZeroCapEx-deployment-check'}),timeout=15) as r:
  assert r.status==200
  return r.read().decode('utf-8')
for attempt in range(19):
 try:
  marker=json.loads(read(root+'current-release.json?check='+str(int(time.time()//10))))
  assert marker['build']==build,'release marker'
  for path in ('','actions/','workspace/','practices/'):
   t=read(root+path)
   assert '<meta name="zc-build" content="'+build+'">' in t,'clean HTML: '+path
  print('Verified canonical home, action plans, workspace and practices: '+root+' ('+build+')');break
 except Exception as e:
  if attempt==18:raise
  print('Awaiting Pages propagation: '+str(e),flush=True);time.sleep(30)
