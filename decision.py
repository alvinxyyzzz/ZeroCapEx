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
    steps=[
      ('R1','discover','Find similar cases','Library research'),
      ('R2','fit','Screen action fit','Library field guides'),
      ('01A','calculate','Energy & carbon','Calculator Hub'),
      ('01B','finance','Economics & OPEX','Calculator Hub'),
      ('00','plan','Action Plan Manager','Shared measures & assumptions'),
      ('02','scenario','MACC','Investment efficiency & budget'),
      ('03','roadmap','Roadmap & scenarios','Growth, timing & renewable electricity')]
    def step_link(item):
        i,k,t,d=item
        return f'<a href="#{k}" class="decision-step dw-step" data-step="{k}"><span class="dw-step-number">{i}</span><span class="dw-step-copy"><strong>{t}</strong><small>{d}</small></span><span class="dw-step-status" data-state="{k}">Optional</span></a>'
    order=[4,2,3,5,6,0,1]
    links='<p class="studio-group-label">SHARED ACTION PLAN</p>'+step_link(steps[4])+'<p class="studio-group-label">PHASE 2 / CORE TOOLS</p>'+''.join(step_link(steps[i]) for i in [2,3,5,6])+'<p class="studio-group-label">PHASE 1 / RESEARCH SUPPORT</p>'+''.join(step_link(steps[i]) for i in [0,1])
    options='<optgroup label="Shared actions">'+f'<option value="plan">00 · Action Plan Manager</option></optgroup><optgroup label="Phase 2 / Core tools">'+''.join(f'<option value="{k}">{i} · {t}</option>' for i,k,t,d in [steps[j] for j in [2,3,5,6]])+'</optgroup><optgroup label="Phase 1 / Research support">'+''.join(f'<option value="{k}">{i} · {t}</option>' for i,k,t,d in steps[:2])+'</optgroup>'
    intro='<div class="dw-title-row"><div><p class="kicker dw-eyebrow"><b id="dw-phase-label">ZERO CAPEX · PHASE 2</b> <span>PUBLIC BETA</span></p><h1 id="dw-title">Decarbonization Planning Studio.</h1><p id="dw-phase-description">One action plan, three connected tools. Quantify measures, prioritize investment, and design a defensible pathway with your own facility assumptions. Published cases are evidence leads, not verified site savings.</p></div><a class="btn light dw-library-link" href="'+pre+'actions/?library=full">Phase 1 · Action Library →</a></div>'
    snapshot='<div class="dw-snapshot" aria-label="Current scenario draft"><p class="dw-snap-label">Current measure scenario</p><div class="dw-snap-grid"><div><small>Electricity reduction</small><b id="dw-snap-energy">Not established</b></div><div><small>Emissions reduction</small><b id="dw-snap-carbon">Not established</b></div><div><small>Simple payback</small><b id="dw-snap-pay">Not established</b></div></div><div class="dw-snap-plan"><span>Action shortlist</span><b id="dw-snap-plan">Not loaded</b></div><p id="dw-save-status" class="dw-snap-note">Only explicit device-local save persists a draft.</p></div>'
    notice='<details class="dw-safety"><summary>Safety, evidence and privacy</summary><p>Historical cases are evidence leads, not savings predictions. Calculations use your own inputs, not independently verified engineering assessments. Obtain qualified site review before implementation. Avoid confidential identifiers. Unsaved drafts disappear if you reload or leave this page. Select Save on this device to persist the action shortlist; calculator inputs are not saved automatically. Nothing is uploaded.</p><a href="'+pre+'sources/">Read source methods and licensing →</a></details>'
    rail='<aside class="dw-rail" aria-label="Decision workspace tools"><div class="dw-rail-brand"><span class="dw-rail-icon" aria-hidden="true">◫</span><div><b>Your workspace</b><small>One shared plan · three core tools</small></div></div><nav class="dw-steps" aria-label="Decision workspace steps">'+links+'</nav><div class="dw-rail-bottom">'+snapshot+notice+'</div></aside>'
    mobile='<div class="dw-mobile-nav" hidden><label for="dw-task-select">Current task</label><select id="dw-task-select" aria-label="Choose workspace task">'+options+'</select></div>'
    taskbar='<div class="dw-taskbar" hidden aria-label="Current workspace task"><div><span class="dw-task-index" id="dw-task-index">00 / PLAN</span><span id="dw-task-name">Action Plan Manager</span></div><span class="dw-active-state" id="dw-task-state">Not started</span></div>'
    footer='<div class="dw-next" hidden aria-label="Workspace navigation"><a id="dw-prev" href="#discover" class="btn light">Previous task</a><a id="dw-next" href="#fit" class="btn">Next · Screen action fit →</a></div><p class="dw-bottom-note">You can switch tasks at any time. Draft fields survive task switching, not reload or leaving the page. <a href="'+pre+'sources/">Evidence and limitations</a></p>'
    body='<div class="dw-page">'+intro+mobile+'<div class="dw-frame">'+rail+'<div class="dw-work-area" id="dw-work-area">'+taskbar+'<div id="dw-feedback" role="status" class="dw-feedback" hidden></div><div class="dw-body">'+discovery(pre)+calc_layout(calculation(pre))+plan_layout(planning(pre))+roadmap()+'</div>'+footer+'</div></div></div>'
    # Fail closed: no native network form submission even if the scripts
    # fail to load. Each individual module enables its own controls only
    # after attaching its required event handlers.
    body=re.sub(r'<form\b([^>]*)>',r'<form method="dialog"\1><fieldset class="zc-inert" data-zc-gate disabled>',body)
    body=body.replace('</form>','</fieldset></form>')
    body='<noscript><p class="dw-notice">Interactive decision forms are disabled until JavaScript is available. No entries can be submitted without it.</p></noscript>'+body
    p=shell('Decarbonization Planning Studio','Free public beta for industrial energy scenario screening and planning.','workspace/',body)
    p=p.replace('<main class="shell main narrow" id="main">','<main class="shell main decision-main" id="main">',1)
    p=p.replace('aria-current="page" href="'+pre+'#main"','href="'+pre+'#main"').replace('href="'+pre+'workspace/"','aria-current="page" href="'+pre+'workspace/"',1)
    return p.replace('</body>','<script>window.ZCDecision='+json.dumps(cfg,separators=(',',':'))+'</script>'+''.join('<script defer src="'+pre+name+'"></script>' for name in ('decision-plan.js','decision-calc.js','decision-discover.js','plan41.js','roadmap6.js','decision-nav.js'))+'</body>')
