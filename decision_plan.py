"""Local-only action plan and MACC screening."""
def markup(pre):
    fields = [
      ('title','Action name','text','e.g. Lighting operating-hours review'),
      ('system','System / equipment','text','e.g. Lighting'),
      ('source','Source / evidence reference','text','Case ID, URL or note'),
      ('energyKwh','Annual purchased-electricity reduction (kWh; signed; enter 0 for fuel-only)','number','Unknown'),
      ('emissionT','Annual reduction (tCO₂e; signed)','number','Unknown'),
      ('currency','Currency (ISO 3-letter code)','text','USD'),
      ('equipmentCapex','Equipment CAPEX','number','Unknown'),
      ('otherCapex','Other upfront costs','number','Unknown'),
      ('annualBenefit','Gross annual benefit (signed)','number','Unknown'),
      ('recurringCost','Additional annual recurring cost','number','Unknown'),
      ('life','Measure life (years)','number','Unknown'),
      ('overlap','Overlap / dependency group','text','e.g. same lighting baseline')
    ]
    inputs=''
    for key,label,kind,placeholder in fields:
        extra=' min="0" step="any"' if kind=='number' else ' maxlength="180"'
        if key in ('energyKwh','emissionT','annualBenefit'): extra=extra.replace(' min="0"','')
        if key=='title': extra+=' required'
        if key=='currency':extra=' pattern="[A-Za-z]{3}" maxlength="3"'
        inputs+=f'<label for="zp-{key}">{label}<input id="zp-{key}" name="{key}" type="{kind}" placeholder="{placeholder}"{extra}></label>'
    return f"""
<section id="plan" class="panel decision-section zp-section" aria-labelledby="zp-plan-heading">
 <p class="kicker">ACTION PLAN</p><h2 id="zp-plan-heading">Action Plan Manager</h2>
 <p>Collect candidate measures, attach evidence and preserve assumptions. Blank numerical values mean unknown, never zero. Monetary fields are nominal amounts in each measure's own currency. Add all attributable installation, labor and other upfront costs separately from equipment.</p>
 <p class="zp-privacy"><strong>Private to this browser:</strong> Drafts are not sent to any server. Committed rows stay in this tab when you browse the library. Choose <strong>Save on this device</strong> to keep them across visits. Avoid confidential identifiers on shared devices.</p>
 <details class="zp-edit" id="zp-editor"><summary id="zp-edit-summary">Add a measure manually</summary>
 <form id="zp-form" class="zp-form">{inputs}<label class="zp-wide" for="zp-notes">Assumptions, evidence, next steps and owner<textarea id="zp-notes" name="notes" rows="3" maxlength="2000"></textarea></label>
 <label class="zp-check zp-wide"><input type="checkbox" name="overlapReview" id="zp-overlapReview"> I checked this measure against the other selected measures and confirmed non-overlapping reductions and costs.</label>
 <div class="zp-tools zp-wide"><button class="btn" id="zp-save-row" type="submit">Add action</button><button class="btn light" id="zp-cancel" type="button">Cancel edit</button></div></form></details>
 <div class="zp-tools"><button class="btn light" id="zp-local-save" type="button">Save on this device</button><button class="btn light" id="zp-csv" type="button">Export CSV</button><button class="btn light" id="zp-clear" type="button">Clear plan &amp; saved data</button></div>
 <p role="status" id="zp-status" class="zp-status">Add a measure here or use a calculator to start.</p><div id="zp-list" class="zp-list"></div>
 <noscript>Enable JavaScript to build a local plan or use the scenario calculator.</noscript>
</section>
<section id="scenario" class="panel decision-section zp-section" aria-labelledby="zp-scenario-heading">
 <p class="kicker">MACC / INVESTMENT</p><h2 id="zp-scenario-heading">MACC &amp; investment efficiency</h2>
 <p>Compare the shared action portfolio on annualized cost, lifetime carbon return, payback and upfront budget. These are screening scenarios using your assumptions, not independently measured savings or investment advice.</p>
 <div class="zp-scenario-settings"><label for="zp-scenario-currency">Scenario currency (no FX conversion)<input id="zp-scenario-currency" maxlength="3" pattern="[A-Za-z]{{3}}" value="USD"></label><label for="zp-discount">Annual discount rate (%)<input id="zp-discount" type="number" min="0" max="100" step="any" value="0"></label></div>
 <details><summary>Calculation method and inclusion rules</summary><p>Annualized cost = all upfront costs × capital recovery factor + additional annual recurring cost − gross annual benefit. Capital recovery factor = r / [1 − (1+r)<sup>−n</sup>], or 1/n at 0% discount (undiscounted). All costs, benefits and reductions are assumed constant over the measure life (n years); inflation, grants, tax, salvage value and lifetime variation are not modeled. MACC = annualized cost / annual emissions reduction in tCO₂e.</p><p>Only selected measures with a positive annual emissions reduction, complete cost/life inputs, matching currency, and explicit non-overlap review contribute. Shared dependency/overlap groups with multiple selected rows are held until you select only one alternative; for genuinely disjoint effects, document the reconciliation and revise the group. Review every selection whenever assumptions change.</p></details>
 <div class="zp-scenario-settings"><label for="zp-cap-budget">Portfolio upfront budget (optional)<input id="zp-cap-budget" type="number" min="0" step="any" placeholder="No ceiling"></label><label for="zp-pay-limit">Preferred maximum simple payback (years)<input id="zp-pay-limit" type="number" min="0" step="any" placeholder="No preference"></label></div><p class="zp-caption">Manual investment screening, not an optimized recommendation. Adjust selections in the shared plan. <a href="#roadmap">Move actions along the annual implementation timeline →</a></p><div id="zp-budget-status" role="status" class="zp-caption"></div><div id="zp-summary" class="zp-summary" aria-live="polite"></div>
 <p id="zp-held" class="zp-held" role="status"></p>
 <div id="zp-macc" class="zp-macc"></div>
 <p class="zp-footnote">Negative MACC = modeled financial saving per tonne reduced. Positive MACC = modeled cost per tonne reduced. Do not sum gross savings from the same baseline; the reviewed portfolio is only as reliable as the supplied inputs.</p>
</section>"""
