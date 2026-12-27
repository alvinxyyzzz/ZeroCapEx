"""Public decision workspace, without private inputs or source material."""
from html import escape
from urllib.parse import urlencode
import json,re
from decision_discover import markup as discovery
from decision_calc import markup as calculation
from decision_plan import markup as planning
from calc41 import enhance as calc_layout
from plan41 import enhance as plan_layout
from roadmap6 import markup as roadmap
def create(pre,root,shell,assets):
    cfg={'base':pre,'casesIndex':pre+assets['search-index.json']['filename'],'extraIndex':pre+assets['extra-search.json']['filename'],'catalogUrl':pre+'catalog.json'}
    tools=[('01','plan','Action Plan','Build & edit your portfolio'),('02','calculate','Calculators','Energy, carbon & economics'),('03','scenario','MACC','Investment & abatement cost'),('04','roadmap','Roadmap','Scenarios, timing & renewables')]
    links=''.join(f'<a href="#{k}" class="decision-step dw-step" data-step="{k}"><span class="dw-step-number">{i}</span><span class="dw-step-copy"><strong>{t}</strong><small>{d}</small></span><span class="dw-step-status" data-state="{k}"></span></a>' for i,k,t,d in tools)
    options=''.join(f'<option value="{k}">{i} · {t}</option>' for i,k,t,d in tools)
    intro='<div class="dw-title-row"><div><p class="kicker dw-eyebrow"><b id="dw-phase-label">PLANNING STUDIO</b> <span>PUBLIC BETA</span></p><h1 id="dw-title">Decarbonization planning.</h1><p id="dw-phase-description">Build a portfolio, calculate savings, compare investments and model your pathway. All tools use the same action plan and your own facility assumptions.</p></div><a class="btn light dw-library-link" href="'+pre+'actions/">Browse Action Library →</a></div>'
    snapshot='<div class="dw-snapshot" aria-label="Shared action portfolio"><p class="dw-snap-label">Shared action plan</p><div class="dw-snap-plan"><span>Actions in plan</span><b id="dw-snap-plan">Not loaded</b></div><p id="dw-save-status" class="dw-snap-note">Working copy in this tab. Save on this device for later.</p></div>'
    notice='<details class="dw-safety"><summary>Safety, evidence and privacy</summary><p>Historical cases are evidence leads, not savings predictions. Calculations use your own inputs, not independently verified engineering assessments. Obtain qualified site review before implementation. Avoid confidential identifiers. Committed actions and roadmap assumptions stay in this browser tab while you browse. Use Save on this device to retain them beyond the tab. Uncommitted calculator and editor fields may reset. Nothing is uploaded.</p><a href="'+pre+'sources/">Read source methods and licensing →</a></details>'
    rail='<aside class="dw-rail" aria-label="Decision workspace tools"><div class="dw-rail-brand"><span class="dw-rail-icon" aria-hidden="true">◫</span><div><b>Your workspace</b><small>Choose a tool</small></div></div><nav class="dw-steps" aria-label="Decision workspace steps">'+links+'</nav><div class="dw-rail-bottom">'+snapshot+notice+'</div></aside>'
    mobile='<div class="dw-mobile-nav" hidden><label for="dw-task-select">Current task</label><select id="dw-task-select" aria-label="Choose workspace task">'+options+'</select></div>'
    taskbar='<div class="dw-taskbar" hidden aria-label="Current workspace task"><div><span class="dw-task-index" id="dw-task-index">01 / PLAN</span><span id="dw-task-name">Action Plan</span></div><span class="dw-active-state" id="dw-task-state">Not started</span></div>'
    footer='<p class="dw-bottom-note">You can switch tasks at any time. Your committed action plan and roadmap stay in this tab while you browse. Save on this device to keep them longer. <a href="'+pre+'sources/">Evidence and limitations</a></p>'
    subnav='<nav class="studio-subnav" id="calculator-tabs" aria-label="Calculator categories" hidden><a href="#calculate">Energy &amp; carbon</a><a href="#finance">Economics &amp; OPEX</a></nav><nav class="studio-subnav" id="research-tabs" aria-label="Library research tools" hidden><a href="#fit">Applicability</a><a href="#plan">Action Plan →</a><a href="#calculate">Calculators →</a><a href="'+pre+'actions/">Back to Action Library ↗</a></nav>'
    example='<aside class="zc94-example" id="zc94-example" aria-label="Worked example" hidden><p id="zc94-hint"></p><a id="zc94-open" href="?example=factory#plan" target="_blank" rel="noopener noreferrer">Open worked example ↗</a><button type="button" id="zc94-jump" hidden>View chart ↓</button></aside>'
    body='<div class="dw-page">'+intro+mobile+'<div class="dw-frame">'+rail+'<div class="dw-work-area" id="dw-work-area">'+taskbar+subnav+example+'<div id="dw-feedback" role="status" class="dw-feedback" hidden></div><div class="dw-body">'+discovery(pre)+calc_layout(calculation(pre))+plan_layout(planning(pre))+roadmap()+'</div>'+footer+'</div></div></div>'
    # Fail closed: no native network form submission even if the scripts
    # fail to load. Each individual module enables its own controls only
    # after attaching its required event handlers.
    body=re.sub(r'<form\b([^>]*)>',r'<form method="dialog"\1><fieldset class="zc-inert" data-zc-gate disabled>',body)
    body=body.replace('</form>','</fieldset></form>')
    body=re.sub(r'<section\b[^>]*\bid="(?:discover|fit|calculate|finance|scenario|roadmap)"[^>]*>',lambda m:m.group(0)[:-1]+' hidden>',body)
    body='<noscript><p class="dw-notice">Interactive decision forms are disabled until JavaScript is available. No entries can be submitted without it.</p></noscript>'+body
    p=shell('Decarbonization Planning Studio','Free public beta for industrial energy scenario screening and planning.','workspace/',body)
    p=p.replace('<main class="shell main narrow" id="main">','<main class="shell main decision-main" id="main">',1)
    p=p.replace('aria-current="page" href="'+pre+'#main"','href="'+pre+'#main"').replace('href="'+pre+'workspace/"','aria-current="page" href="'+pre+'workspace/"',1)
    return p.replace('</body>','<script>window.ZCDecision='+json.dumps(cfg,separators=(',',':'))+'</script>'+''.join('<script defer src="'+pre+name+'"></script>' for name in ('studio-example.js','studio-charts.js','decision-plan.js','decision-calc.js','decision-discover.js','plan41.js','roadmap-actions.js','roadmap6.js','decision-nav.js'))+'</body>')