def bridge(dist,pre,featured):
    for r in featured:
        p=dist/'cases'/r['slug']/'index.html';s=p.read_text()
        url=pre+'workspace/?'+urlencode({'system':r.get('system') or '', 'country':r.get('country') or '', 'reference':r['id']})+'#discover'
        road=pre+'workspace/?'+urlencode({'reference':r['id']})+'#roadmap'
        box='<aside class="evidence-bridge"><div><span class="kicker">Decision workspace · Beta</span><h2>Turn a case into a research lead</h2><p>Compare similar assessments. Bring your own facility inputs; check site-specific applicability.</p></div><a class="btn light" href="'+escape(url,quote=True)+'">Compare similar cases →</a><a class="btn" href="'+escape(road,quote=True)+'">Use this case in a roadmap →</a></aside>'
        s=s.replace('<h2 style="margin-top:23px">Reported economics &amp; resources</h2>',box+'<h2 style="margin-top:23px">Reported economics &amp; resources</h2>',1);p.write_text(s)
    for p in (dist/'practices').glob('*/index.html'):
        s=p.read_text();url=pre+'workspace/?'+urlencode({'practice':p.parent.name})+'#fit'
        if '<nav class="practice-contents"' in s:
            box='<aside class="evidence-bridge"><div><span class="kicker">Decision workspace · Beta</span><h2>Check your facility context</h2><p>Identify missing evidence and review requirements.</p></div><a class="btn light" href="'+escape(url,quote=True)+'">Check applicability →</a></aside>'
            p.write_text(s.replace('<nav class="practice-contents"',box+'<nav class="practice-contents"',1))

