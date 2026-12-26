"""Build the optional complete SCREENED corpus. No off-site requests, cookies or authentication.
Usage: python3 extend.py source-expanded/ (after build.py source-public.json [origin]).
"""
from pathlib import Path
import json, sys, math, html, hashlib, re, shutil, zipfile, tempfile
from urllib.parse import urlsplit,parse_qsl,urlencode,urlunsplit
from collections import Counter
B=Path(__file__).resolve().parent;D=B/'dist'; Z=Path(sys.argv[1]);tmp=tempfile.TemporaryDirectory();tmpdir=Path(tmp.name)
if Z.is_file():
 with zipfile.ZipFile(Z) as z:
  for name in z.namelist():
   if name.startswith('expanded/') and '..' not in name and not name.startswith('/'):z.extract(name,tmpdir)
 E=tmpdir/'expanded'
else:E=Z
P=json.loads((D/'catalog.json').read_text());M=json.loads((D/'manifest.json').read_text());C=P['cases'];S={v['id']:v for v in P['sources']}; manifest=json.loads((E/'index.json').read_text())
extras=[r for f in sorted(E.glob('cases-extra-*.json')) for r in json.loads(f.read_text())]; assert len(extras)==manifest['additionalCardCount'] and len(C)>=manifest['mainCardCount']
assert len(set(r['id'] for r in C+extras))==len(C)+len(extras)
F=(D/'index.html').read_text();root=re.search('<link rel="canonical" href="(.*?)">',F).group(1).rstrip('/');pre=urlsplit(root).path.rstrip('/')+'/'
esc=lambda x:html.escape(str(x),quote=True)
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def put(n,v):p=D/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v)
def fmt(n):
 if n is None:return 'Not reported'
 return f'{n:,.4f}'.rstrip('0').rstrip('.') if n%1 else f'{n:,.0f}'
def money(r,k):
 n=r.get(k)
 return (esc(r.get('currency') or 'USD')+' '+fmt(n)) if n is not None else 'Not reported'
def source(sr):return '<a href="'+esc(sr['url'])+'" target="_blank" rel="noopener noreferrer">'+esc(sr['title'])+'</a> · '+esc(sr['author'])+' · '+esc(sr['version'])+' · <a href="'+esc(sr['licenseUrl'])+'">'+esc(sr['license'])+'</a>. '+esc(sr.get('changes') or '')
def slug(x):return re.sub(r'[^a-z0-9-]+','-',str(x).lower()).strip('-')[:140]
def bkt(x):return hashlib.sha256(x.encode()).hexdigest()[:2]
def route(k):return 'archive/'+k+'/'
families={p['id']:p['title'] for p in P['practices']};mapping={}
for r in C:mapping[(r['sourceId'],r['title'],r.get('system'))]=r['practices']
# Same source + same mapped action title + same system required. Never borrow the match from a random sector.
from taxonomy9 import classify as engineering_facets
for r in extras:
 r.update(engineering_facets(r))
 r['practices']=mapping.get((r['sourceId'],r['title'],r.get('system')),[])
 r['slug']=slug(r['id']);r['bucket']=bkt(r['id'])
total=len(C)+len(extras);cc=Counter(r['country'] for r in C+extras); cnt=Counter(r['bucket'] for r in extras);states=Counter(r['status'] for r in C+extras)
# Dictionary-encode repeat values; the extended option does not fetch full fact sheets into mobile memory.
keys=['id','title','industryGroup','systemFamilies','equipmentTags','resourceCarriers','recordType','country','region','sector','system','scope','stage','status','year','investment','currency','paybackYears','annualBenefit','ghg','practices','energy','bucket'];dic_keys=('region','scope','sector','bucket','practices','system','status','currency','country','title','stage','industryGroup','systemFamilies','equipmentTags','resourceCarriers','recordType') # Stable public v3.1 dictionary order
maps={k:{} for k in dic_keys};vocs={k:[] for k in dic_keys};rr=[]
for r in extras:
 rec=[]
 for k in keys:
  v=r.get(k)
  if k in dic_keys:
   token=js(v);j=maps[k].get(token)
   if j is None:
    j=len(vocs[k]);maps[k][token]=j;vocs[k].append(v)
   rec.append(j)
  else:rec.append(v)
 rr.append(rec)
