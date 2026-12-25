"""Public decision workspace, without private inputs or source material."""
from html import escape
from urllib.parse import urlencode
import json,re
from decision_discover import markup as discovery
from decision_calc import markup as calculation
from decision_plan import markup as planning
from calc41 import enhance as calc_layout
from plan41 import enhance as plan_layout
def create(pre,root,shell,assets):
    cfg={'base':pre,'casesIndex':pre+assets['search-index.json']['filename'],'extraIndex':pre+assets['extra-search.json']['filename'],'catalogUrl':pre+'catalog.json'}
    steps=[
      ('01','discover','Find similar cases','Compare source evidence'),
      ('02','fit','Screen action fit','Identify evidence gaps'),
      ('03','calculate','Model energy','Use your own site inputs'),
      ('04','finance','Model economics','CAPEX and payback'),
      ('05','plan','Action shortlist','Collect candidate measures'),
      ('06','scenario','Compare scenarios','Review abatement costs')]
    links=''.join(f'<a href="#{k}" class="decision-step dw-step" data-step="{k}"><span class="dw-step-number">{i}</span><span class="dw-step-copy"><strong>{t}</strong><small>{d}</small></span><span class="dw-step-status" data-state="{k}">Optional</span></a>' for i,k,t,d in steps)
    options=''.join(f'<option value="{k}">{i} · {t}</option>' for i,k,t,d in steps)
    intro='<div class="dw-title-row"><div><p class="kicker dw-eyebrow">ZERO CAPEX · DECISION WORKSPACE <span>PUBLIC BETA</span></p><h1 id="dw-title">Plan with evidence.</h1><p>Choose a task. Find comparable industrial actions, model your own assumptions, or review a shortlist. Start anywhere; these are screening scenarios, not verified site savings.</p></div><a class="btn light dw-library-link" href="'+pre+'?library=full#main">Browse action library →</a></div>'
    snapshot='<div class="dw-snapshot" aria-label="Current scenario draft"><p class="dw-snap-label">Current measure scenario</p><div class="dw-snap-grid"><div><small>Electricity reduction</small><b id="dw-snap-energy">Not established</b></div><div><small>Emissions reduction</small><b id="dw-snap-carbon">Not established</b></div><div><small>Simple payback</small><b id="dw-snap-pay">Not established</b></div></div><div class="dw-snap-plan"><span>Action shortlist</span><b id="dw-snap-plan">Not loaded</b></div><p id="dw-save-status" class="dw-snap-note">Only explicit device-local save persists a draft.</p></div>'
    notice='<details class="dw-safety"><summary>Safety, evidence and privacy</summary><p>Historical cases are evidence leads, not savings predictions. Calculations use your own inputs, not independently verified engineering assessments. Obtain qualified site review before implementation. Avoid confidential identifiers. Unsaved drafts disappear if you reload or leave this page. Select Save on this device to persist the action shortlist; calculator inputs are not saved automatically. Nothing is uploaded.</p><a href="'+pre+'sources/?v=4.1.1">Read source methods and licensing →</a></details>'
    rail='<aside class="dw-rail" aria-label="Decision workspace tools"><div class="dw-rail-brand"><span class="dw-rail-icon" aria-hidden="true">◫</span><div><b>Your workspace</b><small>Six optional tasks</small></div></div><nav class="dw-steps" aria-label="Decision workspace steps">'+links+'</nav><div class="dw-rail-bottom">'+snapshot+notice+'</div></aside>'
    mobile='<div class="dw-mobile-nav" hidden><label for="dw-task-select">Current task</label><select id="dw-task-select" aria-label="Choose workspace task">'+options+'</select></div>'
    taskbar='<div class="dw-taskbar" hidden aria-label="Current workspace task"><div><span class="dw-task-index" id="dw-task-index">01 / 06</span><span id="dw-task-name">Find similar cases</span></div><span class="dw-active-state" id="dw-task-state">Not started</span></div>'
    footer='<div class="dw-next" hidden aria-label="Workspace navigation"><a id="dw-prev" href="#discover" class="btn light">Previous task</a><a id="dw-next" href="#fit" class="btn">Next · Screen action fit →</a></div><p class="dw-bottom-note">You can switch tasks at any time. Draft fields survive task switching, not reload or leaving the page. <a href="'+pre+'sources/?v=4.1.1">Evidence and limitations</a></p>'
    body='<div class="dw-page">'+intro+mobile+'<div class="dw-frame">'+rail+'<div class="dw-work-area" id="dw-work-area">'+taskbar+'<div id="dw-feedback" role="status" class="dw-feedback" hidden></div><div class="dw-body">'+discovery(pre)+calc_layout(calculation(pre))+plan_layout(planning(pre))+'</div>'+footer+'</div></div></div>'
    # Fail closed: no native network form submission even if the scripts
    # fail to load. Each individual module enables its own controls only
    # after attaching its required event handlers.
    body=re.sub(r'<form\b([^>]*)>',r'<form method="dialog"\1><fieldset class="zc-inert" data-zc-gate disabled>',body)
    body=body.replace('</form>','</fieldset></form>')
    body='<noscript><p class="dw-notice">Interactive decision forms are disabled until JavaScript is available. No entries can be submitted without it.</p></noscript>'+body
    p=shell('Decision Workspace','Free public beta for industrial energy scenario screening and planning.','workspace/',body)
    p=p.replace('<main class="shell main narrow" id="main">','<main class="shell main decision-main" id="main">',1)
    p=p.replace('aria-current="page" href="'+pre+'?v=4.1.1#main"','href="'+pre+'?v=4.1.1#main"').replace('href="'+pre+'workspace/"','aria-current="page" href="'+pre+'workspace/"',1)
    return p.replace('</body>','<script>window.ZCDecision='+json.dumps(cfg,separators=(',',':'))+'</script>'+''.join('<script defer src="'+pre+name+'"></script>' for name in ('decision-plan.js','decision-calc.js','decision-discover.js','plan41.js','decision-nav.js'))+'</body>')
def bridge(dist,pre,featured):
    for r in featured:
        p=dist/'cases'/r['slug']/'index.html';s=p.read_text()
        url=pre+'workspace/?'+urlencode({'v':'4.1.1','system':r.get('system') or '', 'country':r.get('country') or '', 'reference':r['id']})+'#discover'
        box='<aside class="evidence-bridge"><div><span class="kicker">Decision workspace · Beta</span><h2>Turn a case into a research lead</h2><p>Compare similar assessments. Bring your own facility inputs; check site-specific applicability.</p></div><a class="btn light" href="'+escape(url,quote=True)+'">Compare similar cases →</a></aside>'
        s=s.replace('<h2 style="margin-top:23px">Reported economics &amp; resources</h2>',box+'<h2 style="margin-top:23px">Reported economics &amp; resources</h2>',1);p.write_text(s)
    for p in (dist/'practices').glob('*/index.html'):
        s=p.read_text();url=pre+'workspace/?'+urlencode({'v':'4.1.1','practice':p.parent.name})+'#fit'
        if '<nav class="practice-contents"' in s:
            box='<aside class="evidence-bridge"><div><span class="kicker">Decision workspace · Beta</span><h2>Check your facility context</h2><p>Identify missing evidence and review requirements.</p></div><a class="btn light" href="'+escape(url,quote=True)+'">Check applicability →</a></aside>'
            p.write_text(s.replace('<nav class="practice-contents"',box+'<nav class="practice-contents"',1))

