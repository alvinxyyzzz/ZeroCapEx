"""Original SVG-led ZeroCapEx landing experience; no third-party assets."""
from html import escape

def landing(path, case):
    # The preview is one licensed, explicitly estimated source example, not live meter data.
    er=case['energy'][0]
    loc=f"{case['country']} · {case['sector']} · {case['year']}"
    case_url=path('cases/in-cond-ca01/')
    return f"""
<section class="hero entry-hero" id="entry" aria-labelledby="entry-title">
  <div class="shell entry-grid">
    <div class="entry-copy">
      <div class="entry-eyebrow"><i aria-hidden="true"></i> OPEN INDUSTRIAL ENERGY LIBRARY <span>01 / DISCOVER</span></div>
      <h1 id="entry-title">Find the energy<br class="desktop-break"> savings hiding<br class="desktop-break"> <em>in plain sight.</em></h1>
      <p class="entry-lede">Discover practical ways factories can reduce energy use. Search real facility assessment measures, compare their reported costs and potential savings, and trace the evidence before deciding where to invest.</p>
      <div class="entry-actions">
        <a class="cta" href="#main">Explore action plans <span aria-hidden="true">↓</span></a>
        <a class="cta secondary" href="{path('practices/')}">Browse best practices <span aria-hidden="true">→</span></a>
      </div>
      <a class="entry-workspace" href="{path('workspace/')}"><span>BUILD A PLAN</span> Open decision workspace →</a><div class="entry-assurance"><span>● Free to explore</span><span>● No sign-up</span><span>● Source-linked</span></div>
    </div>
    <div class="figure-panel" id="figurePanel">
      <div class="figure-top"><div><span class="figure-mark" aria-hidden="true"></span> THE ZERO CAPEX LENS <span class="figure-index"> / 01</span></div><button type="button" class="motion-button" id="motionControl" hidden>Replay animation</button></div>
      <div class="flow-visual">
        <svg class="flow-map" viewBox="0 0 640 258" width="640" height="258" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="zc-grid" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#71877e" opacity=".3"/></pattern>
            <linearGradient id="zc-machine" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#253f35"/><stop offset="1" stop-color="#13271f"/></linearGradient>
            <linearGradient id="zc-beam" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#75bfa0"/><stop offset="1" stop-color="#d7f56e"/></linearGradient>
            <radialGradient id="zc-halo"><stop stop-color="#a8e571" stop-opacity=".24"/><stop offset="1" stop-color="#a8e571" stop-opacity="0"/></radialGradient>
          </defs>
          <rect width="640" height="258" fill="url(#zc-grid)" opacity=".63"/>
          <path d="M20 233H620M20 33H620" stroke="#344f43" stroke-width="1" stroke-dasharray="2 7"/>
          <text x="25" y="19" class="map-label">01 / FACILITY SYSTEMS</text>
          <text x="318" y="19" class="map-label">02 / OPPORTUNITY</text>
          <text x="522" y="19" class="map-label">03 / EVIDENCE</text>
          <!-- Three real facility energy systems as an illustrative topology. -->
          <g class="machine">
            <path d="M25 56h184l22 14v40H25Z" fill="url(#zc-machine)" stroke="#395a4a"/>
            <path d="M209 56v14h22" fill="none" stroke="#668574"/>
            <rect x="39" y="69" width="35" height="29" rx="3" fill="#142b22" stroke="#739884"/>
            <path d="M44 84h6l4-8 6 15 5-7h5" stroke="#d7f56e" fill="none" stroke-width="1.8" stroke-linejoin="round"/>
            <text x="86" y="78" class="map-name">Compressed air</text>
            <text x="86" y="95" class="map-sub">Supply · end use · leaks</text>
            <circle cx="230" cy="83" r="4" fill="#8bcba9"/>
          </g>
          <g class="machine">
            <path d="M25 116h184l22 14v40H25Z" fill="url(#zc-machine)" stroke="#395a4a"/>
            <path d="M209 116v14h22" fill="none" stroke="#668574"/>
            <rect x="39" y="129" width="35" height="29" rx="3" fill="#142b22" stroke="#739884"/>
            <path d="M45 150c0-10 7-7 7-16 8 7 5 10 11 13 3-4 5-5 5 3" stroke="#d7f56e" fill="none" stroke-width="1.8" stroke-linecap="round"/>
            <text x="86" y="138" class="map-name">Process heat</text>
            <text x="86" y="155" class="map-sub">Boilers · steam · losses</text>
            <circle cx="230" cy="143" r="4" fill="#8bcba9"/>
          </g>
          <g class="machine">
            <path d="M25 176h184l22 14v40H25Z" fill="url(#zc-machine)" stroke="#395a4a"/>
            <path d="M209 176v14h22" fill="none" stroke="#668574"/>
            <rect x="39" y="189" width="35" height="29" rx="3" fill="#142b22" stroke="#739884"/>
            <path d="m59 193-10 12h8l-4 9 12-13h-8Z" fill="#d7f56e"/>
            <text x="86" y="198" class="map-name">Electrical loads</text>
            <text x="86" y="215" class="map-sub">Lighting · motors · controls</text>
            <circle cx="230" cy="203" r="4" fill="#8bcba9"/>
          </g>
          <g class="conduits" fill="none" stroke="#536c5f" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round">
            <path d="M234 83h38q11 0 11 12v36q0 12 12 12h41"/>
            <path d="M234 143h102"/>
            <path d="M234 203h38q11 0 11-12v-36q0-12 12-12h41"/>
            <path d="M445 143h72q12 0 12-12v-13"/>
          </g>
          <g class="flow-traces" fill="none" stroke="url(#zc-beam)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
            <path class="trace trace-a" pathLength="1" d="M234 83h38q11 0 11 12v36q0 12 12 12h41"/>
            <path class="trace trace-b" pathLength="1" d="M234 143h102"/>
            <path class="trace trace-c" pathLength="1" d="M234 203h38q11 0 11-12v-36q0-12 12-12h41"/>
            <path class="trace trace-out" pathLength="1" d="M445 143h72q12 0 12-12v-13"/>
          </g>
          <g class="opportunity">
            <circle cx="390" cy="143" r="83" fill="url(#zc-halo)"/>
            <circle cx="390" cy="143" r="55" fill="#142b22" stroke="#3e6450" stroke-width="1.1" stroke-dasharray="3 4"/>
            <circle cx="390" cy="143" r="43" fill="#1d392b" stroke="#a9db83" stroke-width="1.3"/>
            <circle cx="390" cy="143" r="32" fill="#142b22" stroke="#426753" stroke-width="1.1"/>
            <circle class="op-orbit" cx="390" cy="143" r="49" fill="none" stroke="#d7f56e" stroke-width="2" stroke-dasharray="34 274" stroke-linecap="round" transform="rotate(30 390 143)"/>
            <path d="M397 120l-19 24h14l-8 22 22-28h-15z" fill="#d7f56e"/>
            <circle cx="390" cy="88" r="3" fill="#d7f56e"/><circle cx="445" cy="143" r="3" fill="#d7f56e"/>
            <text x="390" y="216" class="map-sub" text-anchor="middle">Screen the options</text>
          </g>
          <g class="evidence-tile">
            <rect x="520" y="53" width="85" height="66" rx="7" fill="#243f31" stroke="#97c58b"/>
            <path d="M534 68h47M534 80h36M534 92h47" stroke="#bbd7bc" stroke-width="2" stroke-linecap="round"/>
            <circle cx="589" cy="106" r="10" fill="#d7f56e"/>
            <path d="m585 106 3 3 6-7" stroke="#1b3628" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            <circle cx="529" cy="119" r="3" fill="#d7f56e"/>
            <path d="M562 123v30" stroke="#879f89" stroke-dasharray="2 5"/>
            <text x="562" y="168" class="map-sub" text-anchor="middle">Original source</text>
            <text x="562" y="184" class="map-sub" text-anchor="middle">Cost + energy</text>
          </g>
          <text x="25" y="250" class="map-caption">ILLUSTRATIVE FLOW · NOT METERED DATA</text>
        </svg>
      </div>
      <a class="example-card" href="{case_url}" aria-label="Read the original audit example: {escape(case['title'])}">
        <div class="example-label"><span class="example-marker" aria-hidden="true"></span> REAL PUBLISHED EXAMPLE <span class="example-tag">Audit estimate</span></div>
        <div class="example-title">{escape(case['title'])} <span aria-hidden="true">↗</span></div>
        <div class="example-meta">{escape(loc)}</div>
        <div class="example-values"><div><b>{er['value']:.2f}</b><small>MWh / year</small><span>Est. electricity savings</span></div><div><b>${case['investment']:,.2f}</b><small>USD · source cost</small><span>Est. investment</span></div><div><b>{case['paybackYears']:.1f}</b><small>years</small><span>Reported payback</span></div></div>
        <div class="example-foot">Source-reported assumptions, not measured savings. <span>View evidence →</span></div>
      </a>
    </div>
  </div>
</section>
<section class="entry-steps shell" aria-label="How ZeroCapEx works">
  <article><span class="step-number">01</span><div><h2>Discover options</h2><p>Find relevant real-world measures by industry and equipment.</p></div></article>
  <article><span class="step-number">02</span><div><h2>Compare evidence</h2><p>Read original estimates, costs, payback and known limitations.</p></div></article>
  <article><span class="step-number">03</span><div><h2>Prepare to act</h2><p>Use practical guides to identify the data and checks needed next.</p></div></article>
</section>
"""