put('extra-search.json',js({'columns':keys,'dictionary':vocs,'rows':rr}))
def shell(t,desc,route,main):
 tmp=F[:F.index('<section class="hero')].replace('<title>Industrial Energy Case Explorer | ZeroCapEx</title>','<title>'+esc(t)+' | ZeroCapEx</title>').replace('href="'+esc(root)+'/"><meta property="og:title"','href="'+esc(root)+'/'+route+'"><meta property="og:title"')
 tmp=tmp.replace('<a aria-current="page" href="#main">Action plans</a>','<a href="'+pre+'#main">Action plans</a>')
 tmp=re.sub(r'<script type="application/ld\+json">.*?</script>','',tmp)
 tmp=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+esc(desc)+'">',tmp)
 tmp=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+esc(t)+'">',tmp)
 return tmp+'<main class="shell main narrow" id="main">'+main+'</main>'+F[F.index('<footer>'):F.index('<script src=')]+'</body></html>'
# Stable detail URLs use SHA-256(ID)'s first byte + immutable source ID, not a page number in a sorted list.
for k,num in sorted(cnt.items()):
 rs=[r for r in extras if r['bucket']==k];routepage=route(k);p='<div class="breadcrumbs"><a href="'+pre+'?library=full">Full case explorer</a> / <a href="'+pre+'archive/">Extended directory</a></div><div class="kicker">Supplemental assessment recommendations</div><h1>Case records · block '+k.upper()+'</h1><p class="intro">Each permanent record link opens at the corresponding evidence card below. These are audit proposals and source-reported estimates, not independently measured outcomes.</p>'
 for r in rs:
  sr=S[r['sourceId']];res='; '.join(esc(e['type'])+': '+fmt(e['value'])+' '+esc(e['unit']) for e in r['energy']) or 'Not reported'
  loc=esc(r['locator']);st=esc(r['stage']);status=esc(r['status']);title=esc(r['title']);kurl=pre+routepage+'#'+r['slug']
  tags=' · '.join(esc(r.get(key)) for key in ('country','region','sector','system','year') if r.get(key) is not None)
  p+='<article class="panel archiveCase" tabindex="-1" id="'+r['slug']+'"><div class="kicker">'+esc(r['id'])+'</div><h2><a href="'+kurl+'">'+title+'</a></h2><p>'+tags+'</p><p><b>Scope:</b> '+esc(r['scope'])+' · <b>Evidence:</b> '+st+' · <b>Implementation status:</b> '+status+'</p><dl class="spec"><dt>Estimated annual resource saving</dt><dd>'+res+'</dd><dt>Annual financial benefit</dt><dd>'+money(r,'annualBenefit')+'</dd><dt>Implementation investment</dt><dd>'+money(r,'investment')+'</dd><dt>Simple payback</dt><dd>'+(fmt(r.get('paybackYears'))+' years' if r.get('paybackYears') is not None else 'Not reported')+'</dd><dt>GHG saving</dt><dd>Not reported</dd></dl><p><b>Interpretation:</b> '+esc(r.get('notes') or '')+'</p><p><b>Source locator:</b> '+loc+' · <a href="'+esc(sr['url'])+'" target="_blank" rel="noopener noreferrer">'+esc(sr['id'])+' original</a> · '+esc(sr['version'])+' · <a href="'+esc(sr['licenseUrl'])+'">'+esc(sr['license'])+'</a> · <a href="#credit">attribution on this page</a>.</p>'
  if r['practices']:p+='<p><b>Best practices:</b> '+' · '.join('<a href="'+pre+'practices/'+z+'/">'+esc(families[z])+'</a>' for z in r['practices'])+'</p>'
  p+='</article>'
 p+='<section class="panel" id="credit"><h2>Original data and changes</h2>'+''.join('<p>'+source(S[sid])+'</p>' for sid in sorted({r['sourceId'] for r in rs}))+'<a href="'+pre+'sources/">All sources and methods</a></section>'
 put(routepage+'index.html',shell('Extended case records · '+k.upper(),'A permanent, attributed block of assessment records.',routepage,p))
