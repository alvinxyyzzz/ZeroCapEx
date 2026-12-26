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
    ap=sum(n for c,n in cc.items() if c in APAC)
    links=[('Asia Pacific',ap,'geography','Asia Pacific')]+[(c,cc[c],'country',c) for c in ['Taiwan','Japan','China','Singapore','Vietnam','Thailand','Indonesia','Malaysia','Philippines','South Korea','Hong Kong','Bangladesh','India','Pakistan','Cambodia','Sri Lanka','Australia','New Zealand'] if c in cc]
    rendered=''.join('<a href="?'+escape(urlencode({k:v}),quote=True)+'">'+escape(label)+' <b>'+f'{n:,}'+'</b></a>' for label,n,k,v in links)
    panel='<details class="coverage-desk"><summary>Browse by market <span>APAC-first coverage</span></summary><div class="coverage-body"><div><h2>Start near your factory</h2><p>Counts are records, not distinct plants. A published plan is not a measured result. <a href="'+pre+'sources/#regional-coverage">Coverage by market ↗</a> · <a href="'+pre+'sources/#china-provinces">Mainland China province review ↗</a></p></div><div class="region-jumps">'+rendered+'</div></div></details>'
    title='<div class="explore-heading"><div><p class="kicker">Action library · Published evidence</p><h1 id="explorer-title">Facility cases</h1></div><p>See what a real plant planned, assessed or reported. Switch to field guides for how to screen a measure at your own site.</p></div>'
    t=t[:start]+title+rail('cases')+'<div class="library-research"><b>Phase 1 · Discover &amp; screen</b><span>Find comparable facilities or check the evidence needed to assess suitability.</span><a class="btn light" href="'+pre+'workspace/#discover">Similar case search →</a><a class="btn light" href="'+pre+'workspace/#fit">Action fit check →</a></div>'+panel+t[end:]
    # Browser search covers plant identifiers and original titles; no private contact fields.
    t=t.replace('Search the action library','Search by measure or facility')
    currencies=sorted({(r.get('investment') or {}).get('currency') if isinstance(r.get('investment'),dict) else r.get('currency') for r in cat['cases'] if r.get('investment') is not None}-{None})
    budget='<details class="budget6"><summary>Set a cost ceiling</summary><p class="screen-note">Compare reported implementation investment in one original currency. No conversion; unknown costs are excluded. This custom budget stays in this tab, not the share URL.</p><div class="fields"><label>Currency<select id="budget-currency">'+''.join('<option'+(' selected' if c=='USD' else '')+'>'+escape(c)+'</option>' for c in currencies)+'</select></label><label>Maximum investment<input type="number" id="budget-limit" min="0" step="any" inputmode="decimal" placeholder="e.g. 5000"></label></div></details>'
    t=t.replace('<details id="advanced">',budget+'<details id="advanced">',1)
    t=t.replace('<div class="filter-help">','<p class="screen-note"><b>Implementation signal:</b> conservative title-based tags. Equipment changes take precedence over inspection terms; unclassified records stay visible. This is not a difficulty, safety or savings score.</p><div class="filter-help">',1)
    t=t.replace('Best practice library →','Open field guides →').replace('Featured order','Editorial order · APAC first')
    tray='<section id="lead-tray" class="lead-tray" hidden aria-label="Selected actions"><div><b id="lead-count">Selected cases</b><p>Take up to 50 public references into your shortlist. Site savings and cost inputs start blank.</p></div><button type="button" id="lead-clear" class="btn light">Clear selection</button><button type="button" id="lead-go" class="btn">Open in workspace →</button><span role="status" id="lead-message"></span></section>'
    t=t.replace('<div class="applied"',tray+'<div class="applied"',1)
    p.write_text(t)
    p=D/'practices/index.html';fn(p,'<div class="practice-overview">',rail('guides')+'<div class="practice-overview">')
    t=p.read_text().replace('Evidence-led best practices.','Field guides.').replace('Measure library  /  16 screening briefs','Action library / '+str(len(cat['practices']))+' field guides')
    p.write_text(t)
    cnt=Counter(r['country'] for r in reg.get('cases',[]));m=Counter(r['stage'] for r in reg.get('cases',[]))
    p=D/'sources/index.html';t=p.read_text();section='<section class="panel" id="regional-coverage"><p class="kicker">Regional acquisition · APAC expansion</p><h2>What came from each market?</h2><p>Original regional plans and studies are sources of ideas, not a representative sample. The US archive remains the majority. Costs are deliberately blank when not reported for an individual action.</p><ul>'+''.join('<li>'+escape(k)+': '+f'{v:,}'+' regional records</li>' for k,v in sorted(cnt.items()))+'</ul><p>'+escape(' · '.join(k+': '+str(v) for k,v in sorted(m.items())))+'</p>'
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
    section+='</section>';section+=province_panel(dict(reg,cases=cat['cases']),pre) if reg.get('provinceReview') else '';t=t.replace('<h2>Source register (featured edition)</h2>',section+'<h2>Source register (featured edition)</h2>');p.write_text(t)
    for p in D.rglob('*.html'):
        t=p.read_text()
        # Rewrite only primary navigation. Preserve detail URLs, canonical tags,
        # practice-gallery return state, archive links and existing bookmarks.
        nstart=t.index('<nav aria-label="Primary">');nend=t.index('</nav>',nstart)+6
        v=p.relative_to(D).as_posix();match='workspace/' if v.startswith('workspace/') else 'sources/' if v.startswith('sources/') else None if v=='index.html' else 'actions/'
        nav='<nav aria-label="Primary">'+''.join('<a '+('aria-current="page" ' if match==k else '')+'href="'+pre+k+'">'+label+'</a>' for k,label in [('actions/','Action library'),('workspace/','Planning studio'),('sources/','Sources & data')])+'</nav>'
        p.write_text(t[:nstart]+nav+t[nend:])
