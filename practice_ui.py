"""Progressive best-practice discovery UI; does not change the evidence catalog."""
from collections import OrderedDict
from html import escape
import re
from pathlib import Path

GROUPS = {
    'air': ('Compressed air', 'Supply · leakage · pressure', ('air-supply', 'air-leaks', 'air-pressure')),
    'heat': ('Heat & steam', 'Generation · distribution · recovery', ('boiler-operations', 'steam-loss', 'insulation', 'heat-recovery')),
    'electric': ('Electrical & drives', 'Motors · lighting · demand', ('motors-drives', 'lighting', 'electric-operations')),
    'cooling': ('Cooling & ventilation', 'Chillers · HVAC · airflow', ('cooling', 'building-hvac', 'pumps-fans')),
    'water': ('Water & resources', 'Process water · utility resources', ('water',)),
    'operations': ('Operating practices', 'Maintenance · controls · measurement', ('planned-maintenance', 'schedule-controls', 'metering')),
}

def enhance(dist, pre):
    dist = Path(dist)
    root = dist / 'practices'
    idx = root / 'index.html'
    html = idx.read_text()
    start = '<div class="cards practice-grid">'
    main = html.index(start) + len(start)
    end = html.index('</div></main>', main)
    existing = html[main:end]
    cards = {}
    for card in re.findall(r'<article class="card">.*?</article>', existing, re.S):
        slug = re.search(r'href="[^"]*/practices/([^/]+)/"', card).group(1)
        cards[slug] = card
    expected = {slug for _, _, slugs in GROUPS.values() for slug in slugs}
    assert set(cards) <= expected, 'Practice categories must cover every current guide'
    assert len(cards) == len(re.findall(r'<article class="card">', existing))
    active_groups={g:(label,desc,tuple(slug for slug in slugs if slug in cards)) for g,(label,desc,slugs) in GROUPS.items() if any(slug in cards for slug in slugs)}
    groups = []
    for group, (label, desc, slugs) in active_groups.items():
        panel = []
        for slug in slugs:
            card = cards[slug].replace('<article class="card">', '<article class="card practice-card" id="practice-'+slug+'" tabindex="-1" data-practice="'+slug+'" data-group="'+group+'">')
            card = card.replace('<div class="kicker">Practice brief</div>', '<div class="kicker practice-badge">'+escape(label)+'</div>')
            card = card.replace('<span class="mini">1 linked records</span>', '<span class="mini">1 linked record</span>')
            card = card.replace('</span></div></article>', '</span><span aria-hidden="true" class="practice-arrow">Read brief ↗</span></div></article>')
            panel.append(card)
        groups.append('<section class="practice-group" id="group-'+group+'" data-group="'+group+'" aria-labelledby="heading-'+group+'"><div class="practice-group-header"><div><h2 id="heading-'+group+'">'+escape(label)+'</h2><p>'+escape(desc)+'</p></div><span class="practice-group-count">'+str(len(slugs))+' briefs</span></div><div class="cards practice-grid">'+''.join(panel)+'</div></section>')
    static='<nav class="practice-jumps" aria-label="Browse practice categories">'+''.join('<a href="#group-'+group+'">'+escape(label)+' <span>'+str(len(slugs))+'</span></a>' for group,(label,_,slugs) in active_groups.items())+'</nav>'
    controls = '<form class="practice-discover" id="practice-discover" hidden aria-label="Find a practice"><label for="practice-query">Find a field guide</label><input id="practice-query" type="search" name="q" placeholder="Try air leaks, steam, motor…" autocomplete="off"><label for="practice-category">System or approach</label><select id="practice-category" name="category"><option value="">All systems</option>'+''.join('<option value="'+group+'">'+escape(label)+'</option>' for group,(label,_,_) in active_groups.items())+'</select><button class="btn light" id="practice-clear" type="button">Clear filters</button><p class="practice-discover-status" id="practice-status" role="status" aria-live="polite"></p></form><p class="practice-empty" id="practice-empty" hidden>No briefs match your search. Try another keyword or reset filters.</p>'
    html = html[:html.index(start)] + controls+'<noscript>'+static+'</noscript><div class="practice-groups">'+''.join(groups)+'</div>'+html[end+6:]
    html=html.replace('<main class="shell main" id="main">','<main class="shell main practice-main" id="main">',1)
    idx.write_text(html)
    for group,(label,_,slugs) in active_groups.items():
        for slug in slugs:
            page=root/slug/'index.html'
            text=page.read_text()
            text=text.replace('<main class="shell main" id="main">','<main class="shell main practice-main practice-detail" id="main" data-practice="'+slug+'">',1)
            old='<a href="'+pre+'practices/">All best practices</a>'
            assert old in text
            text=text.replace(old, '<a class="practice-back" id="practice-back" href="'+pre+'practices/#practice-'+slug+'">← Back to field guides</a><span class="practice-detail-category">'+escape(label)+'</span>',1)
            text=text.replace('<section class="panel"><h2>When to investigate</h2>','<nav class="practice-contents" aria-label="On this page"><a href="#screening">Screening guide</a><a href="#evidence">Related evidence</a></nav><section class="panel practice-screening" id="screening"><h2>When to investigate</h2>',1)
            old='<p><a href="'+pre+'?library=full&amp;practice='+slug+'">Search the complete library for this practice</a></p>'
            assert old in text
            text=text.replace(old,'<aside class="practice-action"><div><span class="kicker">From guide to evidence</span><h2>Find comparable actions</h2><p>Open the case explorer with this practice already selected. Compare published economics, conditions and limitations.</p></div><a class="btn" href="'+pre+'?library=full&amp;practice='+slug+'#main">Find related actions →</a></aside>',1)
            text=text.replace('<div class="sectionHead"><h2>Related case records</h2>','<div class="sectionHead" id="evidence"><h2>Related case records</h2>',1)
            text=text.replace(pre+'?practice='+slug+'"',pre+'?practice='+slug+'#main"',1)
            page.write_text(text)