directory='<div class="kicker">Extended archive</div><h1>Complete screened case directory</h1><p>Browse the '+f'{len(extras):,}'+' additional assessment recommendations, kept separate from the '+f'{len(C):,}'+' curated edition. Stable blocks are grouped by source record identifier, not by sector or size.</p><p><a class="btn" href="'+pre+'?library=full">Search all '+f'{total:,}'+' records</a></p><p><a href="'+pre+'directory/">Initial edition directory</a> · <a href="'+pre+'sources/">Coverage and licensing</a></p><ul class="blockList">'+''.join('<li><a href="'+pre+route(k)+'">Block '+k.upper()+'</a> ('+str(v)+')</li>' for k,v in sorted(cnt.items()))+'</ul>'
put('archive/index.html',shell('Extended case directory','Browse all additional public assessment records without JavaScript.','archive/',directory))
# Keep original first render fast and no extra retrieval without user action.
btn='<div class="scopeChoice"><div><b>Library edition</b><span class="mini" id="scopeSummary">Featured edition: '+f'{len(C):,}'+' searchable records</span></div><button type="button" class="btn" id="scopeToggle" aria-pressed="false">Search all '+f'{total:,}'+' records</button><span id="scopeNotice" role="status" class="small-note"></span></div>'
F=F.replace('<div class="scopeMount" id="scopeMount"></div>',btn)
F=F.replace('<strong>'+f'{len(C):,}'+'</strong><span>action records</span>','<strong>'+f'{total:,}'+'</strong><span>screened actions</span>')
F=F.replace('Actions are not distinct factories.','The extended US archive adds '+f'{len(extras):,}'+' records. Actions are not distinct factories.')
F=F.replace('Complete case directory</a> · ','Featured case directory</a> · <a href="'+pre+'archive/">Extended case directory</a> · ')
put('index.html',F)
sm=(D/'sitemap.xml').read_text().replace('</urlset>',''.join('<url><loc>'+esc(root+'/'+u)+'</loc></url>' for u in ['archive/']+[route(k) for k in sorted(cnt)])+'</urlset>');put('sitemap.xml',sm)
sfp=D/'sources/index.html';t=sfp.read_text()
breakdown=' · '.join(esc(str(k))+': '+f'{v:,}' for k,v in sorted(cc.items(),key=lambda item:-item[1]))
info='<section class="panel"><h2>Featured vs. full library</h2><p>The '+f'{len(C):,}'+' featured records are a curated entry point. Switch to <a href="'+pre+'?library=full">all '+f'{total:,}'+' screened records</a> for every recommendation admitted by this edition’s published rules, not every recommendation in the upstream workbook.</p><p>'+breakdown+'. Most records describe US assessments. Seven legacy German scenarios are alternatives at one plant; never add those alternatives together.</p><p>The US workbook contains '+f"{manifest['sourceUSAFullRows']:,}"+' recommendation rows; '+f"{manifest['screenedUSRows']:,}"+' remain after the filters above. This prioritizes legible economics and favors studies that report adequate data. A record is not proof of adoption or measured savings.</p><details><summary>US release inclusion / exclusion counts</summary><ul>'+''.join('<li>'+esc(str(v)+' — '+k.replace('_',' '))+'</li>' for k,v in manifest.get('firstExclusionWins',{}).items())+'</ul></details><p><a href="'+pre+'releases/expanded-index.json">Expanded manifest</a> · <a href="'+pre+'releases/full-release.zip">Complete attributed data snapshot (ZIP)</a> · <a href="'+pre+'archive/">JavaScript-free extended directory</a></p></section>'
t=t.replace('<h2>Source register</h2>',info+'<h2>Source register (featured edition)</h2>');sfp.write_text(t)
for k in families:
 q=D/'practices'/k/'index.html';txt=q.read_text();txt=txt.replace('>Explore all ', '>Explore featured ').replace('</section><div class="sectionHead"><h2>Related case records', '</section><p><a href="'+pre+'?library=full&amp;practice='+k+'">Search the complete library for this practice</a></p><div class="sectionHead"><h2>Related case records');q.write_text(txt)
