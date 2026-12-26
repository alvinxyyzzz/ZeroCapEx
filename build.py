#!/usr/bin/env python3
# Rebuild with: python3 build.py /path/to/catalog.json [https://host/prefix]
import sys, json, html, re, os, hashlib, collections, shutil
from pathlib import Path
from urllib.parse import quote, urlparse
from decimal import Decimal

B=Path(__file__).resolve().parent
D=B/'dist'; D.mkdir(exist_ok=True)
d=json.loads(Path(sys.argv[1]).read_text()); root=sys.argv[2].rstrip('/') if len(sys.argv)>2 else 'https://alvinxyyzzz.github.io/ZeroCapEx'
pref=urlparse(root).path.rstrip('/')
# Add only independently attributed public supplements. Preserve frozen base inputs.
reg=json.loads((B/'data/regional.json').read_text()) if (B/'data/regional.json').is_file() else {'sources':[],'cases':[]}
from china62 import explicit_province
from taxonomy9 import classify as engineering_facets
translations=json.loads((B/'data/translation9.json').read_text())
extra9=json.loads((B/'data/acquisition9.json').read_text())
reg['cases']+=extra9['cases'];reg['sources']+=extra9['sources']
originals={r['id']:r for r in d['cases']+reg['cases']};rows=[dict(r) for r in originals.values()]; legacy_provinces=reg.get('legacyProvinceEvidence',{})
for r in rows:
 if r['title'] in translations:
  r['originalTitle']=r['title'];r['title']=translations[r['title']];r['titleLanguage']='en (translated from Traditional Chinese)'
 r.update(engineering_facets(r))
 if r.get('country')=='China': r['province']=explicit_province(r,legacy_provinces)
 if r['id'] in legacy_provinces: r['provinceEvidence']=legacy_provinces[r['id']]
sources=d['sources']+reg['sources']; src={str(s['id']):s for s in sources}
if not rows or len(src)!=len(sources):raise ValueError('Empty or duplicate sources')
def esc(x):return html.escape(str(x),quote=True)
def s(x):return x if isinstance(x,str) else str(x) if x is not None else ''
def path(p):
 if not p:return pref+'/'
 if p.startswith('#'):return pref+'/'+p
 return pref+'/'+p.lstrip('/')
def safeurl(x):return isinstance(x,str) and x.startswith('https://') and not re.search(r'(drive\.google\.com|docs\.google\.com|localhost|127\.0\.0\.1)',x,re.I)
def ahref(url,t):
 return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(t)}</a>' if safeurl(url) else esc(t)
def slug(x):return re.sub(r'[^a-z0-9-]+','-',s(x).lower()).strip('-')[:140]
def pretty(x):
 if x is None:return 'Not reported'
 if isinstance(x,(float,int)) and not isinstance(x,bool):return f'{x:,.4f}'.rstrip('0').rstrip('.') if x%1 else f'{int(x):,}'
 return str(x)
def money(v,r):
 if isinstance(v,dict):
  return (s(v.get('currency') or r.get('currency') or 'USD')+' '+pretty(v.get('value'))) if v.get('value') is not None else 'Not reported'
 return (s(r.get('currency') or 'USD')+' '+pretty(v)) if v is not None else 'Not reported'
def en(r):
 a=r.get('energy') or []; return '; '.join(s(e.get('type') or 'Energy')+': '+pretty(e.get('value'))+' '+s(e.get('unit')) for e in a if isinstance(e,dict) and e.get('value') is not None) or 'Not reported'
def val(x):
 if isinstance(x,dict):return ' '.join(str(x.get(k,'')) for k in ('value','unit') if x.get(k) is not None) or None
 return x
def note(x):
 if not x:return ''
 if isinstance(x,list):return ' '.join(s(i) for i in x)
 if isinstance(x,dict):return ' '.join(f'{k}: {v}.' for k,v in x.items())
 return str(x)
def add(p,htmltext):
 dest=D/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(htmltext)
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def chip(x,style=''):return '<span class="chip '+style+'">'+esc(x)+'</span>' if x else ''
def ext(sour):
 return '<span class="source-line">'+ahref(sour['url'],sour['title'])+' · '+ahref(sour.get('licenseUrl'),sour.get('license') or 'See source terms')+'</span>'
