# ZeroCapEx · Industrial Energy Atlas
ZeroCapEx is a free, public, source-attributed research library of facility-level energy assessment actions and standardized best-practice screening briefs. No account, private data, customer originals, subscriptions or tracking.

- **2.0 interface / 1.1 evidence release**: 3,008 curated entry records plus 21,396 supplemental recommendations, 24,404 total across five countries; 16 practice briefs, six attributable licensed sources. 24,382 US assessment recommendations predominate; facility IDs and alternative scenarios are not distinct factories. Use the [public site](https://alvinxyyzzz.github.io/ZeroCapEx/), the Sources & data view, and the release manifest.
- Filter by country, sector, system, energy resource, nominal USD investment bands, capital component evidence, implementation status, payback, GHG availability and more. Reported estimates are not actual/verified outcomes or transferable savings. Never treat missing amounts as zero. The original study's no-equipment-capital category is different from zero all-in cost. This is not engineering or investment advice.
- Reuse attribution is mandatory. Each record has an original source, version, record/table locator, changes and its own license. The third-party source material remains licensed under its respective source terms. No blanket claim to own or relicense third-party data is made.

## Rebuild and maintain
Python 3 (standard library only) / Node.js for syntax validation.
Run `python3 rebuild.py` then `python3 validate.py` and `node --check app.js`. The build validates the pinned input archive and all input-file SHA-256 hashes. It generates `dist/` (only this directory is public-facing), including individual browsable featured cases, 256 stable archived record blocks, practice briefs, data and attribution, sitemap and manifest. No source key, external data fetch, backend or paid service needed.
Run a new release through the source license/attribution, data QA and customer/privacy check before merging. Preserve published identifiers and original snapshots; distinguish assessment vs implemented vs measured. No employer records or confidential source IDs belong in this repository. Use explicit immutable snapshot and checksums. Published GitHub Pages URL is the base path; `python3 rebuild.py https://another-host/project` regenerates links and canonical/sitemap values. Site build/deploy is the GitHub Actions workflow on main.
GitHub Pages project sitemap lives at `/ZeroCapEx/sitemap.xml`; host-level robots.txt is outside this repository's control. Discovery and indexing are not guaranteed.
The root README and source code are project work; all research data and article-derived fields retain source authorship and terms.

## Design decisions
- [Linear's UI redesign](https://linear.app/now/how-we-redesigned-the-linear-ui): focused workspace, consistent structure, legible density.
- [Our World in Data's visualization redesign](https://ourworldindata.org/redesigning-our-interactive-data-visualizations): sortable research data and visible provenance.
- [Apple's design principles](https://developer.apple.com/design/human-interface-guidelines/design-principles) and [WCAG 2.2](https://www.w3.org/TR/WCAG22/): meaningful hierarchy, responsive layout, familiar controls, visible focus, understandable text and labels.
Apply these as inspirations, not copies, endorsement or claims of certification. Initial desktop hierarchy emphasizes query, active scope, filters and evidence rows; mobile stacks the rows without losing source units, investment or status. No charts that aggregate incomparable units or imply geographic representativeness.
