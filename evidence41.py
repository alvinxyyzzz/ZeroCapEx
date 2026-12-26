"""Evidence-first UI enhancements. Run after v4 practice_ui and decision.bridge."""
import re,json
from pathlib import Path
from html import escape
from urllib.parse import urlencode
from decision import related_url

def esc(s):return escape(str(s),quote=True)

def enhance(dist,pre):
    dist=Path(dist)
    # Home: clear meaning of the selected scope and filters; leave DOM controls
    # and IDs unchanged so keyboard UX, restore, live filters and URL deep links
    # keep their established behavior.
    homepage=dist/'index.html'
    text=homepage.read_text()
    text=text.replace('<aside class="filter-panel" aria-label="Search filters">','<aside class="filter-panel evidence-filter" aria-label="Search filters">',1)
    text=text.replace('<div class="panelhead"><h2>Filters</h2>','<div class="panelhead"><h2>Filters</h2>',1)
    text=text.replace('</div><div class="fields primary-fields">','</div><p class="filter-intro">Narrow records using reported site and equipment details.</p><div class="fields primary-fields">',1)
    text=text.replace('<select id="cap" name="cap">','<select id="cap" name="cap" aria-describedby="investment-filter-note">',1)
    text=text.replace('</select></label></div><details id="advanced">','</select></label></div><p class="filter-note" id="investment-filter-note"><b>Cost context:</b> No equipment capital does not mean zero total cost. USD bands compare reported nominal amounts; missing costs remain unknown.</p><details id="advanced">',1)
    text=text.replace('<summary>Advanced filters</summary>','<summary>Additional evidence filters</summary>',1)
    text=text.replace('<div class="result-head">','<div class="result-head evidence-results-head">',1)
    text=text.replace('<span>Action &amp; evidence</span><span>Energy / year</span><span>Financials &amp; payback</span>','<span>Assessment &amp; evidence</span><span>Reported resources / year</span><span>Reported economics</span>',1)
    text=text.replace('<p class="result-caution">','<p class="result-caution evidence-caution">',1)
    homepage.write_text(text)

    # Case detail. Preserve all six metrics and underlying source text; use
    # description-list semantics and separate original evidence from next steps.
    cat=json.loads((dist/'catalog.json').read_text())
    for row in cat['cases']:
        p=dist/'cases'/row['slug']/'index.html'
        text=p.read_text()
        text=text.replace('<main class="shell main narrow" id="main">','<main class="shell main narrow case-main" id="main">',1)
        match=re.search(r'<aside class="evidence-bridge">.*?</aside>',text,re.S)
        if not match:raise ValueError('Expected case CTA: '+str(p))
        bridge=match.group()
        text=text[:match.start()]+text[match.end():]
        title='<h2 style="margin-top:23px">Reported economics &amp; resources</h2>'
        nav='<nav class="case-jumps practice-contents" aria-label="Case sections"><a href="#reported">Reported values</a><a href="#next-steps">Next step</a><a href="#read-evidence">Evidence &amp; limitations</a><a href="#source-record">Original source</a></nav>'
        text=text.replace(title,nav+'<section class="case-reported" id="reported" aria-labelledby="reported-values-heading"><div class="case-section-header"><div><span class="kicker">01 / Original assessment</span><h2 id="reported-values-heading">Reported economics &amp; resources</h2></div><span class="evidence-descriptor">Source values</span></div>',1)
        text=text.replace('<p class="result-caution">','<p class="result-caution evidence-caution">',1)
        old=re.search(r'<div class="values">(.*?)</div>((?:<p class="small-note">.*?</p>)*)<section class="panel evidence">',text,re.S)
        if not old:raise ValueError('Expected six reported values: '+str(p))
        metrics=re.findall(r'<div class="metric"><small>(.*?)</small><b>(.*?)</b>(.*?)</div>',old.group(1),re.S)
        if len(metrics)!=6:raise ValueError('Unexpected metric count: '+str(p))
        grid='<dl class="values case-values">'+''.join('<div class="metric"><dt>'+k+'</dt><dd><b>'+v+'</b>'+support+'</dd></div>' for k,v,support in metrics)+'</dl>'+old.group(2)+'</section><section class="case-next" id="next-steps" aria-label="Use the evidence">'+bridge+'</section><section class="panel evidence case-evidence" id="read-evidence">'
        text=text[:old.start()]+grid+text[old.end():]
        text=text.replace('<section class="panel source-panel">','<section class="panel source-panel case-source" id="source-record">',1)
        text=text.replace('<h2>Read the evidence</h2>','<span class="kicker">02 / Interpret carefully</span><h2>Read the evidence</h2>',1)
        text=text.replace('<h2>Trace this record</h2>','<span class="kicker">03 / Provenance</span><h2>Trace this record</h2>',1)
        text=text.replace('<section class="panel"><h2>Related practice briefs</h2>','<section class="panel case-related"><h2>Related practice briefs</h2>',1)
        p.write_text(text)

    # Best practice detail: explicit evidence gates, related-case layout and
    # decision tools grouped together after the original screening guidance.
    for p in (dist/'practices').glob('*/index.html'):
        text=p.read_text()
        old=re.search(r'<section class="panel practice-screening" id="screening"><h2>When to investigate</h2><p>(.*?)</p><h3>Owner and minimum evidence</h3><p>(.*?)</p><h3>Limits before acting</h3><p>(.*?)</p></section>',text,re.S)
        if not old:raise ValueError('Expected practice-screening sections: '+str(p))
        body='<section class="panel practice-screening practice-gates" id="screening" aria-label="Screening guide"><div class="practice-gate"><span class="gate-number" aria-hidden="true">01</span><div><h2>When to investigate</h2><p>'+old.group(1)+'</p></div></div><div class="practice-gate"><span class="gate-number" aria-hidden="true">02</span><div><h3>Owner and minimum evidence</h3><p>'+old.group(2)+'</p></div></div><div class="practice-gate practice-limits"><span class="gate-number" aria-hidden="true">03</span><div><h3>Limits before acting</h3><p>'+old.group(3)+'</p></div></div></section>'
        text=text[:old.start()]+body+text[old.end():]
        bridge=re.search(r'<aside class="evidence-bridge">.*?</aside>',text,re.S)
        action=re.search(r'<aside class="practice-action">.*?</aside>',text,re.S)
        if action and not bridge:
            text=text.replace('<aside class="practice-action">','<aside class="practice-action" id="practice-decisions">',1)
            text=text.replace('<a href="#screening">Screening guide</a>','<a href="#screening">Screening guide</a><a href="#practice-decisions">Related actions</a>',1)
        if bridge and action:
            b,a=bridge.group(),action.group()
            text=text.replace(b,'',1).replace(a,'<section class="practice-decision-grid" id="practice-decisions" aria-label="Decision tools">'+b+a+'</section>',1)
            text=text.replace('<a href="#screening">Screening guide</a>','<a href="#screening">Screening guide</a><a href="#practice-decisions">Decision tools</a>',1)
        text=re.sub(r'(<div class="sectionHead" id="evidence"><h2>Related case records</h2>)<a[^>]*>.*?</a>',r'\g<1>',text,count=1,flags=re.S)
        text=text.replace('<p class="intro">These are leads from the published record titles, not independent engineering endorsements.</p><div class="cards">','<p class="intro evidence-caution">These are leads from the published record titles, not independent engineering endorsements.</p><div class="cards practice-related-grid">',1)
        p.write_text(text)

    listing=dist/'practices/index.html'
    text=listing.read_text()
    text=text.replace('<main class="shell main practice-main" id="main">','<main class="shell main practice-main practice-index" id="main"><div class="practice-overview"><div><span class="kicker">Screening library</span><h2>Explore the field guides by system</h2><p>Start with the system you know, read the evidence needed, and compare the original assessment cases.</p></div></div>',1)
    listing.write_text(text)

    # Full archive records have stable hash anchors; add navigation to the
    # decision workspace without modifying original estimates or provenance.
    extra=json.loads((dist/'extra-search.json').read_text())
    cols=extra['columns'];d=extra['dictionary']
    def val(row,key):
        v=row[cols.index(key)]
        return d[key][v] if key in d else v
    by_bucket={}
    for row in extra['rows']:
        ref=val(row,'id')
        slug=re.sub(r'[^a-z0-9-]+','-',ref.lower()).strip('-')[:140]
        record={k:val(row,k) for k in ('equipmentTags','systemFamilies','system')}
        plan=pre+'workspace/?'+urlencode({'reference':ref})+'#plan'
        by_bucket.setdefault(val(row,'bucket'),{})[slug]=(plan,related_url(pre,record))
    for bucket,records in by_bucket.items():
        p=dist/'archive'/bucket/'index.html'
        text=p.read_text()
        text=text.replace('<main class="shell main narrow" id="main">','<main class="shell main narrow archive-main" id="main">',1)
        def add_link(match):
            slug,body=match.group(1),match.group(2)
            plan,related=records[slug]
            return match.group(0)[:-10]+'<div class="archive-next"><a class="btn" href="'+esc(plan)+'">Add to Action Plan →</a><a class="btn light" href="'+esc(related)+'">Find related actions →</a><span class="mini">Public reference only; your site values start blank.</span></div></article>'
        text,count=re.subn(r'<article class="panel archiveCase" tabindex="-1" id="([^"]+)">(.*?)</article>',add_link,text,flags=re.S)
        if count!=len(records):raise ValueError('Archive link count mismatch: '+bucket)
        p.write_text(text)