art='<svg aria-hidden="true" class="art" viewBox="0 0 600 300" preserveAspectRatio="xMidYMid slice" fill="none" stroke="currentColor" stroke-width="1.4"><defs><pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M25 0H0V25" opacity=".25"/></pattern></defs><rect width="600" height="300" fill="url(#grid)" stroke="none"/><g transform="translate(12 30) skewY(-12)"><path d="M55 210V124l67-28v30l72-34v30l70-32v118Z M265 208V90l76 32v88 M75 143h27v26H75z M124 138h27v26h-27z M174 138h27v26h-27z M220 134h27v26h-27z M288 135l32 12v26l-32-12z M285 91l7-68 20 8 4 73 M325 111l8-80 20 8 4 85 M30 231h475 M55 240h415"/><path d="M370 195v-38c0-22 52-22 52 0v39c0 18-52 18-52-1z M370 158c0 15 52 15 52 0 M430 201v-65c0-23 58-23 58 0v65c0 19-58 19-58 0z M430 135c0 16 58 16 58 0 M395 140v-22h60" stroke-width="2"/></g></svg>'
def hero(k,h,desc,detail=False):return '<section class="hero'+(' detail' if detail else '')+'"><div class="shell"><div class="copy"><div class="eyebrow">'+esc(k)+'</div><h1>'+esc(h)+'</h1><p>'+esc(desc)+'</p></div></div></section>'
nav=[('','Action plans'),('practices/','Best practices'),('workspace/','Decision workspace'),('sources/','Sources & data')]
def page(t,desc,content,route='',sel='',schema=None,script=False):
 canonical=root+'/'+route
 schemahtml='<script type="application/ld+json">'+js(schema)+'</script>' if schema else ''
 modehtml='<script>if([...new URLSearchParams(location.search).keys()].some(k=>["q","library","practice","country","province","sector","system","cap","energy","pay","status","scope","amount","carbon","benefit","stage","sort","page"].includes(k)))document.documentElement.classList.add("explore-mode")</script>' if script else ''
 return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>'+esc(t)+' | ZeroCapEx</title><meta name="description" content="'+esc(desc)+'"><link rel="canonical" href="'+esc(canonical)+'"><meta property="og:title" content="'+esc(t+' | ZeroCapEx')+'"><meta property="og:description" content="'+esc(desc)+'"><meta property="og:type" content="website"><link rel="icon" href="'+path('icon.svg')+'"><link rel="stylesheet" href="'+path('style.css')+'">'+modehtml+schemahtml+'</head><body><a class="skip" href="#main">Skip to content</a><header><div class="shell nav"><a class="brand" href="'+path('')+'"><span class="symbol" aria-hidden="true"><svg viewBox="0 0 36 36" width="31" height="31" fill="none"><circle cx="18" cy="18" r="12" stroke="currentColor" stroke-width="2.1" stroke-dasharray="60 16" transform="rotate(-45 18 18)"/><path d="m19 7-9 13h8l-2 9 11-15h-8z" fill="currentColor"/></svg></span>ZeroCapEx</a><nav aria-label="Primary">' + ''.join('<a '+('aria-current="page" ' if k==sel else '')+'href="'+('#main' if script and not k else path(k if k else '#main'))+'">'+v+'</a>' for k,v in nav)+'</nav><a class="header-release" href="'+path('sources/')+'"><span class="live-dot"></span> Open library · v9.3.1</a></div></header>'+content+'<footer><div class="shell"><b>ZeroCapEx · Industrial Energy Atlas</b><span><a href="'+path('sources/')+'">Data & attribution</a><a href="'+path('releases/full-release.zip')+'">Download data (ZIP)</a></span></div></footer>'+('<script src="'+path('intro.js')+'" defer></script><script src="'+path('app.js')+'" defer></script>' if script else '')+'</body></html>'
