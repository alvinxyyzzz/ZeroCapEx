"""User-supplied scenarios, not equipment instructions."""
def markup(pre):
    return '''
<section class="decision-panel calc-panel" id="calculate" aria-labelledby="engineering-title">
 <div class="kicker">CALCULATORS / ENERGY &amp; CARBON</div><h2 id="engineering-title">Energy &amp; carbon calculator</h2>
 <p>Compare annual electricity or fuel/thermal energy across the same equipment boundary and equivalent service or production. Enter your own measured values or scenario assumptions; historical case savings are not site predictions.</p>
 <p class="small-note" id="zc-linked-context" hidden></p><form id="zc-calc-form" class="calc-form" novalidate>
 <label>Evidence mode<select id="zc-evidence-mode"><option value="quick">Quick screening · user estimates</option><option value="engineering">Engineering assessment · documented inputs</option></select></label><p class="small-note">Both use transparent equations. Quick estimates are assumptions, not verified values; use documented comparable inputs for an engineering assessment.</p><label>Screening method<select id="zc-method"><option value="energy">Annual metered or scenario electricity</option><option value="lighting">Lighting operating-hours scenario</option><option value="air">Compressed-air electricity scenario</option><option value="thermal">Fuel / steam / thermal energy comparison</option></select></label>
 <label>Measure name<input id="zc-measure-title" type="text" maxlength="120" placeholder="e.g. Lighting schedule"></label>
 <label>Boundary and measurement notes<input id="zc-boundary" type="text" maxlength="400" placeholder="Equipment, period, production, source"></label>
 <label class="calc-check"><input id="zc-matched" type="checkbox"> I have compared equivalent service, boundary and annual basis. This is a screening comparison; implementation requires site approval.</label>
 <div id="zc-energy-fields" class="calc-grid">
 <label><span id="zc-base-label">Baseline annual electricity</span><input id="zc-base" type="number" min="0" step="any" placeholder="Unknown"></label>
 <label><span id="zc-after-label">Scenario annual electricity</span><input id="zc-after" type="number" min="0" step="any" placeholder="Unknown"></label>
 <label>Unit for both<select id="zc-energy-unit"><option value="kWh">kWh/year</option><option value="MWh">MWh/year</option></select></label>
 </div>
 <div id="zc-thermal-fields" class="calc-grid" hidden><label>Fuel / thermal carrier<input id="zc-carrier" type="text" maxlength="100" placeholder="e.g. natural gas, purchased steam"></label><label>Input basis<select id="zc-thermal-basis"><option value="energy">Annual energy (kWh/MWh)</option><option value="quantity">Annual physical quantity × conversion</option></select></label><label>Quantity unit (if selected)<input id="zc-quantity-unit" type="text" maxlength="30" placeholder="e.g. Nm³, kg, t"></label><label>Energy conversion (kWh per quantity; LHV/HHV or steam basis)<input id="zc-conversion" type="number" min="0" step="any" placeholder="User supplied"></label></div><div id="zc-light-fields" class="calc-grid" hidden>
 <label>Documented total lighting input power (kW)<input id="zc-power" type="number" min="0" step="any" placeholder="Unknown"></label>
 <label>Baseline operating hours/year<input id="zc-base-hours" type="number" min="0" max="8784" step="any" placeholder="Unknown"></label>
 <label>Scenario operating hours/year<input id="zc-after-hours" type="number" min="0" max="8784" step="any" placeholder="Unknown"></label>
 </div>
 <p id="zc-method-note" class="small-note"></p>
 <hr><div class="calc-grid"><label>Currency<select id="zc-currency"><option>USD</option><option>TWD</option><option>CNY</option><option>EUR</option><option>GBP</option><option>INR</option><option>JPY</option><option>VND</option><option>SGD</option><option>MYR</option><option>THB</option><option>KRW</option><option>AUD</option><option>CAD</option><option>IDR</option><option>PHP</option><option>HKD</option></select></label>
 <label><span id="zc-tariff-label">Electricity tariff (currency/kWh)</span><input id="zc-tariff" type="number" min="0" step="any" placeholder="Optional"></label>
 <label><span id="zc-factor-label">Electricity emissions factor (kg CO₂e/kWh)</span><input id="zc-factor" type="number" min="0" step="any" placeholder="Optional"></label></div>
 <div class="calc-grid"><label>Tariff reference and date (optional)<input id="zc-tariff-source" maxlength="160" placeholder="Tariff period and evidence reference"></label><label>Emission factor source, year and basis (optional)<input id="zc-factor-source" maxlength="160" placeholder="Grid factor reference and method"></label></div><p class="small-note">Use a factor appropriate to location, year and accounting basis. Tariff estimates cover energy charges only; demand charges, taxes and incentives are excluded.</p><button class="btn" type="submit">Calculate scenario</button>
 </form><div id="zc-eng-result" role="status" aria-live="polite" class="calc-metrics"></div>
</section>
<section class="decision-panel calc-panel" id="finance" aria-labelledby="finance-title">
 <div class="kicker">CALCULATORS / ECONOMICS</div><h2 id="finance-title">Economics, OPEX &amp; payback</h2>
 <p>Enter your costs and other benefits in the chosen currency. Use explicit zero only when known to be zero. Blank means unknown.</p>
 <form id="zc-finance-form" class="calc-form" novalidate><div class="calc-grid">
 <label>Equipment CAPEX<input id="zc-equipment" type="number" min="0" step="any" placeholder="Unknown"></label>
 <label>Other upfront costs<input id="zc-other" type="number" min="0" step="any" placeholder="Unknown"></label>
 <label>Other annual benefits (excluding the energy charge above)<input id="zc-benefits" type="number" min="0" step="any" placeholder="Unknown"></label>
 <label>Additional annual recurring costs<input id="zc-recurring" type="number" min="0" step="any" placeholder="Unknown"></label>
 <label>Measure lifetime (years, for later analysis)<input id="zc-life" type="number" min="0.01" max="100" step="any" placeholder="Optional"></label>
 <label>Overlap group (optional)<input id="zc-overlap" type="text" maxlength="80" placeholder="e.g. Line A lighting"></label></div>
 <p class="small-note">Net annual cash benefit = energy charge change + other annual benefits − recurring costs. Payback = all upfront costs ÷ positive net annual cash benefit. Zero equipment purchase does not necessarily mean zero all-in cost. Simple payback excludes discounting, financing and taxes.</p>
 <div class="calc-actions"><button class="btn" type="submit">Update economics</button><button class="btn light" type="button" id="zc-add-scenario">Add scenario to action plan →</button><button class="text-btn" type="button" id="zc-calc-reset">Clear inputs</button></div></form>
 <div id="zc-fin-result" role="status" aria-live="polite" class="calc-metrics"></div><p id="zc-calc-message" role="status" class="small-note"></p>
 <p class="small-note">Screening only: these estimates are not verified savings, equipment settings, engineering approval or investment advice. Refer to the responsible engineer for safe operation and validation, especially for production, lighting quality and compressed-air service.</p>
</section>'''