archive=Z if Z.is_file() else E.parent/'expanded-release.zip';assert archive.is_file()
(D/'releases').mkdir(exist_ok=True);shutil.copy(archive,D/'releases/full-release.zip')
with zipfile.ZipFile(D/'releases/full-release.zip','a',zipfile.ZIP_DEFLATED) as z:
 if (B/'data/regional.json').is_file():z.write(B/'data/regional.json','supplements/regional.json')
 z.write(B/'data/translation9.json','supplements/translation9.json');z.write(B/'data/acquisition9.json','supplements/acquisition9.json');z.write(B/'taxonomy9.py','supplements/taxonomy9.py')
 z.write(B/'REGIONAL_PROVENANCE.md','supplements/REGIONAL_PROVENANCE.md')
 if (B/'uk-extra.json').is_file():z.write(B/'uk-extra.json','supplements/uk-extra.json')
 z.writestr('README-ZeroCapEx-current.txt',f'Full ZeroCapEx evidence release: {total:,} unique records. Read the original main catalog + expanded/cases-extra-* + supplements/uk-extra.json + supplements/regional.json. Distinct stage and cost coverage; regional planned actions are not verified or zero-cost. Retain all original attribution and licenses. A displayed recommendation can be unimplemented or estimated.')
manifest['currentFeaturedCardCount']=len(C);manifest['currentTotalCardCount']=total;manifest['currentCoverage']=cc;manifest['countsNote']='Legacy source snapshot counts exclude regional supplements. currentTotalCardCount and currentCoverage include admitted source-attributed regional measures.';put('releases/expanded-index.json',js(manifest))
M.update({'version':'2.2','interfaceVersion':'9.0.0','counts':dict(M['counts'],fullActions=total,extraActions=len(extras),htmlArchiveBlocks=len(cnt)),'fullCoverage':cc,'fullReleaseZipSha256':hashlib.sha256((D/'releases/full-release.zip').read_bytes()).hexdigest(),'fullCorpusNavigation':'Featured cases have individual static URLs; other records have permanent anchored HTML URLs in deterministic archive blocks.'});put('manifest.json',js(M))
print(f'Extended search: {total} = {len(C)} + {len(extras)}; stable static blocks {len(cnt)}; compact index {(D/"extra-search.json").stat().st_size} bytes')


# Immutable frontend assets prevent stale HTML/CSS/JS combinations at CDN edges.
# Hash data first so the JS points at the exact indexes. Publish only immutable
# current-release assets; remove the redundant staging filenames after linking.
# Enrich already generated guides without changing their underlying evidence.
from practice_ui import enhance
from decision import create,bridge
enhance(D,pre)
bridge(D,pre,C)
from evidence41 import enhance as evidence_layout
evidence_layout(D,pre)
decision_scripts=('decision-calc.js','decision-plan.js','decision-discover.js','plan41.js','roadmap6.js','decision-nav.js')
for name in ('navigation.js','practice.js')+decision_scripts:
    shutil.copyfile(B/name,D/name)
with (D/'style.css').open('a') as bundle:
    bundle.write('\n'+(B/'motion.css').read_text()+'\n'+(B/'practice.css').read_text()+ '\n'+(B/'home5.css').read_text()+'\n'+(B/'value6.css').read_text())
    for css in ('decision.css','decision-calc.css','decision-plan.css','decision-discover.css','calc41.css','plan41.css','evidence41.css','roadmap6.css'):
        if (B/css).exists():bundle.write('\n'+(B/css).read_text())