families=[
 ('air-supply','Compressed-air supply and end-use demand',r'(compressor (capacity|intake)|compressed.air (demand|branches)|unused compressed.air)', 'Compressors consume power to serve useful flow, leakage and inappropriate uses. Matching supply to the service required can reveal avoidable demand.', 'Verify the plant uses compressed air for this end use; an inert-gas network is not interchangeable with a compressed-air system.', 'Ask utilities for duty-cycle logs, load/unload behavior, pressure and actual end-use requirements.', 'Do not change supply or isolate branches without the responsible engineer, safety review and production authorization.'),
 ('planned-maintenance','Planned maintenance and avoidable operating losses',r'(preventive maintenance|lubrication management|door seals)', 'Maintaining equipment condition can prevent excess friction, leakage or energy-intensive operation from recurring.', 'Identify equipment, duty and maintenance scope; separate production reliability from energy savings.', 'Ask maintenance for service records, observed defects, duty cycles and a comparison period.', 'Maintenance records do not by themselves quantify savings or prove a repair caused a change.'),
 ('schedule-controls','Equipment schedules and demand-responsive controls',r'(setback|schedules? during|operating time|automate operation|idle run hours|time and temperature controls)', 'Matching permitted run time to actual process demand can reduce avoidable operation during idle periods.', 'Define which loads are discretionary and which must remain energized for process or safety reasons.', 'Request shifts, idle periods, control ownership and interval loads; compare like output and service.', 'Never switch off safety, quality, essential conditioning or critical services without qualified review.'),

 ('metering','Energy metering and monitoring',r'(submeter|sub.meter|energy monitor|energy management system|metering)', 'Metered data can reveal when and where a load changes, but installing a meter does not by itself save energy.', 'Use a defined electrical, thermal or process boundary and a clear monitoring purpose.', 'Ask the energy manager for a metering plan, boundaries, timestamps, access, calibration status and who will investigate changes.', 'Do not attribute site-wide savings to monitoring hardware without evidence of follow-up actions and a comparable baseline.'),
 ('air-leaks','Compressed-air leak management',r'(air.{0,32}leak|leak.{0,32}(?:compressed.air|air system|pneumatic))','Unintended air loss can keep compressors delivering pressure even when useful demand is unchanged.','Use a known compressed-air distribution boundary, rather than assuming every leak relates to process air.','Maintenance and energy teams: review an existing leak register, permitted survey procedure, comparable load and hours, and repair/retest records.','Air use can change with production or pressure. A leak estimate alone is not measured compressor electricity.'),
 ('air-pressure','Compressed-air pressure and controls',r'(?:compress(?:ed|or).{0,38}(?:pressure|control|sequenc)|pressure.{0,32}air system)','Generation settings and the way compressors share demand can affect power consumption at a given service requirement.','Requires a verified supply boundary and the minimum pressure actually needed by connected equipment.','Ask the site compressed-air owner for demand and pressure trends, operating modes and critical end-user requirements.','Do not transfer a setpoint from another plant. Controls changes require qualified site review.'),
 ('lighting','Lighting schedules and efficiency',r'\b(lighting|luminaires?|lamps?|luminance|light fixtures?|bulbs?|LEDs?)\b','Unneeded operating hours and inefficient light sources each create a different type of electrical load.','Distinguish operating-hour changes from a fixture retrofit; confirm occupancy, required light levels and emergency circuits.','Facilities and EHS: gather zone schedules, fixture inventory, existing controls, metered load and lighting requirements.','Do not treat replacement costs as zero, or apply shutdown logic to life-safety lighting.'),
 ('steam-loss','Steam distribution and condensate',r'(steam trap|condensate|steam.{0,28}leak|steam distribution)','Lost steam or hot condensate can waste useful heat and make-up water before energy reaches the process.','Confirm equipment identity, process boundary, steam conditions and condensate return path.','Ask the qualified utilities team for trap survey, inspection dates, make-up water and boiler-fuel records.','A trap survey identifies potential; it does not authorize adjustment or work on pressurized equipment.'),
 ('insulation','Thermal insulation and heat loss',r'\binsulat','Heat transfer from exposed hot or cold surfaces can increase the energy required to maintain a process.','Only compare like surfaces, temperatures, duty cycles and permitted materials.','Ask engineering for insulation condition, area, temperatures, hours, and a permitted survey before selecting an intervention.','Safety-critical surfaces, moisture controls, and accessibility constraints require site review.'),
 ('heat-recovery','Waste heat recovery',r'(heat recover|recover.{0,25}(heat|energy from)|heat exchang|waste heat|recuperat)','Recoverable heat is useful only where a suitable heat sink exists at the same time as the source.','Check source and sink temperature levels, schedules, contamination and integration constraints.','Gather source/sink temperature and flow histories, process windows, maintenance requirements and incremental cost.','Do not treat waste heat as fully recoverable; feasibility is site-specific.'),
 ('motors-drives','Motor and drive efficiency',r'(motor|variable[ -](?:frequency|speed)|adjustable speed|\bvfd\b|\bvsd\b)','Motor losses and operation away from useful duty can increase electricity required for the delivered service.','Compare against the measured duty cycle and required torque, speed or flow, not motor nameplate alone.','Ask engineering for motor inventory, load profiles, control method, operating hours and expected production.','A replacement or drive installation often needs capital and cannot be inferred from a nominal efficiency percentage.'),
 ('boiler-operations','Boiler and combustion efficiency',r'(boiler|combustion|burner|excess air|blowdown)','A steam or hot-water plant may lose useful heat via combustion, blowdown, standby or excess distribution demand.','Compare the same steam or heat output at consistent load and fuel conditions.','Ask utilities for fuel bills, heat output, operating logs and permitted maintenance or testing history.','Combustion-related measures require qualified plant personnel; do not apply another site’s settings.'),
 ('cooling','Cooling and chilled-water systems',r'(chiller|refrigerat|cooling|chilled.water|coolant)','Work imposed on a cooling system depends on both process heat removal and how the system supplies it.','Check required process temperatures, operating hours, production conditions and weather where relevant.','Gather load, energy, flow or temperature trends and redundancy requirements with the cooling-system owner.','Different climate, controls or production can make two otherwise similar plants non-comparable.'),
 ('building-hvac','HVAC and building controls',r'(hvac|ventilat|air.condition|thermostat|space heat|building heat)','Air movement and conditioning loads depend on schedules, occupancy, safety requirements and ambient conditions.','Separate occupied or process-critical conditions from discretionary building conditioning.','Ask facilities for approved occupancy schedules, zone boundaries, ventilation requirements and meter data.','Never reduce required ventilation; a recommendation is not a site-specific setting.'),
 ('pumps-fans','Pumping and fan systems',r'\b(pumps?|pumping|fans?|blowers?)\b','Energy use depends on the fluid or airflow actually required and how the system delivers it.','Identify process service levels and separate system demand from equipment nameplate capacity.','Gather operating curves, control mode and measured flow or power with the site engineer.','A change affecting minimum flow, process pressure, air quality or redundancy requires qualified review.'),
 ('electric-operations','Electrical demand and operating schedules',r'(peak demand|load shift|shutdown|shut down|turn off|idle time|demand charge|power factor)','Avoidable idle demand or peak charges can affect bills even when annual energy savings differ.','Establish whether the source describes energy, peak demand, tariff savings, or a combination.','Request metered intervals, production calendar, tariff class and equipment constraints.','Do not present demand reduction in kW as an annual energy saving in kWh.'),
 ('water','Water and process-resource efficiency',r'(water use|water consumption|water conservation|water recycl|water savings?)','Reducing water or consumable use may reduce both operating cost and associated pumping or heating.','Identify the reported resource, units, system boundary and whether water is withdrawn, reused or avoided.','Ask utilities for water balance, process conditions, tariff components and paired before/after measures.','A water-flow rate or theoretical capacity is not an annual verified saving.')]
