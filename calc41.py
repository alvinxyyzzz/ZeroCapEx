"""Phase 2 v4.1 presentation-only calculator enhancement."""
import re

def enhance(markup):
    """Preserve form controls, IDs, existing calc logic and fail-closed wrapper compatibility."""
    text = markup
    text = text.replace('<section class="decision-panel calc-panel"', '<section class="decision-panel calc-panel calc41"', 2)
    text = text.replace('<form id="zc-calc-form"', '<div class="calc41-layout"><div class="calc41-input"><div class="calc41-subhead"><span>01</span><h3>Define your scenario</h3></div><form id="zc-calc-form"', 1)
    text = text.replace('<label>Screening method', '<label>Screening method', 1)
    text = text.replace('<label>Boundary and measurement notes', '<label>Boundary and measurement notes (optional)', 1)
    text = text.replace('<label class="calc-check">', '<div class="calc41-guard"><label class="calc-check">', 1)
    text = text.replace('This is a screening comparison; implementation requires site approval.</label>', 'This is a screening comparison; implementation requires site approval.</label></div>', 1)
    text = text.replace('<div id="zc-energy-fields" class="calc-grid">','<div class="calc41-block"><h4>Baseline → scenario</h4><p>Use the same annual time period for both values.</p><div id="zc-energy-fields" class="calc-grid">',1)
    text = text.replace('<p id="zc-method-note" class="small-note"></p>', '<p id="zc-method-note" class="small-note"></p></div>', 1)
    text = text.replace('<hr><div class="calc-grid"><label>Currency','<div class="calc41-block calc41-conversion"><h4>Convert savings (optional)</h4><p>Money needs a tariff; carbon needs an emissions factor. Leave either blank if not established.</p><div class="calc-grid"><label>Currency',1)
    text = text.replace('<div class="calc-grid"><label>Tariff reference and date (optional)', '<details class="calc41-disclosure"><summary>Document tariff and emissions factor references</summary><div class="calc-grid"><label>Tariff reference and date (optional)',1)
    text = text.replace('Grid factor reference and method"></label></div><p class="small-note">','Grid factor reference and method"></label></div></details><p class="small-note">',1)
    text = text.replace('taxes and incentives are excluded.</p><button class="btn" type="submit">','taxes and incentives are excluded.</p></div><button class="btn" type="submit">',1)
    text = text.replace('</form><div id="zc-eng-result" role="status" aria-live="polite" class="calc-metrics"></div>', '</form></div><aside class="calc41-output" aria-label="Engineering screening results"><div class="calc41-subhead"><span>02</span><h3>Energy &amp; carbon results</h3></div><p>Results update as you enter values. Confirm the matched service and boundary before interpreting savings.</p><div id="zc-eng-result" role="status" aria-live="polite" class="calc-metrics"></div><p class="calc41-caption"><strong>Next:</strong> Enter costs below to evaluate the financial implications of this same scenario.</p><a href="#finance" class="btn light">Continue to CAPEX &amp; payback ↓</a></aside></div>',1)
    text = text.replace('<form id="zc-finance-form"', '<div class="calc41-layout"><div class="calc41-input"><div class="calc41-subhead"><span>01</span><h3>Complete the cost model</h3></div><p class="calc41-leadin">The electricity charge benefit is taken from your engineering scenario, not estimated a second time.</p><form id="zc-finance-form"',1)
    text = text.replace('<form id="zc-finance-form" class="calc-form" novalidate><div class="calc-grid">','<form id="zc-finance-form" class="calc-form" novalidate><div class="calc41-block"><h4>Upfront investment</h4><div class="calc-grid">',1)
    text = text.replace('placeholder="Unknown"></label>\n <label>Other annual benefits (excluding electricity)', 'placeholder="Unknown"></label></div></div><div class="calc41-block"><h4>Annual cash flow</h4><div class="calc-grid"><label>Other annual benefits (excluding electricity)', 1)
    text = text.replace('placeholder="Unknown"></label>\n <label>Measure lifetime (years, for later analysis)', 'placeholder="Unknown"></label></div></div><div class="calc41-block"><h4>Scenario planning (optional)</h4><div class="calc-grid"><label>Measure lifetime (years, for later analysis)', 1)
    text = text.replace('placeholder="e.g. Line A lighting"></label></div>', 'placeholder="e.g. Line A lighting"></label></div></div>', 1)
    text = text.replace('</div></form>\n <div id="zc-fin-result"', '</div></form></div><aside class="calc41-output" aria-label="Financial screening results"><div class="calc41-subhead"><span>02</span><h3>Investment &amp; returns</h3></div><p>Unknown inputs remain unknown. A zero value is an explicit estimate, not a default.</p><div id="zc-fin-result"',1)
    text = text.replace('<p id="zc-calc-message" role="status" class="small-note"></p>', '<p id="zc-calc-message" role="status" class="small-note calc41-message"></p><p class="calc41-caption">A draft can be saved to your action plan for further review. Incomplete values are carried forward as blank.</p><a href="#plan" class="btn light">See action plan ↓</a></aside></div>',1)
    return text.replace("excluding electricity","excluding modeled energy charge").replace("The electricity charge benefit","The modeled energy charge benefit").replace("Grid factor reference and method","Factor reference and accounting basis").replace("CAPEX &amp; payback","economics &amp; payback")

