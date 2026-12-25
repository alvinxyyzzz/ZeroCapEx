"""One canonical landing, a separate complete action explorer, and shared routes."""
import html,re,json
from pathlib import Path
from urllib.parse import urlsplit

def split(dist,root,pre):
    D=Path(dist)
    # Reuse the generated shared shell after all evidence/UI enrichments.
    source=(D/'index.html').read_text()
    hero_start=source.index('<section class="hero')
    explorer_start=source.index('<main class="shell main explorer"')
    footer_start=source.index('<footer>')
    head=source[:hero_start]
    foot=source[footer_start:source.index('<script src=',footer_start)]
    def title(s,t,desc,route):
        s=re.sub(r'<title>.*?</title>','<title>'+html.escape(t)+' | ZeroCapEx</title>',s,1)
        s=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+html.escape(desc,quote=True)+'">',s,1)
        s=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+html.escape(t,quote=True)+' | ZeroCapEx">',s,1)
        s=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+html.escape(desc,quote=True)+'">',s,1)
        return re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="'+html.escape(root+'/'+route,quote=True)+'">',s,1)
    # A distinct deep-entry tool: the same dataset, search UI and exact IDs.
    explorer=title(head,'Action Plans','Search and compare real facility-level energy assessment action records.','actions/')
    explorer=explorer.replace('<body>','<body class="action-view">',1)
    explorer=explorer.replace('aria-current="page" href="#main">Action plans','aria-current="page" href="'+pre+'actions/">Action plans')
    content=source[explorer_start:footer_start]
    content=content.replace('<p class="kicker">02 / Investigate</p><h2 id="explorer-title">Action plan explorer</h2>','<p class="kicker">01 / Discover · Evidence library</p><h1 id="explorer-title">Action plans</h1>',1)
    content=content.replace('Start with a system or a cost range. Open a case to see the estimate, its limits and the original source.','Find real facility-level measures, compare reported costs and savings, and open the original evidence before selecting an option.',1)
    action_dir=D/'actions';action_dir.mkdir(exist_ok=True)
    (action_dir/'index.html').write_text(explorer+content+foot+'<script src="'+pre+'app.js" defer></script></body></html>')
    # Root never loads records, search bundles, filters or decision forms.
    home=title(head,'Factory decarbonization, before new capital','Find factory-level decarbonization actions, compare costs, and build an evidence-backed roadmap for an industrial supplier.','')
    home=re.sub(r'<script type="application/ld\+json">.*?</script>','',home)
    home=re.sub(r'<script>if\(\[\.\.\.new URLSearchParams.*?</script>','',home)
    home=home.replace('aria-current="page" href="#main">Action plans','href="'+pre+'actions/">Action plans').replace('class="skip" href="#main"','class="skip" href="#home"')
    home=home.replace('<body>','<body class="home-view">',1).replace('class="brand" href=','class="brand" aria-current="page" href=',1)
    # No network for animation. This tiny head script preserves existing old
    # explorer bookmarks and prevents an initial flash; deeper navigation skips.
    bootstrap=(Path(__file__).parent/'home-entry.js').read_text()
    home=home.replace('</head>','<script>'+bootstrap+'</script></head>')
    ep=html.escape(pre,quote=True)
    manifest=json.loads((D/'manifest.json').read_text())
    count=manifest['counts']['fullActions']; country_count=len(manifest['fullCoverage'])
    # Real, traceable historical example: derive all headline values from the
    # same source-attributed India record displayed in the evidence explorer.
    cat=json.loads((D/'catalog.json').read_text())
    sample=next(r for r in cat['cases'] if r['id']=='IN-COND-CA01')
    item=html.escape(sample['slug'],quote=True)
    energy=sample['energy'][0]; assert energy['unit']=='MWh/year' and sample['currency']=='USD'
    energy_value=f"{energy['value']:g}"; capital=f"{sample['investment']:,.2f}"; pb=f"{sample['paybackYears']*12:g}"
    scene=f'''
<main id="home" tabindex="-1" class="home-main">
 <section class="home-hero" aria-labelledby="home-title">
  <div class="shell home-hero-grid">
   <div class="home-copy">
    <p class="home-eyebrow"><span aria-hidden="true"></span> For industrial suppliers · APAC focus</p>
    <h1 id="home-title">Cut emissions.<em>Start with what you have.</em></h1>
    <p class="home-lede">When a buyer asks for a reduction plan, a new equipment budget is rarely the starting point. Find published factory actions, check what could work on your floor, and build a roadmap you can defend.</p>
    <div class="home-ctas"><a class="cta" href="{ep}actions/">Explore action plans <span aria-hidden="true">→</span></a><a class="home-text-link" href="{ep}workspace/#roadmap">Model a roadmap <span aria-hidden="true">↗</span></a></div>
   </div>
   <article class="evidence-feature" aria-labelledby="sample-title">
    <div class="feature-meta"><span><i aria-hidden="true"></i> FROM THE FIELD</span><span>India · Food manufacturing</span></div>
    <svg viewBox="0 0 540 133" role="img" aria-label="Schematic of a compressor supplying an air line with a leak. Illustration, not measurements.">
     <defs><pattern id="dot6" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#678876" opacity=".45"/></pattern></defs>
     <rect width="540" height="133" fill="url(#dot6)"/>
     <g fill="none" stroke="#a0c3b3" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><rect x="28" y="66" width="86" height="37" rx="17"/><path d="M41 104v8m61-8v8M47 62v-9h36v10M56 51l-7-11 10-5 9 16m8-1 8-12 9 5-8 11M115 84h29v-41h73m23 0h88v45h131m-314-46v-6h68m29 1h92v45h126"/><circle cx="459" cy="85" r="7"/><path d="M239 35l-7 6 7 4-10 5"/></g>
     <g fill="none" stroke="#def47c" stroke-width="2.3" stroke-linecap="round"><path d="m232 52-10 8m15-6-2 12m7-13 7 9"/><circle cx="234" cy="44" r="26" stroke-dasharray="3 6"/><path d="M260 43h26l18-20h63"/></g>
     <g fill="#deebdd" font-family="system-ui,sans-serif" font-size="12" letter-spacing="1"><text x="373" y="26">AIR LOSS</text><text x="156" y="109" fill="#adc3b3">COMPRESSED AIR LINE</text></g></svg>
    <h2 id="sample-title">A leak repair, not a replacement.</h2><p>A published factory audit put numbers on one repair option.</p>
    <dl class="feature-values"><div><dt>Estimated energy saved</dt><dd>{energy_value}<small> MWh/yr</small></dd></div><div><dt>Study investment</dt><dd><small>US$</small>{capital}</dd></div><div><dt>Simple payback</dt><dd>{pb}<small> months</small></dd></div></dl>
    <div class="feature-bottom"><span>2021 audit estimate · not verified savings</span><a href="{ep}cases/{item}/">Read the evidence ↗</a></div>
   </article>
  </div>
 </section>
 <section class="shell decision-story" aria-labelledby="story-title">
  <div class="story-intro"><p class="home-kicker">The decision, not just the dataset</p><h2 id="story-title">Would this work at <em>your</em> factory?</h2><p>A result from someone else’s plant is a lead. It is not your forecast.</p></div>
  <ol class="decision-thread">
    <li><span>01 · Evidence</span><strong>Find a comparable plant.</strong><p>See what the source actually reports: the action, its cost, its boundaries and what is missing.</p></li>
    <li><span>02 · Site fit</span><strong>Check before spending.</strong><p>Use a field guide to identify the measurements, site constraints and owner you need.</p></li>
    <li><span>03 · Investment</span><strong>Choose what goes first.</strong><p>Use your own assumptions to compare cost, schedule actions and test progress toward a target.</p></li>
  </ol>
 </section>
 <section class="shell home-trust" aria-label="Research coverage and access"><p><b>{count:,}</b> action records <span>·</span> <b>{country_count}</b> source markets <span>·</span> <b>{manifest['counts']['practiceBriefs']}</b> field guides. Most records are US audits.</p><p>Free to explore · <a href="{ep}sources/">Coverage &amp; sources ↗</a></p></section>
</main>
<div id="opening" class="opening-scene" aria-hidden="true">
  <div class="opening-core">
    <svg viewBox="0 0 148 148" width="148" height="148" fill="none" aria-hidden="true">
      <circle cx="74" cy="74" r="62" stroke="#73917b" stroke-opacity=".5"/>
      <circle class="opening-ring" cx="74" cy="74" r="53" stroke="#d7f56e" stroke-width="2" stroke-linecap="round" stroke-dasharray="333" stroke-dashoffset="333" transform="rotate(-90 74 74)"/>
      <path d="M84 32 55 78h21l-9 38 33-50H79z" fill="#d7f56e" class="opening-bolt"/>
      <path d="M3 74h19M126 74h19M74 3v19M74 126v19" stroke="#afc9b3" opacity=".65"/>
    </svg>
    <p>ZeroCapEx<span>.</span></p><small class="opening-trace">Evidence <b>→</b> Site fit <b>→</b> Roadmap</small>
  </div>
</div>
<button class="opening-skip" id="opening-skip" type="button" hidden>Skip intro <span aria-hidden="true">↗</span></button>
'''
    home_foot=foot.replace('</span></div></footer>','<button type="button" id="opening-replay" class="opening-replay" hidden>Replay intro</button></span></div></footer>')
    home_foot=re.sub(r'<a href="[^"]*releases/full-release.zip">Download data \(ZIP\)</a>','',home_foot,1)
    (D/'index.html').write_text(home+scene+home_foot+'<script defer src="'+pre+'intro.js"></script></body></html>')
    # Migrate old generated index/link targets without touching brand/canonical
    # URLs or data files. Case, archive and practice filters still open directly.
    for file in D.rglob('*.html'):
        s=file.read_text()
        s=s.replace('href="'+pre+'?','href="'+pre+'actions/?').replace('href="'+pre+'#main','href="'+pre+'actions/#main')
        s=s.replace('href="'+pre+'">Case explorer','href="'+pre+'actions/">Case explorer')
        s=s.replace('href="#main">Action plans','href="'+pre+'actions/">Action plans')
        s=s.replace('href="'+pre+'actions/#main">Action plans','href="'+pre+'actions/">Action plans')
        file.write_text(s)
    smp=D/'sitemap.xml'
    smp.write_text(smp.read_text().replace('</urlset>','<url><loc>'+html.escape(root+'/actions/')+'</loc></url></urlset>'))