def classify(r):
 title=s(r['title'])
 if re.search(r'\b(no leaks? (?:found|detected)|no compressed.air leaks?)\b',title,re.I):return []
 matches=[k for k,n,rx,*_ in families if re.search(rx,title,re.I)]
 if re.search(r'\b(?:hydrogen|nitrogen|process gas|natural gas)\b',title,re.I) and not re.search(r'compressed.air|air compressor|pneumatic',title,re.I):
  matches=[k for k in matches if not k.startswith('air-')]
 if re.search(r'\b(?:air|desiccant|regenerative) dryers?\b',title,re.I) and not re.search(r'chiller|chilled.water|cooling tower',title,re.I):
  matches=[k for k in matches if k!='cooling']
 if not matches:
  key={'Compressed air':'air-supply','Controls and scheduling':'schedule-controls','Cooling':'cooling','Energy purchasing':'electric-operations','Heating and ventilation':'building-hvac','Lighting':'lighting','Motors':'motors-drives','Steam':'steam-loss','Heat recovery':'heat-recovery','Monitoring':'metering','Pumps':'pumps-fans','Building envelope':'insulation'}.get(r.get('system'))
  if key:matches=[key]
 return matches
uk_sources={x['id'] for x in sources if any(r.get('country')=='United Kingdom' and r.get('sourceId')==x['id'] for r in rows)}
regional_sources={r['id'] for r in reg['sources']}
# Interleave source markets across the entry edition, APAC first, without
# changing record values or claiming local projects are the largest savings.
def priority(r):
 country=str(r.get('country',''))
 return (0 if country in ('Taiwan','Japan','China','Vietnam','Viet Nam','Thailand','Indonesia','Malaysia','Singapore','Philippines','India','Republic of Korea','South Korea','Cambodia','Bangladesh','Sri Lanka','Australia','New Zealand','Pakistan','Nepal','Bhutan','Maldives','Afghanistan','Hong Kong','Macao','Macau','Mongolia','Brunei','Myanmar','Laos','Lao PDR','Timor-Leste','Papua New Guinea','Fiji','Solomon Islands','Vanuatu','Samoa','Tonga') else 2 if country=='United States' else 1,country)
queues=collections.defaultdict(collections.deque)
for r in rows:queues[priority(r)].append(r)
front=[]
for _ in range(3):
 for k in sorted(queues):
  if queues[k] and k[0]==0:front.append(queues[k].popleft())
rows=front+[r for k in sorted(queues) for r in queues[k]]
ids=set()
for r in rows:
 key=slug(r['id']); assert key and key not in ids,(key,r['id']); ids.add(key);r['slug']=key
 assert r['sourceId'] in src and safeurl(src[r['sourceId']]['url']),r['id']
 r['practices']=classify(r)
 if r['id']=='UK-BISC-RESIZE':r['paybackUpperBoundYearsExclusive']=1
 if r.get('sourceId') in uk_sources and r.get('capitalComponent')==0:r['zeroCapitalEvidence']=True
# Each release gets an identical intelligible subset whether read through HTML or JSON.
for sr in sources:
 assert sr.get('license') and safeurl(sr.get('licenseUrl')) and sr.get('title') and sr.get('author'),sr.get('id')
groups={k:[r for r in rows if k in r['practices']] for k,*_ in families}; used=[m for m in families if groups[m[0]]]
def casepath(r):return 'cases/'+r['slug']+'/'
def ccard(r):
 invest=money(r.get('investment'),r);pay=r.get('paybackYears');meta=' · '.join(v for v in [s(r.get('country')),s(r.get('province')),s(r.get('year')),s(r.get('sector'))] if v)
 return '<article class="card"><div class="chips">'+chip(r.get('system'))+chip(r.get('stage'),'ghost')+'</div><h3><a href="'+path(casepath(r))+'">'+esc(r['title'])+'</a></h3><p>'+esc(meta)+'</p><div class="bot"><span class="mini">Investment: '+esc(invest)+'</span><span class="mini">Payback: '+esc('<1 yr' if r.get('paybackUpperBoundYearsExclusive')==1 else pretty(pay)+(' yr' if pay is not None else ''))+'</span></div></article>'
def pcard(m):
 k,n,rx,why,ap,req,lim=m
 return '<article class="card"><div class="kicker">Practice brief</div><h3><a href="'+path('practices/'+k+'/')+'">'+esc(n)+'</a></h3><p>'+esc(why)+'</p><div class="bot"><span class="mini">'+str(len(groups[k]))+' linked records</span></div></article>'
def options(id,label):
 return '<label>'+label+'<select id="'+id+'" name="'+id+'"><option value="">All</option></select></label>'