# Cohesive product palette: convert legacy green UI neutrals to blue/navy;
# source data and JavaScript calculation colors are not modified.
from colorsys import rgb_to_hls,hls_to_rgb
def refresh_color(match):
    token=match.group(0);raw=token[1:];raw=''.join(x*2 for x in raw) if len(raw) in (3,4) else raw
    r,g,b=[int(raw[i:i+2],16)/255 for i in (0,2,4)]
    h,l,s=rgb_to_hls(r,g,b)
    if not (.18<=h<=.51 and s>.055):return token
    rgb=hls_to_rgb(.631,l,min(.78,s*.95))
    return '#'+''.join(f'{round(x*255):02x}' for x in rgb)+raw[6:]
css=D/'style.css'
# Only CSS hex tokens; keep encoded SVG and source values untouched.
css.write_text(re.sub(r'#[0-9a-fA-F]{8}(?![0-9a-fA-F])|#[0-9a-fA-F]{6}(?![0-9a-fA-F])|#[0-9a-fA-F]{4}(?![0-9a-fA-F])|#[0-9a-fA-F]{3}(?![0-9a-fA-F])',refresh_color,css.read_text())+'\n'+(B/'brand7.css').read_text()+'\n'+(B/'pixel71.css').read_text()+'\n'+(B/'studio8.css').read_text()+'\n'+(B/'polish81.css').read_text())
assets={}
def fingerprint(name):
    p=D/name
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    fn=p.stem+'.'+h[:12]+p.suffix
    shutil.copyfile(p,D/fn)
    assets[name]={'filename':fn,'sha256':h,'size':p.stat().st_size}
    return fn
for name in ('search-index.json','extra-search.json'):
    fingerprint(name)
ap=D/'app.js'
script=ap.read_text()
for name in ('search-index.json','extra-search.json'):
    script=script.replace(name,assets[name]['filename'])
ap.write_text(script)
for n in ('style.css','app.js','intro.js','navigation.js','practice.js','icon.svg')+decision_scripts:
    fingerprint(n)
put('workspace/index.html',create(pre,root,shell,assets))
from progressive import split
split(D,root,pre)
from library6 import enhance as unify
unify(D,root,pre,cc)
smp=D/'sitemap.xml';smp.write_text(smp.read_text().replace('</urlset>','<url><loc>'+esc(root+'/workspace/')+'</loc></url></urlset>'))
# One current release; every visible product URL is clean and shareable.
# A content identifier changes whenever application sources or input data change.
release_inputs=sorted([p for p in B.iterdir() if p.is_file() and p.suffix in ('.py','.js','.css')]+[B/'data/input-manifest.json']+sorted((B/'data').glob('regional*.json'))+[B/'data/translation9.json',B/'data/acquisition9.json'])
release=hashlib.sha256(b''.join(p.name.encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest() for p in release_inputs)).hexdigest()[:20]
marker='<meta name="zc-build" content="'+release+'"><meta name="zc-root" content="'+esc(pre)+'">'
bootstrap='<script>'+(B/'canonical-entry.js').read_text()+'</script>'
put('current-release.json',js({'build':release,'interfaceVersion':'9.0.0'}))
shutil.copyfile(B/'latest-page.js',D/'latest-page.js')
for file in D.rglob('*.html'):
    content=file.read_text()
    content=content.replace('<meta charset="utf-8">','<meta charset="utf-8">'+marker+bootstrap,1)
    nav='<script defer src="'+pre+'navigation.js"></script>'
    practices='<script defer src="'+pre+'practice.js"></script>' if file.is_relative_to(D/'practices') else ''
    content=content.replace('</body>',nav+practices+'</body>')
    for n in ('style.css','app.js','intro.js','navigation.js','practice.js','icon.svg')+decision_scripts:
        content=content.replace(pre+n,pre+assets[n]['filename'])
    file.write_text(content)
