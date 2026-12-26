"""Progressive layout for Phase 2 plan and MACC; does not change calculation or storage logic."""
import re

def enhance(markup):
    text=markup
    # Retain all required input IDs and native validation attributes.
    text=text.replace('<p class="kicker">05 / Action plan</p><h2 id="zp-plan-heading">Build your action plan</h2>', '<div class="zp41-heading"><div><p class="kicker">05 / Action plan</p><h2 id="zp-plan-heading">Your action shortlist</h2><p class="zp41-lede">Collect the actions worth investigating, then compare the reviewed portfolio.</p></div><span class="zp41-tag">LOCAL WORKSPACE</span></div>')
    text=text.replace('<p>Collect candidate measures, attach evidence and preserve assumptions. Blank numerical values mean unknown, never zero. Monetary fields are nominal amounts in each measure\'s own currency. Add all attributable installation, labor and other upfront costs separately from equipment.</p>', '<p class="zp41-rule">Unknown values stay blank, not zero. All monetary fields use the measure’s currency; distinguish equipment CAPEX from installation, labor and other upfront costs.</p>')
    text=text.replace('<p class="zp-privacy"><strong>Private to this browser:</strong> Drafts are not sent to any server. Add rows to this session, then choose <strong>Save on this device</strong> to keep them across visits. Avoid confidential identifiers on shared devices.</p>', '<p class="zp-privacy"><strong>Device-local only.</strong> Committed actions are kept in this tab while browsing. Select <b>Save on this device</b> to retain the shortlist across visits. Nothing is uploaded. Avoid confidential identifiers on shared devices.</p>')
    text=text.replace('<details class="zp-edit" id="zp-editor">', '<div class="zp41-plan-toolbar"><div><strong id="zp41-count">Action shortlist</strong><small id="zp41-selection">Select actions for your scenario</small></div><a href="#scenario" class="btn light zp41-next">Compare investment (MACC) ↓</a></div><details class="zp-edit" id="zp-editor">')
    # Each subgroup is a semantic label + visual grid, not another fieldset;
    # the app-level disabled fieldset therefore continues to fail closed.
    text=text.replace('<form id="zp-form" class="zp-form">','<form id="zp-form" class="zp-form"><div class="zp41-fields"><h3>01 · Define the measure</h3>')
    for field,heading in [('energyKwh','02 · Annual reductions'),('currency','03 · Economics and lifetime'),('overlap','04 · Check dependencies')]:
        text=text.replace(f'<label for="zp-{field}">',f'</div><div class="zp41-fields"><h3>{heading}</h3><label for="zp-{field}">',1)
    text=text.replace('<div class="zp-tools zp-wide"><button class="btn" id="zp-save-row"', '</div><div class="zp-tools zp-wide zp41-editor-actions"><button class="btn" id="zp-save-row"',1)
    text=text.replace('<div class="zp-tools"><button class="btn light" id="zp-local-save"','<div class="zp-tools zp41-save-actions"><button class="btn" id="zp-local-save"',1)
    text=text.replace('<p class="kicker">06 / Compare scenarios</p><h2 id="zp-scenario-heading">Cost of carbon abatement</h2>', '<div class="zp41-heading"><div><p class="kicker">06 / Compare scenarios</p><h2 id="zp-scenario-heading">Cost of carbon abatement</h2><p class="zp41-lede">Adjust the financial assumptions or selected actions. See which measures can contribute.</p></div><span class="zp41-tag">SCENARIO SCREENING</span></div>')
    text=text.replace('<p>Explore one selected portfolio at a time. Compare alternative selections or discount rates. These are screening scenarios using your assumptions, not independently measured savings or investment advice.</p>', '<p class="zp41-rule">One selected portfolio at a time. All results are user-supplied screening scenarios, not independently measured savings or investment advice.</p>')
    text=text.replace('<div class="zp-scenario-settings">','<div class="zp41-assumptions"><p class="zp41-eyebrow">Scenario assumptions</p><div class="zp-scenario-settings">',1)
    text=text.replace('id="zp-discount" type="number" min="0" max="100" step="any" value="0"></label></div>', 'id="zp-discount" type="number" min="0" max="100" step="any" value="0"></label></div><small>Zero discount means undiscounted cost. Use consistent monetary assumptions throughout.</small></div>',1)
    text=text.replace('<details><summary>Calculation method and inclusion rules','<details class="zp41-method"><summary>Calculation method and inclusion rules',1)
    text=text.replace('<div id="zp-macc" class="zp-macc"></div>', '<div id="zp41-curve-empty" class="zp41-curve-empty"><span aria-hidden="true" class="zp41-placeholder-chart"><i></i><i></i><i></i><i></i><i></i></span><h3>Build a reviewed portfolio</h3><p>Complete annual emissions, costs, lifetime, currency and overlap review for your selected actions to reveal the cost curve.</p><a class="btn light" href="#plan">Review action plan ↑</a></div><div id="zp-macc" class="zp-macc"></div>',1)
    # Keep the added explanatory empty state hidden without script.
    text=text.replace('id="zp41-curve-empty" class=', 'id="zp41-curve-empty" hidden class=')
    return text