def stat(n,t):return '<div class="stat"><strong>'+esc(n)+'</strong><span>'+esc(t)+'</span></div>'
def metric(n,v,h=''):return '<div class="metric"><small>'+esc(n)+'</small><b>'+esc(v)+'</b>'+('<small>'+esc(h)+'</small>' if h else '')+'</div>'
def link_case(r):return '<a href="'+path(casepath(r))+'">'+esc(r['title'])+'</a>'
def label(r,k):return s(r.get(k)) or 'Not reported'
def fmtstage(r):return ' · '.join(filter(None,[s(r.get('stage')),s(r.get('status'))])) or 'Not reported'
public={'release':d.get('release','Phase 1 reference release'),'coverage':{'legacySnapshot':d.get('coverage',{}),'regionSupplement':{'records':len(reg['cases']),'markets':dict(collections.Counter(r['country'] for r in reg['cases'])),'audit':reg.get('taiwanAudit'),'notes':reg.get('coverageReview')}},'sources':sources,'cases':[{k:v for k,v in r.items() if k not in ('province','provinceEvidence') or k in originals[r['id']]} for r in rows],'provinceLocationEvidence':legacy_provinces,'practices':[{'id':m[0],'title':m[1],'principle':m[3],'applicability':m[4],'minimumData':m[5],'limitation':m[6],'records':len(groups[m[0]])} for m in used]}
add('catalog.json',js(public))
index_fields=('id','slug','title','originalTitle','industryGroup','systemFamilies','equipmentTags','resourceCarriers','recordType','country','region','sector','process','system','scope','stage','status','year','investment','investmentRange','currency','paybackYears','paybackRangeYears','annualBenefit','ghg','capitalComponent','zeroCapitalEvidence','paybackUpperBoundYearsExclusive','practices','assessmentId','planYears','province')
add('search-index.json',js({'cases':[dict({k:r.get(k) for k in index_fields if r.get(k) is not None},energy=[{k:e[k] for k in ('type','value','unit') if k in e} for e in r.get('energy',[]) if e.get('type')]) for r in rows],'practices':[{'id':m[0],'title':m[1]} for m in used]}))
add('icon.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="12" fill="#1b2040"/><circle cx="24" cy="24" r="16" fill="none" stroke="#ff7149" stroke-width="2.5" stroke-dasharray="80 20" transform="rotate(-45 24 24)"/><path d="m25 9-12 17h10l-2 13 15-20H25z" fill="#ff7149"/></svg>')
shutil.copy(B/'style.css',D/'style.css');shutil.copy(B/'app.js',D/'app.js');shutil.copy(B/'intro.js',D/'intro.js')
countries=len({r['country'] for r in rows if r.get('country')})
stats=stat(f'{len(rows):,}','action records')+stat(countries,'countries')+stat(len(used),'practice briefs')+stat(len(sources),'source collections')
fields=[('country','Country'),('sector','Industry'),('system','System / equipment'),('cap','Reported investment'),('energy','Energy / resource'),('pay','Simple payback'),('status','Implementation status'),('scope','Record boundary'),('amount','Annual electricity saving'),('carbon','GHG figure'),('benefit','Annual financial benefit'),('stage','Evidence type'),('geography','Market region'),('lens','Implementation signal'),('province','China province / region')]
h=hero('Discover evidence','Industrial Energy Case Explorer','Compare published assessment records.')
h+='<main class="shell main explorer" id="main" tabindex="-1" aria-labelledby="explorer-title"><div class="explore-heading"><div><p class="kicker">02 / Investigate</p><h2 id="explorer-title">Action plan explorer</h2></div><p>Start with a system or a cost range. Open a case to see the estimate, its limits and the original source.</p></div><div class="dashboard"><div class="stats">'+stats+'</div><div class="scopeMount" id="scopeMount"></div></div>'
h+='<p class="coverage"><span class="info-dot" aria-hidden="true">i</span><span><b>Coverage in this edition:</b> '+esc(' · '.join(f'{k} {v:,}' for k,v in sorted(collections.Counter(r['country'] for r in rows).items(),key=lambda item:-item[1])))+'. Actions are not distinct factories. <a href="'+path('sources/')+'">How the sample was selected</a>.</span></p>'
h+='<form class="workspace filters" id="filters"><div class="search"><label>Search the action library<div class="search-control"><svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="10.8" cy="10.8" r="6.8"/><path d="m16 16 5 5"/></svg><input id="q" name="q" type="search" placeholder="Compressed air, steam, lighting, 空壓…" autocomplete="off"><kbd aria-hidden="true">/</kbd></div></label><button type="submit" class="btn">Search</button></div><div class="popular" id="quickFilters"><span>Explore:</span><a href="?cap=nocapital" data-key="cap" data-val="nocapital">No equipment capital</a><a href="?cap=low" data-key="cap" data-val="low">Up to USD 5k</a><a href="?systemFamily=Compressed+air%2C+gas+%26+vacuum" data-key="systemFamily" data-val="Compressed air, gas &amp; vacuum">Compressed air</a><a href="?pay=under1" data-key="pay" data-val="under1">Payback &lt; 1 yr</a></div><div class="workspace-grid"><aside class="filter-panel" aria-label="Search filters"><div class="panelhead"><h2>Filters</h2><button type="button" class="text-btn" id="clear">Reset</button></div><div class="fields primary-fields">'+''.join(options(*x) for x in [fields[i] for i in (12,0,14,13,3)])+'</div><details id="advanced"><summary>Advanced filters</summary><div class="fields">'+''.join(options(*x) for x in [fields[i] for i in range(1,12) if i!=3])+'</div></details><div class="filter-help"><b>Need a method, not a case?</b><p>Explore standardized briefs for data needed, where a measure may apply, and what to check.</p><a href="'+path('practices/')+'">Best practice library →</a></div></aside><section class="results-pane" aria-labelledby="result-title"><div class="result-head"><div><div class="kicker">Facility-level action plans</div><h2 id="result-title">Action explorer</h2><p class="result-count" id="count" role="status" aria-live="polite">Featured records</p></div><label class="sort-control">Sort by<select id="sort" name="sort"><option value="">Featured order</option><option value="recent">Newest assessments</option><option value="payback">Numeric payback (ascending)</option><option value="alpha">Action name (A–Z)</option></select></label></div><div class="applied" id="applied" aria-label="Active filters" hidden></div><p class="result-caution"><span aria-hidden="true">◉</span> Source values only. Audit estimates are not verified savings; no forecasts for your site.</p><div class="column-key" aria-hidden="true"><span>Action &amp; evidence</span><span>Energy / year</span><span>Financials &amp; payback</span></div><div id="cards" class="cards results">'+''.join(ccard(r) for r in rows[:6])+'</div><div class="pagination" id="pg" hidden></div><noscript><p>Enable JavaScript for live filtering or browse the <a href="'+path('directory/')+'">complete case directory</a>.</p></noscript><p class="small-note data-links"><a href="'+path('directory/')+'">Complete case directory</a> · <a href="'+path('sources/')+'">Definitions & attribution</a></p></section></div></form></main>'
dataset={'@context':'https://schema.org','@type':'Dataset','name':'ZeroCapEx Industrial Energy Atlas','description':'Curated, source-attributed industrial energy assessment recommendations and case records; source estimates are not measured savings.','url':root+'/','isAccessibleForFree':True,'license':list(dict.fromkeys(sr['licenseUrl'] for sr in sources)),'distribution':[{'@type':'DataDownload','encodingFormat':'application/json','contentUrl':root+'/catalog.json'}],'isBasedOn':[x['url'] for x in sources]}
add('index.html',page('Industrial Energy Case Explorer','Search source-attributed industrial energy improvement records and explore the evidence behind each measure.',h,'','',dataset,True))
h=hero('Measure library  /  16 screening briefs','Evidence-led best practices.','Identify what to investigate before selecting an action. Each brief explains the principle, the evidence to request, and which records informed it.')
h+='<main class="shell main" id="main"><p class="callout">Practice briefs are editorial screening guides, not installation instructions or proof that a measure will work at another facility. Case associations use action-title patterns, with the reported system as a fallback.</p><div class="cards practice-grid">'+''.join(pcard(m) for m in used)+'</div></main>'
add('practices/index.html',page('Best Practice Library','Evidence-linked industrial energy improvement practices, with conditions, data requirements and limitations.',h,'practices/','practices/'))
for m in used:
 k,n,rx,why,ap,req,lim=m; linked=groups[k];route='practices/'+k+'/'
 h=hero('Best practice · screening guide',n,why,True)+'<main class="shell main" id="main"><div class="breadcrumbs"><a href="'+path('practices/')+'">All best practices</a></div><section class="panel"><h2>When to investigate</h2><p>'+esc(ap)+'</p><h3>Owner and minimum evidence</h3><p>'+esc(req)+'</p><h3>Limits before acting</h3><p>'+esc(lim)+'</p></section><div class="sectionHead"><h2>Related case records</h2><a href="'+path('?practice='+k)+'">Explore all '+str(len(linked))+' and filter</a></div><p class="intro">These are leads from the published record titles, not independent engineering endorsements.</p><div class="cards">'+''.join(ccard(r) for r in linked[:9])+'</div></main>'
 add(route+'index.html',page(n,why,h,route,'practices/',{'@context':'https://schema.org','@type':'Article','headline':n,'url':root+'/'+route,'citation':list(dict.fromkeys(src[r['sourceId']]['url'] for r in linked))}))
