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
    home=title(head,'A better starting point for industrial energy savings','Discover industrial energy savings through published cases, practical guides and decision tools.','')
    home=re.sub(r'<script type="application/ld\+json">.*?</script>','',home)
    home=re.sub(r'<script>if\(\[\.\.\.new URLSearchParams.*?</script>','',home)
    home=home.replace('aria-current="page" href="#main">Action plans','href="'+pre+'actions/">Action plans').replace('class="skip" href="#main"','class="skip" href="#home"')
    home=home.replace('<body>','<body class="home-view">',1).replace('class="brand" href=','class="brand" aria-current="page" href=',1)
    # No network for animation. This tiny head script preserves existing old
    # explorer bookmarks and prevents an initial flash; deeper navigation skips.
    bootstrap=(Path(__file__).parent/'home-entry.js').read_text()
    home=home.replace('</head>','<script>'+bootstrap+'</script></head>')
    ep=html.escape(pre,quote=True)
    nav_art='''
<svg viewBox="0 0 580 340" class="signal-art" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <pattern id="signalGrid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#a0c3a7" stroke-opacity=".10"/></pattern>
    <radialGradient id="signalGlow"><stop stop-color="#d7f56e" stop-opacity=".26"/><stop offset="1" stop-color="#d7f56e" stop-opacity="0"/></radialGradient>
    <linearGradient id="signalPath"><stop stop-color="#789a7c"/><stop offset=".6" stop-color="#d7f56e"/><stop offset="1" stop-color="#b6d9c0"/></linearGradient>
  </defs>
  <rect x="1" y="1" width="578" height="338" rx="26" fill="#0c221a" stroke="#64816a" stroke-opacity=".5"/>
  <rect x="14" y="14" width="552" height="312" rx="18" fill="url(#signalGrid)"/>
  <circle cx="295" cy="162" r="153" fill="url(#signalGlow)"/>
  <g fill="none" stroke="#86ac90" stroke-width="1.6" stroke-linejoin="round">
    <path d="M45 240h138M52 230V121l43-26v21l43-27v27l42-27v141Z M55 162h125M70 136h23v15H70z M106 135h22v16h-22z M140 135h22v16h-22z M72 177h24v14H72z M106 177h24v14h-24z M141 177h24v39h-24z"/>
    <path d="M173 94V61h16v38M200 220V133h29v87 M198 132q15-19 31 0M198 220h31M205 153h18M205 172h18" opacity=".65"/>
    <path d="M226 161h46L328 98h64 M226 161h172 M226 161h48l54 68h64" stroke="url(#signalPath)" stroke-width="2.1"/>
    <path d="M54 262h171M381 263h149" stroke-dasharray="3 6" opacity=".55"/>
  </g>
  <path d="M227 161h56" stroke="#d7f56e" stroke-width="2" stroke-linecap="round"/>
  <circle cx="284" cy="161" r="37" fill="#173529" stroke="#8eb78c" stroke-width="1.2"/>
  <circle cx="284" cy="161" r="29" stroke="#d7f56e" stroke-width="1.5" fill="none"/>
  <path d="m288 137-14 26h12l-3 20 16-26h-12z" fill="#d7f56e"/>
  <g fill="#17372a" stroke="#8ab492" stroke-width="1.2">
    <rect x="397" y="73" width="131" height="50" rx="11"/>
    <rect x="397" y="136" width="131" height="50" rx="11"/>
    <rect x="397" y="204" width="131" height="50" rx="11"/>
  </g>
  <g fill="#d7f56e"><circle cx="398" cy="98" r="4"/><circle cx="398" cy="161" r="4"/><circle cx="398" cy="229" r="4"/></g>
  <g fill="none" stroke="#b9cdbb" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="418" cy="96" r="6"/><path d="m422 100 5 5"/>
    <path d="M412 157q6-3 13 0v12q-7-3-13 0z M425 157q7-3 13 0v12q-6-3-13 0"/>
    <path d="M414 221h15v16h-15z M417 225h9M417 229h9M417 233h6"/>
  </g>
  <g font-family="system-ui,sans-serif" font-size="13" font-weight="650" fill="#e8f2e7"><text x="440" y="103">Discover</text><text x="445" y="166">Learn</text><text x="440" y="234">Decide</text></g>
  <g font-family="system-ui,sans-serif" font-size="11" fill="#a8c3ad" letter-spacing=".7"><text x="55" y="282">FACILITY SIGNALS</text><text x="284" y="215" text-anchor="middle">OPPORTUNITY</text><text x="449" y="282" text-anchor="middle">EVIDENCE &amp; ACTION</text><text x="27" y="39">THE ZERO CAPEX LENS</text><text x="541" y="39" text-anchor="end">01</text><text x="29" y="314" font-size="9">ILLUSTRATIVE · NOT SITE MEASUREMENTS</text></g>
</svg>'''
    icons=[
      '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5M7.5 10.5h6"/>',
      '<path d="M3 6.5q4-2.5 9 0 5-2.5 9 0v13q-4-2.5-9 0-5-2.5-9 0V6.5zM12 6.5v13"/>',
      '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h4M8 15h8M8 18h5"/>'
    ]
    cards=[
      ('01','Discover','Action plans','Search real case records. Compare reported costs, energy savings and payback.','Explore cases','actions/','cases'),
      ('02','Learn','Best practices','Understand how a measure works, what to check and when it may apply.','Explore guides','practices/','guides'),
      ('03','Decide','Decision workspace','Turn promising evidence into scenarios, assessments and a local action plan.','Open workspace','workspace/','decide')
    ]
    portals=''.join(f'<a class="gateway {tone}" href="{ep}{route}"><div class="gateway-top"><svg viewBox="0 0 24 24" width="25" height="25" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{icon}</svg><span>{num} / {stage}</span></div><div><h3>{title}</h3><p>{desc}</p></div><span class="gateway-cta">{cta}<span aria-hidden="true">↗</span></span></a>' for (num,stage,title,desc,cta,route,tone),icon in zip(cards,icons))
    scene=f'''
<main id="home" tabindex="-1" class="home-main">
 <section class="home-hero" aria-labelledby="home-title">
  <div class="shell home-hero-grid">
    <div class="home-copy">
      <p class="home-eyebrow"><span aria-hidden="true"></span> Independent industrial energy intelligence</p>
      <h1 id="home-title">Find the energy savings <em>hiding in plain sight.</em></h1>
      <p class="home-lede">ZeroCapEx turns published factory assessments into practical starting points for smarter energy decisions. Begin with the evidence, not the equipment budget.</p>
      <div class="home-ctas"><a class="cta" href="{ep}actions/">Explore action plans <span aria-hidden="true">→</span></a><a class="home-text-link" href="{ep}workspace/">Open decision workspace <span aria-hidden="true">↗</span></a></div>
    </div>
    <div class="home-illustration">{nav_art}</div>
  </div>
 </section>
 <section class="shell home-paths" id="choose" aria-labelledby="choose-title">
   <div class="home-paths-top"><div><p class="home-kicker">Your starting point</p><h2 id="choose-title">Explore at your own pace.</h2></div><p>Three ways to move from a question to a more informed decision.</p></div>
   <div class="gateway-grid">{portals}</div>
 </section>
 <section class="shell home-trust" aria-label="Research coverage and access">
  <p><b>24,404</b> screened actions <span>·</span> <b>5</b> countries <span>·</span> <b>16</b> practice briefs</p><p>Free to explore · No sign-up · <a href="{ep}sources/">Sources &amp; limitations ↗</a></p>
 </section>
</main>
<div id="opening" class="opening-scene" aria-hidden="true">
  <div class="opening-core">
    <svg viewBox="0 0 148 148" width="148" height="148" fill="none" aria-hidden="true">
      <circle cx="74" cy="74" r="62" stroke="#73917b" stroke-opacity=".5"/>
      <circle class="opening-ring" cx="74" cy="74" r="53" stroke="#d7f56e" stroke-width="2" stroke-linecap="round" stroke-dasharray="333" stroke-dashoffset="333" transform="rotate(-90 74 74)"/>
      <path d="M84 32 55 78h21l-9 38 33-50H79z" fill="#d7f56e" class="opening-bolt"/>
      <path d="M3 74h19M126 74h19M74 3v19M74 126v19" stroke="#afc9b3" opacity=".65"/>
    </svg>
    <p>ZeroCapEx<span>.</span></p><small class="opening-trace">Signal <b>→</b> Opportunity <b>→</b> Evidence</small>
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
