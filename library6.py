"""One evidence library. Facility cases and editorial field guides remain distinct."""
from pathlib import Path
from html import escape
from urllib.parse import urlencode,urlsplit
from collections import Counter
import json,re
from china62 import province_panel
APAC={'Taiwan','Japan','China','India','Singapore','Indonesia','Thailand','Malaysia','Vietnam','Viet Nam','Philippines','South Korea','Republic of Korea','Cambodia','Bangladesh','Sri Lanka','Pakistan','Nepal','Bhutan','Maldives','Afghanistan','Hong Kong','Macao','Macau','Mongolia','Brunei','Myanmar','Laos','Lao PDR','Timor-Leste','Papua New Guinea','Fiji','Solomon Islands','Vanuatu','Samoa','Tonga','Australia','New Zealand'}
def enhance(dist,root,pre,cc):
    D=Path(dist);cat=json.loads((D/'catalog.json').read_text());sids={s['id'] for s in cat['sources']}
    supplement=Path(__file__).parent/'data/regional.json'
    reg=json.loads(supplement.read_text()) if supplement.exists() else {}
    def rail(view):
        return '<nav class="library-rail" aria-label="Action Library views">'+''.join('<a '+('aria-current="page" ' if view==v else '')+'href="'+pre+u+'">'+label+'</a>' for v,u,label in [('cases','actions/','Facility cases'),('guides','practices/','Field guides')])+'</nav>'
    def fn(p,old,new):
        t=p.read_text();assert old in t,str(p)+old;p.write_text(t.replace(old,new,1))
    p=D/'actions/index.html';t=p.read_text();start=t.index('<div class="explore-heading">');end=t.index('<div class="dashboard">',start)
    title='<div class="explore-heading"><div><p class="kicker">Industrial measures · Published evidence</p><h1 id="explorer-title">Action Library</h1></div><p>See what a real plant planned, assessed or reported. Switch to field guides for how to screen a measure at your own site.</p></div>'
    t=t[:start]+title+rail('cases')+t[end:]
    # Operational page: one count in the results, not a second landing-page dashboard.
    t=re.sub(r'<div class="dashboard">.*?</div></div></div>',lambda m:'<span id="library-total" data-total="'+str(sum(cc.values()))+'" hidden></span>',t,count=1,flags=re.S)
    t=re.sub(r'<p class="coverage">.*?</p>','',t,count=1,flags=re.S)
    t=t.replace('<div class="workspace-grid">','<div class="library-mobile-bar"><button type="button" class="btn light" id="filter-toggle" aria-expanded="true" aria-controls="library-filters" hidden>Filters</button><a href="#result-title" class="btn light" id="jump-results">See results ↓</a></div><div class="workspace-grid">',1)
    t=t.replace('<aside class="filter-panel evidence-filter" aria-label="Search filters">','<aside class="filter-panel evidence-filter" id="library-filters" aria-label="Search filters">',1)
    assert 'id="library-filters"' in t
    # Browser search covers plant identifiers and original titles; no private contact fields.
    t=t.replace('Search the action library','Search by measure or facility')
    currencies=sorted({(r.get('investment') or {}).get('currency') if isinstance(r.get('investment'),dict) else r.get('currency') for r in cat['cases'] if r.get('investment') is not None}-{None})
    def select(k,label):
        return f'<label>{label}<select id="{k}" name="{k}"><option value="">All</option></select></label>'
    main_fields=[('country','Country'),('industryGroup','Observed industry'),('systemFamily','System family'),('equipmentTag','Equipment / technology'),('resourceCarrier','Reported energy or resource')]
    financial=[('cap','Reported investment'),('pay','Simple payback')]
    deep_fields=[('recordType','Record specificity'),('evidenceClass','Evidence type'),('lens','Implementation approach (title-based)'),('amount','Annual electricity saving'),('carbon','Reported GHG quantity'),('benefit','Annual financial benefit')]
    curr='<label>Investment currency<select id="cap-currency">'+''.join('<option'+(' selected' if c=='USD' else '')+'>'+escape(c)+'</option>' for c in currencies)+'</select></label>'
    t=re.sub(r'<div class="fields primary-fields">.*?</div>', '<section class="filter-tier"><div class="filter-tier-title"><span>01</span><b>Find a technical match</b><small>Choose one or more technical attributes.</small></div><div class="fields primary-fields">'+''.join(select(k,v) for k,v in main_fields)+'</div></section><section class="filter-tier"><div class="filter-tier-title"><span>02</span><b>Screen the business case</b><small>Choose native currency for numeric investment bands. Payback is currency-independent.</small></div><div class="fields finance-fields">'+curr+''.join(select(k,v) for k,v in financial)+'</div></section>',t,count=1,flags=re.S)
    t=re.sub(r'<details id="advanced"><summary>.*?</summary><div class="fields">.*?</div>', '<details id="advanced"><summary>03 · Evidence &amp; reported outcomes</summary><div class="fields">'+''.join(select(k,v) for k,v in deep_fields)+'</div>',t,count=1,flags=re.S)
    t=t.replace('Narrow records using reported site and equipment details.','Technical categories describe reported precedents, not universal suitability. Original labels remain on evidence pages.')
    t=t.replace('No equipment capital does not mean zero total cost. USD bands compare reported nominal amounts; missing costs remain unknown.','No equipment capital does not mean zero total cost. Missing figures remain unknown.')
    t=t.replace('Energy / year','Reported resource saving').replace('Reported resources / year','Reported resource impact')
    t=t.replace('<div class="filter-help">','<div class="filter-help">',1)
    t=t.replace('Best practice library →','Open field guides →').replace('Featured order','APAC first')
    tray='<section id="lead-tray" class="lead-tray" hidden aria-label="Selected actions"><div><b id="lead-count">Selected cases</b><p>Add up to 50 public references. Your site cost and savings inputs stay blank.</p></div><button type="button" id="lead-clear" class="btn light">Clear selection</button><button type="button" id="lead-go" class="btn">Add to Action Plan →</button><span role="status" id="lead-message"></span></section>'
    t=t.replace('<div class="applied"',tray+'<div class="applied"',1)
    t=t.replace('id="count" role="status" aria-live="polite">Featured records','id="count" role="status" aria-live="polite">Loading action records…')
    t=re.sub(r'(<div id="cards" class="cards results">).*?(</div><div class="pagination")',lambda m:m.group(1)+'<div class="empty" aria-hidden="true">Loading the action library…</div>'+m.group(2),t,count=1,flags=re.S)
    t=t.replace('Featured case directory','Case directory').replace('Extended case directory','Assessment archive')
    p.write_text(t)
    p=D/'practices/index.html';fn(p,'<div class="practice-overview">',rail('guides')+'<div class="practice-overview">')
    t=p.read_text().replace('Evidence-led best practices.','Field guides.').replace('Measure library  /  16 screening briefs','Action library / '+str(len(cat['practices']))+' field guides')
    p.write_text(t)
    cnt=Counter(r['country'] for r in reg.get('cases',[]));m=Counter(r['stage'] for r in reg.get('cases',[]))
    p=D/'sources/index.html';t=p.read_text()
    t=re.sub(r'(US-IAC23 · )\d+( records)',lambda m:m.group(1)+f"{cc.get('United States',0):,}"+m.group(2),t,count=1)
    # Replace redundant long list of country counts with exact selected coverage grid above.
    t=re.sub(r'<p>United States: [\d,]+ · Taiwan:.*?Most records describe US assessments\.', '<p>Most records describe US assessments.',t,count=1)
    t=t.replace('Curated demonstration library, not a prevalence sample.','Curated public evidence, not a representative industry sample.')
    apac=sum(n for c,n in cc.items() if c in APAC)
    t=t.replace('<h2>What this release covers</h2>', '<h2>What this release covers</h2><div class="source-summary"><b>'+f'{apac:,}'+' APAC records</b><span>Regional coverage expanded first; most records still come from the US archive. Local evidence and reported economics remain uneven. Use the library to identify candidates and your own site inputs to assess feasibility.</span></div>',1)
    t=t.replace('Machine-readable public release (JSON)','Individual case catalog (JSON)')
    country_grid='<div class="source-country-grid" aria-label="Full screened library country coverage">'+''.join('<a href="'+pre+'actions/?'+escape(urlencode({'country':c}),quote=True)+'"><span>'+escape(c)+'</span><strong>'+f'{n:,}'+'</strong></a>' for c,n in sorted(cc.items(),key=lambda x:(x[0] not in APAC,x[0])))+'</div>'
    t=re.sub(r'<p>United States: [^<]+Geographic coverage does not make the library globally representative\.</p>', '<p>Full screened library: '+f'{sum(cc.values()):,}'+' records across '+str(len(cc))+' markets. The US archive is the majority; counts are measures, packages or alternatives, not unique factories or a representative sample.</p>'+country_grid,t,count=1)
    section='<section class="panel" id="regional-coverage"><p class="kicker">Regional acquisition · APAC expansion</p><h2>Coverage gaps and acquisition decisions</h2><p>These sources support industrial case discovery, not a representative sample. Costs remain blank when not reported for an individual action. Review the decisions below to see where coverage and reuse rights are still limited.</p>'
    if reg.get('coverageReview'):
        section+='<details><summary>Collection notes and remaining gaps</summary><ul>'
        for z in reg['coverageReview']:
            u=z.get('url') or '';ref='<a href="'+escape(u,quote=True)+'" rel="noopener noreferrer">Source ↗</a>' if urlsplit(u).scheme=='https' else ''
            section+='<li><b>'+escape(z.get('country',''))+'</b> · '+escape(z.get('status',''))+'. '+escape(z.get('note',''))+' '+ref+'</li>'
        section+='</ul></details>'
    if reg.get('release61') and not reg.get('release62'):
        audit=reg['release61'];section+='<h3>Latest acquisition</h3><p>'+f"{audit['addedCases']:,} new action or package records; {audit['addedSources']:,} added source registrations. "+escape(' · '.join(k+': '+str(v) for k,v in sorted(audit['addedCountries'].items())))+'. Counts are net new records, not necessarily distinct plants. See the release ZIP for acquisition manifest, method and original citations.</p>'
    if reg.get('release62'):
        a=reg['release62'];section+='<h3>China provincial acquisition</h3><p>See all 31 reviewed jurisdictions, source dispositions and accepted records in the province audit below. Records are not distinct plants; source-only cases remain separate from verified outcomes.</p>'
    a9=json.loads((Path(__file__).parent/'data/acquisition9.json').read_text())
    section+='<h3>Latest acquisition and classification audit</h3><p>'+str(len(a9['cases']))+' additional source-attributed site records; '+str(len(a9['sources']))+' new source registrations. New source-specific locators, English summaries and licenses are included in the public catalog. Source-only references below are not counted as reusable records.</p><ul>'+''.join('<li><b>'+escape(z['country'])+'</b> · '+escape(z['status'])+'. '+escape(z['note'])+' <a href="'+escape(z['url'],quote=True)+'">Original source ↗</a></li>' for z in a9['coverageReview'])+'</ul><h3>Engineering classification</h3><p>System and equipment tags are multi-valued and mapped from the action title and source labels; industry refers to the reported site, not assumed applicability. Quantified resource carriers follow reported streams; coal-equivalent and crude-oil-equivalent are accounting units, not a fuel type. Payback bins use non-overlapping bounds; incomplete, package-level and range-only records remain identifiable.</p><p>References: <a href="https://betterbuildingssolutioncenter.energy.gov/better-plants/process-cooling-and-hvac">US DOE cooling and HVAC taxonomy</a> · <a href="https://www.energy.gov/cmei/ito/measur">DOE MEASUR equipment tools</a>.</p>'
    section+='</section>';section+=province_panel(dict(reg,cases=cat['cases']),pre) if reg.get('provinceReview') else '';t=t.replace('<h2>Source register (featured edition)</h2>',section+'<h2 id="source-register">Source register</h2>');t=t.replace('<main class="shell main narrow" id="main">','<main class="shell main source-page" id="main"><nav class="source-jumps" aria-label="Sources page sections"><a href="#coverage-method">Coverage</a><a href="#interpretation">Evidence &amp; methods</a><a href="#regional-coverage">Country review</a><a href="#source-register">Source register</a><a href="#reuse">Reuse &amp; licensing</a></nav>');t=t.replace('<h2>What this release covers</h2>','<h2 id="coverage-method">What this release covers</h2>').replace('<h2>How to interpret the numbers</h2>','<h2 id="interpretation">How to interpret the numbers</h2>').replace('<h2>Reuse this snapshot</h2>','<h2 id="reuse">Reuse this snapshot</h2>');p.write_text(t)
    for p in D.rglob('*.html'):
        t=p.read_text()
        # Rewrite only primary navigation. Preserve detail URLs, canonical tags,
        # practice-gallery return state, archive links and existing bookmarks.
        nstart=t.index('<nav aria-label="Primary">');nend=t.index('</nav>',nstart)+6
        v=p.relative_to(D).as_posix();match='workspace/' if v.startswith('workspace/') else 'sources/' if v.startswith('sources/') else None if v=='index.html' else 'actions/'
        nav='<nav aria-label="Primary">'+''.join('<a '+('aria-current="page" ' if match==k else '')+'href="'+pre+k+'">'+label+'</a>' for k,label in [('actions/','Action library'),('workspace/','Planning studio'),('sources/','Sources & data')])+'</nav>'
        p.write_text(t[:nstart]+nav+t[nend:])