for r in rows:
 sr=src[r['sourceId']];route=casepath(r);pay=r.get('paybackYears')
 h=hero('Facility action record · '+r['id'],r['title'],' · '.join(filter(None,[s(r.get('country')),s(r.get('province') or r.get('region')),s(r.get('sector')),s(r.get('year'))])),True)
 h+='<main class="shell main narrow" id="main"><div class="breadcrumbs"><a href="'+path('')+'">Case explorer</a> / <a href="'+path('?country='+quote(s(r.get('country'))))+'">'+esc(r.get('country') or 'Search countries')+'</a></div><div class="chips">'+chip(r.get('system'))+chip(r.get('scope'),'ghost')+chip(r.get('stage'),'gold')+'</div><h2 style="margin-top:23px">Reported economics &amp; resources</h2><p class="result-caution">Original assessment values and model estimates, not a forecast or proof of delivery.</p><div class="values">'+metric('Implementation investment',money(r.get('investment'),r),'Reported cost basis; not necessarily all-in')+metric('Annual financial benefit',money(r.get('annualBenefit'),r),'Source-period currency; not inflation-adjusted')+metric('Simple payback','<1 year' if r.get('paybackUpperBoundYearsExclusive')==1 else pretty(pay)+(' years' if pay is not None else ''),s(r.get('paybackBasis') or 'As reported unless noted below'))+metric('Energy / resource saving',en(r))+metric('GHG saving',pretty(val(r.get('ghg'))))+metric('Implementation status',label(r,'status'))+'</div>'
 if r.get('investmentRange') or r.get('paybackRangeYears'):
  cost=r.get('investmentRange') or {};pb=r.get('paybackRangeYears') or {}
  h+='<p class="small-note"><b>Reported ranges:</b> '+esc(cost.get('currency',''))+' '+esc(pretty(cost.get('min')))+'–'+esc(pretty(cost.get('max')))+' · payback '+esc(pb.get('source') or 'Not reported')+'. No midpoint or exact values assumed.</p>'
 if 'capitalComponent' in r or 'otherComponent' in r:
  h+='<p class="small-note">Source cost components, when reported: capital '+esc(money(r.get('capitalComponent'),r))+' · other implementation cost '+esc(money(r.get('otherComponent'),r))+'. These are components of the implementation cost, not additional amounts.</p>'
 h+='<section class="panel evidence"><h2>Read the evidence</h2><p><b>Boundary:</b> '+esc(label(r,'scope'))+'. <b>Evidence:</b> '+esc(label(r,'stage'))+'.</p><p>'+esc(note(r.get('notes')) or 'Do not interpret a recommendation or implementation status as independently measured savings.')+'</p><p><b>Process / equipment:</b> '+esc(r.get('process') or r.get('system') or 'Not reported')+'</p></section>'
 h+='<p><b>Original source labels:</b> '+esc(r.get('sector') or 'Not reported')+' · '+esc(r.get('system') or 'Not reported')+'. <b>Normalized engineering tags:</b> '+esc(r['industryGroup'])+' · '+esc(', '.join(r['systemFamilies']))+' · '+esc(', '.join(r['equipmentTags']))+'. <b>Record type:</b> '+esc(r['recordType'])+'. Equipment tags describe the published action, not assumed industry applicability.</p>'
 if r.get('sourcePercent'):
  h+='<p><b>Source-reported relative change:</b> '+esc(r['sourcePercent'])+' (see source basis; not annualized).</p>'
 if r.get('originalTitle'):
  h+='<p><b>Original source title (Traditional Chinese):</b> '+esc(r['originalTitle'])+' · English title is a technical translation.</p>'
 if r.get('sourceUrl') and safeurl(r['sourceUrl']):
  h+='<p>'+ahref(r['sourceUrl'],'Open the individual source record ↗')+'</p>'
 if r.get('assessmentId') and (r.get('sourceId') in regional_sources):
  h+='<p><b>Published facility / assessment:</b> '+esc(r['assessmentId'])+'</p>'
 if r.get('country')=='China':
  h+='<p><b>Province-level location:</b> '+esc(r.get('province') or 'Not established')+'. <a href="'+esc(path('actions/?country=China&province='+quote(r.get('province') or 'Not established')))+'">Browse this location ↗</a></p>'
  if r.get('provinceEvidence'):
   pe=r['provinceEvidence'];h+='<p><b>Additional site-location evidence:</b> '+ahref(pe.get('url'),'Published location source ↗')+' · '+esc(pe.get('locator') or '')+' · '+esc(pe.get('basis') or '')+'</p>'
 if r['practices']:h+='<section class="panel"><h2>Related practice briefs</h2><p>'+ ' · '.join('<a href="'+path('practices/'+key+'/')+'">'+esc(next(m[1] for m in used if m[0]==key))+'</a>' for key in r['practices'])+'</p></section>'
 h+='<section class="panel source-panel"><h2>Trace this record</h2>'+ext(sr)+'<p><b>Original locator:</b> '+esc(label(r,'locator'))+'</p><p><b>Attribution:</b> '+esc(sr['author'])+'. <b>Source version:</b> '+esc(sr.get('version') or 'See cited publication')+'.</p><p><b>Changes:</b> '+esc(note(sr.get('changes')) or 'Selected fields, normalized labels and units where noted; not endorsed by source.')+'</p><p class="small-note">Do not add overlapping measures, treat missing values as zero, or infer site savings from this case. <a href="'+path('sources/')+'">Methods & scope</a>.</p></section></main>'
 add(route+'index.html',page(r['title'],'Source-attributed '+label(r,'country')+' industrial assessment: '+r['title'],h,route,'',{'@context':'https://schema.org','@type':'CreativeWork','name':r['title'],'url':root+'/'+route,'isBasedOn':r.get('sourceUrl') or sr['url'],'identifier':r['id']}))
