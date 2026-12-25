"""Public decision workspace, without private inputs or source material."""
from html import escape
from urllib.parse import urlencode
import json,re
from decision_discover import markup as discovery
from decision_calc import markup as calculation
from decision_plan import markup as planning
def create(pre,root,shell,assets):
    cfg={'base':pre,'casesIndex':pre+assets['search-index.json']['filename'],'extraIndex':pre+assets['extra-search.json']['filename'],'catalogUrl':pre+'catalog.json'}
    steps=[('01','discover','Find similar cases','Compare source records'),('02','fit','Screen actions','Identify evidence gaps'),('03','calculate','Model energy','Calculate your own scenario'),('04','finance','Model economics','CAPEX and payback'),('05','plan','Action plan','Build a shortlist'),('06','scenario','Compare scenarios','Cost of carbon abatement')]
    jumps=''.join(f'<a href="#{k}" class="decision-step"><span>{i}</span><strong>{t}</strong><small>{d}</small></a>' for i,k,t,d in steps)
    body='<div class="dw-page"><section class="dw-hero" aria-labelledby="dw-title"><div class="dw-copy"><p class="dw-eyebrow">ZeroCapEx / Product phase 02</p><h1 id="dw-title">Make evidence actionable.</h1><p>Go from industrial energy case research to a defensible facility-level shortlist. Compare evidence, screen applicability, model economics and build a scenario using your own inputs.</p><div class="dw-actions"><a class="btn dw-primary" href="#discover">Find similar cases ↓</a><a class="btn light" href="#plan">Resume action plan →</a></div></div><div class="dw-graphic" aria-hidden="true"><i></i><b>EVIDENCE<br>→ DECISION</b><small>Scope · cost · carbon</small></div></section><aside class="dw-notice"><b>Screening and planning beta</b><p>Historical cases are evidence leads, not savings predictions. Calculations are user-supplied scenarios, not independently verified engineering assessments. Obtain qualified site review before implementation. Avoid confidential notes. Drafts stay in the tab; explicit device-local save is available. Nothing is uploaded.</p></aside><nav class="dw-steps" aria-label="Decision workspace steps">'+jumps+'</nav><div class="dw-body">'+discovery(pre)+calculation(pre)+planning(pre)+'</div><aside class="evidence-bridge"><b>Keep evidence and assumptions distinct.</b><a href="'+pre+'sources/?v=4.0.1" class="btn light">Data, methods and licensing →</a></aside></div>'
    # Fail closed: no native network form submission even if the scripts
    # fail to load. Each individual module enables its own controls only
    # after attaching its required event handlers.
    body=re.sub(r'<form\b([^>]*)>',r'<form method="dialog"\1><fieldset class="zc-inert" data-zc-gate disabled>',body)
    body=body.replace('</form>','</fieldset></form>')
    body='<noscript><p class="dw-notice">Interactive decision forms are disabled until JavaScript is available. No entries can be submitted without it.</p></noscript>'+body
    p=shell('Decision Workspace','Free public beta for industrial energy scenario screening and planning.','workspace/',body)
    p=p.replace('<main class="shell main narrow" id="main">','<main class="shell main decision-main" id="main">',1)
    p=p.replace('aria-current="page" href="'+pre+'?v=4.0.1#main"','href="'+pre+'?v=4.0.1#main"').replace('href="'+pre+'workspace/"','aria-current="page" href="'+pre+'workspace/"',1)
    return p.replace('</body>','<script>window.ZCDecision='+json.dumps(cfg,separators=(',',':'))+'</script>'+''.join('<script defer src="'+pre+name+'"></script>' for name in ('decision-plan.js','decision-calc.js','decision-discover.js','decision-nav.js'))+'</body>')
def bridge(dist,pre,featured):
    for r in featured:
        p=dist/'cases'/r['slug']/'index.html';s=p.read_text()
        url=pre+'workspace/?'+urlencode({'v':'4.0.1','system':r.get('system') or '', 'country':r.get('country') or '', 'reference':r['id']})+'#discover'
        box='<aside class="evidence-bridge"><div><span class="kicker">Decision workspace · Beta</span><h2>Turn a case into a research lead</h2><p>Compare similar assessments. Bring your own facility inputs; check site-specific applicability.</p></div><a class="btn light" href="'+escape(url,quote=True)+'">Compare similar cases →</a></aside>'
        s=s.replace('<h2 style="margin-top:23px">Reported economics &amp; resources</h2>',box+'<h2 style="margin-top:23px">Reported economics &amp; resources</h2>',1);p.write_text(s)
    for p in (dist/'practices').glob('*/index.html'):
        s=p.read_text();url=pre+'workspace/?'+urlencode({'v':'4.0.1','practice':p.parent.name})+'#fit'
        if '<nav class="practice-contents"' in s:
            box='<aside class="evidence-bridge"><div><span class="kicker">Decision workspace · Beta</span><h2>Check your facility context</h2><p>Identify missing evidence and review requirements.</p></div><a class="btn light" href="'+escape(url,quote=True)+'">Check applicability →</a></aside>'
            p.write_text(s.replace('<nav class="practice-contents"',box+'<nav class="practice-contents"',1))