# Previously shared launch link forwards to the one current canonical product;
# no duplicate application, old UI or second set of data.
target=pre
redirect='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Open ZeroCapEx v9.0.0</title><link rel="canonical" href="'+esc(root+'/')+'"><link rel="icon" href="'+pre+assets['icon.svg']['filename']+'"><link rel="stylesheet" href="'+pre+assets['style.css']['filename']+'"><meta http-equiv="refresh" content="0;url='+esc(target)+'"></head><body><main class="shell main narrow"><h1>ZeroCapEx v9.0.0</h1><p><a class="btn" href="'+esc(target)+'">Open the current website</a></p></main></body></html>'
put('launch-v3-1/index.html',redirect)
removed=0
for n,a in assets.items():
    legacy=D/n
    if legacy.is_file():
        removed+=legacy.stat().st_size
        legacy.unlink()
M['interfaceVersion']='9.0.0'
M['phase2']={'status':'public free beta','modules':['Action Plan Manager (shared)','Calculator Hub (energy/carbon, thermal and economics)','MACC & investment efficiency','Roadmap & scenarios (growth, schedule, on-site/off-site RE, export)'],'phase1Research':['Similar Case Finder','Action Fit Screening'],'url':root+'/workspace/','userData':'local browser only; explicit save or export','limitations':'Screening scenarios, no verification or site recommendation'}
M['build']=release
audit9={'records':len(C+extras),'byCountry':dict(cc),'recordType':dict(Counter(r['recordType'] for r in C+extras)),'systemTags':dict(Counter(x for r in C+extras for x in r['systemFamilies'])),'equipmentTags':dict(Counter(x for r in C+extras for x in r['equipmentTags'])),'resourceCarriers':dict(Counter(x for r in C+extras for x in r['resourceCarriers'])),'paybackPointOrUpperBound':sum(r.get('paybackYears') is not None or r.get('paybackUpperBoundYearsExclusive')==1 for r in C+extras),'investmentPointValue':sum(r.get('investment') is not None for r in C+extras),'translatedTitles':sum(bool(r.get('originalTitle')) for r in C),'newRecordsByCountry':dict(Counter(r['country'] for r in json.loads((B/'data/acquisition9.json').read_text())['cases'])),'note':'Multiple equipment/energy tags are permitted; records are not unique plants. Counts are deterministic classifications, not human adjudication of every record.'}
put('taxonomy-audit.json',js(audit9))
source_page=D/'sources/index.html';source_text=source_page.read_text()
source_text=source_text.replace('<h3>Engineering classification</h3>','<h3>Engineering classification</h3><p>'+f"{audit9['recordType'].get('Individual action / audit recommendation',0):,} individual-action or recommendation records · {audit9['recordType'].get('Site package / scenario / programme',0):,} packages, scenarios or programmes · {audit9['recordType'].get('Site plan – limited technical detail',0):,} insufficient technical detail. {audit9['translatedTitles']:,} original Chinese titles have English translations. "+'<a href="'+pre+'taxonomy-audit.json">Download classification audit (JSON) ↗</a></p>')
source_page.write_text(source_text)
M['dataVersion']='3.0';M['taxonomyVersion']='9.0-v1';M['scopeAudit']=dict(Counter(r['recordType'] for r in C+extras));M['sourceLabelPolicy']='Canonical facets; original source labels retained in evidence';M['newAcquisitionCount']=len(json.loads((B/'data/acquisition9.json').read_text())['cases']);M['titleTranslationCount']=sum(bool(r.get('originalTitle')) for r in C)
regional=json.loads((B/'data/regional.json').read_text());M['chinaProvinceCoverage']=dict(Counter(r.get('province') or 'Not established' for r in C if r['country']=='China'))
M['assets']=assets
M['freshEntryUrl']=root+'/'
M['actionExplorerUrl']=root+'/actions/'
M['entryRedirectUrl']=root+'/launch-v3-1/'
put('manifest.json',js(M))
print('Immutable frontend asset names:',', '.join(v['filename'] for v in assets.values()))
print('Removed redundant staging aliases:',removed,'bytes; launch path is a canonical forwarding page.')