coverage=collections.Counter(r.get('country') for r in rows);total=len(rows)
h=hero('Open data  /  Methodology','Sources & data.','See what we included, how evidence was filtered, and how to cite or reuse this release.')
h+='<main class="shell main narrow" id="main"><section class="panel"><h2>What this release covers</h2><p>'+esc(note((d.get('coverage') or {}).get('selection') or d.get('methodology')) or 'This is a curated edition of public assessment records and published studies, not a census of industrial energy projects. Published records are source-attributed public facts and materials admitted under documented terms; source-specific rights remain with their owners.')+'</p><p>'+esc(', '.join(f'{k}: {n:,} records' for k,n in sorted(coverage.items(),key=lambda t:-t[1])))+'. Records may describe measures, packages or alternatives, not distinct plants. Geographic coverage does not make the library globally representative.</p><p>Browse all capital levels. The no-capital filter requires the authors to explicitly describe no capital outlay, and does not infer it from blank or zero-filled spreadsheet cells. It is different from a reported zero implementation investment; labor, downtime and ongoing costs may still apply. “Up to USD 5,000” is a display threshold on historical nominal values, not a universal definition of low CAPEX.</p></section><section class="panel"><h2>How to interpret the numbers</h2><ul class="note-list"><li>Annual savings and investments retain source units and currency. An audit estimate is not measured, independently verified or guaranteed at another site. Implementation status is a separate field.</li><li>For US IAC records, an affirmative implementation code can include a firm plan in the following 12 months; it does not establish verified savings. Reported implementation costs may be estimates.</li><li>Missing, withheld and unavailable values display as “Not reported,” never as zero. Input conflicts and records without clear reuse permission are excluded or left unquantified. Positive and negative quantities, when explicitly present, retain their source signs.</li><li>The annual electricity filter compares positive electricity energy in kWh/year or MWh/year only, converting to kWh for filtering, not altering the source value. It does not treat kW of demand as consumption. Different energy carriers, water rates and electrical demand are not summed. Do not pool currencies, compare nominal project costs across tariff years without adjustment, or add mutually exclusive alternatives.</li><li>Practice briefs are original editorial guidance linked by explicit title patterns or a labeled system fallback. They are discovery aids, not site engineering advice; unclassified cases are retained. No private factory documents, plant inputs or sign-in are needed. The application adds no third-party analytics, tracking cookies or facility-data uploads; your search and filter selections are encoded in the page URL.</li></ul></section><h2>Source register</h2>'
for sr in sources:
 nr=sum(1 for r in rows if r['sourceId']==sr['id'])
 h+='<article class="one"><div class="kicker">'+esc(sr['id'])+' · '+str(nr)+' records</div><h3>'+ahref(sr['url'],sr['title'])+'</h3><p>'+esc(sr['author'])+' · '+esc(sr.get('version') or 'Original publication')+'</p><p>Reuse: '+ahref(sr.get('licenseUrl'),sr.get('license'))+'. '+esc(note(sr.get('changes')) or 'Fields selected and normalized.')+'</p></article>'