def related_url(pre,r):
    tags=[x for x in (r.get('equipmentTags') or []) if x!='Equipment not specified']
    systems=[x for x in (r.get('systemFamilies') or []) if x!='Other / multi-system']
    q={}
    if systems:q['systemFamily']=systems[0]
    if tags:q['equipmentTag']=tags[0]
    if not q and r.get('system'):q['q']=r['system']
    return pre+'actions/'+('?' + urlencode(q) if q else '')

def bridge(dist,pre,featured):
    for r in featured:
        p=dist/'cases'/r['slug']/'index.html';s=p.read_text()
        related=related_url(pre,r)
        plan=pre+'workspace/?'+urlencode({'reference':r['id']})+'#plan'
        box='<aside class="evidence-bridge"><div><span class="kicker">Your next decision</span><h2>Assess this measure at your facility</h2><p>Add its public reference to your plan, then enter your own site costs and savings. Original values remain evidence, never predictions.</p></div><a class="btn" href="'+escape(plan,quote=True)+'">Add to Action Plan →</a><a class="btn light" href="'+escape(related,quote=True)+'">Find related actions →</a></aside>'
        s=s.replace('<h2 style="margin-top:23px">Reported economics &amp; resources</h2>',box+'<h2 style="margin-top:23px">Reported economics &amp; resources</h2>',1);p.write_text(s)
    for p in (dist/'practices').glob('*/index.html'):
        s=p.read_text();url=pre+'workspace/?'+urlencode({'practice':p.parent.name})+'#fit'
        if p.parent.name in ('air-leaks','lighting') and '<nav class="practice-contents"' in s:
            box='<aside class="evidence-bridge"><div><span class="kicker">Screen this practice</span><h2>Check your facility context</h2><p>Identify missing evidence and review requirements.</p></div><a class="btn light" href="'+escape(url,quote=True)+'">Check my facility →</a></aside>'
            p.write_text(s.replace('<nav class="practice-contents"',box+'<nav class="practice-contents"',1))

