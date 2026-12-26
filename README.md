# ZeroCapEx · factory action library and roadmap studio

[Use the public product](https://alvinxyyzzz.github.io/ZeroCapEx/) · [Facility cases](https://alvinxyyzzz.github.io/ZeroCapEx/actions/) · [Decision workspace](https://alvinxyyzzz.github.io/ZeroCapEx/workspace/#roadmap) · [Sources and limitations](https://alvinxyyzzz.github.io/ZeroCapEx/sources/#regional-coverage)

What can a factory supplier do with limited investment, and when will it matter? ZeroCapEx is a free, APAC-focused research and planning tool. A source's number is not the user's number. Evidence, site assumptions and modeled outcomes stay separate.

## Find and interpret evidence

The 7.0 interface rebuild keeps the 6.2 evidence release intact. The industrial editorial design brings facility cases and editorial field guides under one Action Library. Find a published plan or assessment by market, sector, system, evidence stage, or presence of cost or impact data. Distinguish operational reviews from equipment changes using explicitly title-based screening tags; an unclassified measure is not ranked below others. The budget ceiling compares figures in the same reported currency only. Source links, publication locators, limitations and unknown values stay visible.

The current expanded release contains 26,126 selected records across 23 markets (not unique factories). Version 6.2 adds 339 China action and package records from 97 documented source collections; 448 total China entries. The province-level review covers all 31 mainland jurisdictions with 93 records still unlocated at province level.; see [regional acquisition, source terms and reconciliation](REGIONAL_PROVENANCE.md). U.S. assessments remain the majority. Taiwan's 1,075 measures are approved plans, not verified results; omitted action-level costs and reductions remain unknown. Source-specific attribution and terms are retained.

## Compare, model, decide

Select facility cases into a research shortlist. No numbers transfer automatically. In the decision workspace, add local investment and operating inputs, screen applicability, and compare marginal abatement cost (MACC). Build a year-by-year roadmap with separate start and completion, partial first-year effect, lifetime and overlap adjustments. Compare pathways with a baseline and target for absolute GHG, electricity or activity intensity. Model renewable-electricity purchases against electricity demand remaining after efficiency. Market-based emissions change only with a valid user-defined assumption; buying a certificate does not physically save electricity. Procurement options are research pointers, not eligibility determinations. A result is a scenario, not a verification, procurement advice or savings guarantee.

Data inputs are client-side. Saving is explicit to the browser; clearing removes that saved workspace. Public search/bookmark parameters and public source-reference IDs do not contain private site numbers. The application has no account, telemetry or facility upload endpoint. Access via the stable URL; no version query needed.

## Build and validation

Python 3 standard library; Node.js for tests. Run `python3 rebuild.py`, `python3 validate.py`, `node qa_decision.cjs`, and `node qa_roadmap6.cjs`. The rebuild checks pinned source checksums, unpacks the source archive and regional supplement, then produces the static publish directory. GitHub Actions additionally exercises actual Chrome (desktop and mobile viewport, keyboard, reduced motion, case-to-plan navigation, local save/clear, clean URL migration) before deploying to Pages and probing production. Only current content-hashed assets are published; old public routes and case IDs remain valid.

Design references: [Our World in Data](https://ourworldindata.org/energy) for legible provenance and coverage, [CarbonChain scenario analysis](https://www.carbonchain.com/scenario-analysis) for separating actions from modeled outcomes, and [Linear's redesign account](https://linear.app/now/how-we-redesigned-the-linear-ui) for focus. The illustration and product implementation are original. Source authors remain credited and no endorsement is implied.

## Interface 7.0 — industrial editorial

The new product entrance uses warm paper, deep ink, indigo and signal-orange; the factory/roadmap illustration is conceptual, not a graph of actual savings. Find / Screen / Plan forms a progressive navigation model. The library uses an expandable market directory, and all analysis, source and evidence screens share the analytical light interface. No external fonts, images, new telemetry or changes to data or calculation rules. Visual references: [Linear](https://linear.app/) (workflow hierarchy), [Stripe](https://stripe.com/) (product-led value and evidence), [Watershed](https://watershed.com/) (climate action and traceability), and [Electrified Thermal](https://electrifiedthermal.com/) (industrial process communication). No third-party visual assets are reused.

## Interface 7.1 — Factory Atlas

The original 2D pixel factory includes three live equipment shortcuts (compressed air, boilers and steam, lighting) into the full public action library. The mascot Pip is decorative, not an AI assistant or an engineering simulation. Sprite artwork uses crisp vector rectangles and local CSS; no third-party game assets or tracking. Game-inspired pressed states and station markers preserve the practical accessibility and analytical focus of the previous interface.

## Interface 8.0 — business-aligned product architecture (2026-12-26)

**Phase 1 — Open Action Library**: free and APAC-first global evidence search, field guides, similar-facility lookup, evidence-gap screening and research references. The public pinned evidence release is unchanged (26,126 records, 23 markets, 17 field guides); a record is not a unique factory or verified reduction. All investment levels remain in the research corpus. Low/no capital is a discovery preference, not a claim that all-in implementation is free.

**Phase 2 — Decarbonization Planning Studio**: one shared Action Plan Manager and three connected tools:

* **Calculator Hub** — compare equivalent electricity, lighting, compressed-air, and same-carrier thermal / fuel / purchased-steam inputs; document screening versus engineering evidence, conversion basis and factors; link the calculated action to the shared register. Recalculating and explicitly updating the linked action preserves its identity and timeline, holds it for overlap review, and refreshes MACC/Roadmap.
* **MACC & investment efficiency** — traditional annualized net cost per tCO2e; separately show upfront investment per lifetime tonne, lifetime kgCO2e per currency unit, and simple payback. Manual budget and payback preference checks are not a mathematical optimization algorithm. A zero upfront investment has no kg-per-currency ratio.
* **Roadmap & scenarios** — scope-compatible base total, compound growth or historical flat/linear BAU, absolute/intensity/electricity/contractual targets, move implementation years with a timeline and accessible buttons, annual investment/benefit/OPEX and physical yield. Explicit on-site self-consumption is separated from residual off-site contractual procurement; never generate credits for the same electricity twice. Up to three frozen local, session-only snapshots can be compared to the live scenario. Export annual CSV and a JSON report with input assumptions, sources and calculation outputs; save only on explicit request.

Model limitations: screening, not a verified engineering assessment or inventory. Growth holds intensity constant absent action, not an industry forecast. Scope breakdown inputs define the baseline only; the engine does not allocate site totals across scopes without evidence. On-site generation is modeled as full-year self-consumed production from commissioning, with no degradation/export revenue. Scope 3/sourcing scenarios, mathematical constrained optimization, multi-site portfolios, third-party service marketplace and polished report/PDF automation are future validation candidates, not current features. Pilot with real authorized factory data and measure time-to-useful-plan, repeated usage and willingness to pay before monetizing. No employer datasets or customer information are embedded; no analytics or private-site uploads are added.