h+='<section class="panel"><h2>Reuse this snapshot</h2><p>Retain the source credit, version, original link, license and notes when reusing records. Source-specific terms remain attached. The project does not imply endorsement by data providers.</p><p><a href="'+path('catalog.json')+'">Machine-readable public release (JSON)</a> · <a href="'+path('manifest.json')+'">Release manifest and integrity hash</a> · <a href="'+path('directory/')+'">Browsable case directory</a></p></section></main>'
add('sources/index.html',page('Sources & Methods','Licensing, source attribution, coverage, inclusion and interpretation. Read the differences between audit estimates and measured results.',h,'sources/','sources/'))
listing=sorted(rows,key=lambda r:(s(r.get('country')),s(r.get('sector')),r['title'],r['id']));pages=(len(rows)+99)//100
def dirpage(p):return 'directory/' if p==0 else 'directory/'+str(p+1)+'/'
for p in range(pages):
 route=dirpage(p);chunk=listing[p*100:(p+1)*100]
 h=hero('Browse without JavaScript','Case directory','An index of all records in this edition, ordered by country, industry and action title.',True)+'<main class="shell main" id="main"><h2>Records '+str(p*100+1)+'–'+str(p*100+len(chunk))+'</h2><ol start="'+str(p*100+1)+'">'+''.join('<li>'+link_case(r)+' · '+esc(label(r,'country'))+' · '+esc(r['id'])+'</li>' for r in chunk)+'</ol><nav aria-label="Directory pages">'+ ' · '.join('<a href="'+path(dirpage(i))+'">'+str(i+1)+'</a>' for i in range(pages))+'</nav></main>'
 add(route+'index.html',page('Case directory · '+str(p+1),'All source-attributed case records.',h,route,''))
urls=['','practices/','sources/']+[dirpage(i) for i in range(pages)]+['practices/'+m[0]+'/' for m in used]+[casepath(r) for r in rows]
add('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+esc(root+'/'+u)+'</loc></url>' for u in urls)+'</urlset>')
add('.nojekyll','')
add('robots.txt','User-agent: *\nAllow: /\nSitemap: '+root+'/sitemap.xml\n')
add('manifest.json',js({'version':'1.0','counts':{'actions':len(rows),'countries':countries,'practiceBriefs':len(used),'sourceSets':len(sources)},'coverage':coverage,'sha256_catalog':hashlib.sha256((D/'catalog.json').read_bytes()).hexdigest(),'sourceSnapshotDetails':[{k:v for k,v in sr.items() if k in ('id','title','url','license','licenseUrl','version','sha256')} for sr in sources],'commercialValidation':'not tested','engineeredSavingsVerification':'not provided'}))
print(len(rows),'records;',len(used),'practice briefs;',len(urls),'indexable pages')
