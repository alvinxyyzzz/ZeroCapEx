# Regional evidence: acquisition, attribution and audit

Snapshot: 25 December 2026. These records document factory actions, not recommendations to copy investments or guaranteed savings. An approved or funded action may never be implemented. No outcome is presented here as independently verified. Refer to the individual source register for publication dates, precise reuse terms, credit, and any jurisdiction-specific restrictions.

## Reproduce the Taiwan register extraction

1. Open the Ministry of Environment [carbon fee voluntary reduction public directory](https://carbonfee.moenv.gov.tw/front/reductionpublic/list). Page through the ordinary public results in order; record control number, displayed facility, industry, record type (single or joint) and its detail link. This snapshot found **247 entries across 25 pages**, not all facilities in Taiwan.
2. **60 joint registrations** identify a representative, which is insufficient to assign a measure to a specific factory. Do not distribute that representative’s targets across member sites. Keep joint registrations outside the single-site case count until the underlying member and action relationships can be verified.
3. Open each of the **187 single-site** detail links. Match the company or factory to its directory entry. Read the formally published measure schedule, retaining the action code, short action label, category and four-digit years. Do not harvest applicant attachments, contacts, addresses, diagrams, or full narratives. Accept only table rows with a recognizable year, measure code and name. **Eight** responses did not provide a reliably matched, complete schedule to this extraction. Their registry IDs are retained in the audit metadata for later recheck; lack of an accepted response does not imply an absent plan.
4. Deduplicate using **facility control number + measure code + whitespace-normalized short title**. Hold conflicting codes/titles for review instead of silently merging. Group all distinct plan years under the one measure. This yielded **2,102 action-year rows**, grouped into **1,075 distinct approved measures at 179 individual facilities**. The card year is the first scheduled calendar year, not an implementation year. Regional/system tags are local navigation aids, not new conclusions by the source.
5. Government-approved schedules generally describe actions and timelines without action-specific money, energy or GHG savings. Leave those fields null. **A site target is not a saving for each action**. Attribute the ministry and use the exact plant-specific link. The [ministry declaration](https://www.moenv.gov.tw/announcement/publicdeclare/913.html) distinguishes ministry-owned website content from third-party rights. The import uses normalized public facts, not third-party proposal files.
6. For a refresh, keep the new observation date, previous record IDs and a diff of new, changed, missing and unresolved items before replacing the snapshot. A missing page is not evidence that a project was withdrawn. Government totals announced at other dates or counting joint members are not a denominator for this directory.

## Other case evidence and exclusion rules

- Taiwan [Energy Administration industrial service cases](https://ea03.moeaea.gov.tw/e0405/01/Case/List) are separate from the approved-plan register. Use each detail page and its [data-use declaration](https://ea03.moeaea.gov.tw/e0405/01/Info); read the past-tense implementation evidence and prospective engineering calculation separately. Only keep finance at its stated boundary. For instance an invoice is not proof of metered savings; a cost dash is not zero. EA case 129 was held for inconsistent energy arithmetic. The [open metadata catalogue](https://data.gov.tw/dataset/22245) is an index, not action-level impact evidence.
- Japan METI: locate the printed plant page and numbered improvement in the Tohoku regional editions. Preserve original currencies and years; convert thousands or ten-thousands to unit currency only where the original table specifies that scale. Quote the published payback separately from arithmetic on rounded values. Government [PDL terms](https://www.meti.go.jp/english/other/terms_of_use.html) are not a blanket license to reproduce applicant photos or presentation slides.
- For JCM, separate a project's funding selection, registration, design estimate, later credit issuance and the actual monitoring period. A multi-year credit total is not annual GHG. For studied alternatives, identify the site and whether schemes overlap; modeled cases are not measured outcomes. Keep cost, benefit, currency, period and the estimate/results basis together. An empty numeric field is not a zero. Prefer primary data tables with explicit reuse notices to secondary claims; link only where reuse or facility attribution is unresolved. Do not apply a country-average or transfer a cited case's performance to another plant by default.
- Record sources, locators, years, credit/rights evidence and transformation notes per row or source. Do not redistribute third-party imagery, full articles, restrictions-hidden attachments, authenticated employer material, or confidential contacts. Coverages in this release are selected, uneven and not globally representative.
- QA: each record ID unique; every source reference and locator present; all source-level attribution and reuse fields present; currency and original unit retained; six-month savings not placed in annual metrics; all records false for independent verification. Mutual alternatives and bundled readings are explicitly identified where known. Where a study reports an unexplained inconsistency, mark it rather than fixing or extrapolating.

## Frozen regional subset

**1,127 action records**, **17 source-register entries**, **13 country labels**. Counts: Taiwan 1,086; Japan 11; China 10; Vietnam 4; Thailand 3; Indonesia 2; Bangladesh 2; Malaysia 2; Philippines 2; Portugal 2; Germany 1; South Korea 1; Ireland 1. Singapore has a link-only reference, not a counted case. In the Taiwan figure, 1,075 are approved plans and 11 are separate applied or engineering cases. “Country” identifies where the site is, not the nationality of the source. Stage, cost and quantified impact coverage vary substantially.

SHA-256 of the standalone normalized regional snapshot (not the merged worldwide database): `5efaf50322ebc5aae38681d5a261a2822db99c9a16a8dd8ae6c27001bf1e9e4a`.


## APAC expansion — release 6.1 / data 2.1

The preceding 1,127-record snapshot is preserved as v6 history. The subsequent acquisition adds 256 records and 49 source registrations across 16 markets. Global catalog: 25,787 action or action-package records across 23 markets; U.S. remains the majority. Counts are selected records, not distinct facilities, unique engineering technologies or a complete market census.

New records by market: Australia 12, Bangladesh 5, Cambodia 5, China 99, India 15, Indonesia 5, Japan 35, Malaysia 9, Mongolia 1, Myanmar 1, New Zealand 17, Pakistan 1, Philippines 16, South Korea 2, Thailand 6, Vietnam 27.

Specific primary sources: government project disclosures and audit cases, academic articles, and attributed public programme research. Original grants are not all-in investments; outputs lacking a verified time period, unit, site boundary or individual component attribution remain blank. Sign for additional energy use stays negative in a savings field. Do not sum overlapping bundles or alternatives. Historical funding records do not confirm current implementation. Source-specific rights apply: an explicitly open document may be archived; publicly disclosed uncopyrightable project facts are paraphrased under retained source rights, not a blanket license to rehost original tables or reports. Restricted bulk datasets remain link-only.

**Source release audit**: previous regional SHA-256 5efaf50322ebc5aae38681d5a261a2822db99c9a16a8dd8ae6c27001bf1e9e4a; current full regional SHA-256 82e2406d5fa8525d2120e46489a42231e12f2ff5b4b5aa0c91ab4be07877ec5d. All previous source records retain identifiers and facts; candidate IDs and normalized facility/title combinations screened for duplicate actions. Exact source URL, locator, attribution and release year remain visible.

**New original public source downloads** (not all sources were downloadable or eligible for whole-file copies):
- in-paper18_correct.pdf (IN-PAPER18) — 899661 bytes; SHA-256 b609a64419d751caa5ef1bd3b4be6d4cc0d623ee420be7099506c6f0b0ba1833.
- bd-garment22_correct.pdf (BD-RMG22) — 2520470 bytes; SHA-256 f706970bee2f28b1448024c042b2704eeee5b9d5665718900a2c4175c2c1b023.
- cn-dye26.pdf (CN-YF26) — 12761722 bytes; SHA-256 6a60037268e9aa7f3a21cd7de66b83dd8fe28b4fa261ea903391ebbfe8731b0d.
- cn-petro19.pdf (CN-PETRO19) — 5235250 bytes; SHA-256 64599282f2909c9be14d492ebacd709d0632572acecb2a7970de771757feb9cc.
- pk-auto20.pdf (PK-AUTO20) — 7375079 bytes; SHA-256 022b253b3eb6755fc0e71245df68f84c680e364f9d8a2d4b44e7b6fe4e8cbc83.
- in-flex15.pdf (IN-FLEX15) — 275273 bytes; SHA-256 4dc77d17ca95ba87b3e8250198c57365920ef9c0883083e52a796196470e9dcc.
- cn-refinery23.pdf (CN-SH-REF23) — 2731875 bytes; SHA-256 c6e01e75bf5c22f3a9ef60c58c9d968578e549065decd64265188c4e12793a64.
- cn-steam24.pdf (CN-ZJK24) — 1663866 bytes; SHA-256 7415caae3024649ff4d6ee517f970b79b70a0e57563566c8b2fd61234e67592b.
- NZ-eeca-annual-2016.pdf (NZ-EECA-AR16) — 7233869 bytes; SHA-256 63bca52c4c8a5fdf23e294761769894ee05eefa71bfabe2f626dfaa9162420a6.

See the catalog `coverageReview` and `release61` metadata for held markets, discovery routes, per-stage counts and tranche checksums. All current case links retained; no changes made to private site workspace data.

## China provincial review — v6.2 / data 2.2

The previous 109 China records are preserved. This targeted pass searched all 31 mainland provincial-level jurisdictions, added 339 selected site action/package records and 97 source registrations. China now has 448 records, global catalog 26,126. This is **not** an exhaustive census. Every jurisdiction has a review log: query/source, disposition, admitted IDs or explicit reason for no inclusion.

Province-classified records use physical-site evidence only. Previous records without a sufficiently specific published location remain 'Not established'. Additional previous source locations are stored in a separate cited metadata mapping, not as duplicate action rows.

| Province | New records | All source-located records |
|---|---:|---:|
| Anhui | 14 | 14 |
| Beijing | 11 | 12 |
| Chongqing | 5 | 5 |
| Fujian | 55 | 55 |
| Gansu | 5 | 5 |
| Guangdong | 33 | 34 |
| Guangxi | 4 | 4 |
| Guizhou | 4 | 4 |
| Hainan | 7 | 7 |
| Hebei | 8 | 9 |
| Heilongjiang | 6 | 6 |
| Henan | 7 | 8 |
| Hubei | 8 | 10 |
| Hunan | 25 | 25 |
| Inner Mongolia | 3 | 3 |
| Jiangsu | 27 | 28 |
| Jiangxi | 7 | 7 |
| Jilin | 4 | 4 |
| Liaoning | 18 | 22 |
| Ningxia | 4 | 4 |
| Qinghai | 5 | 5 |
| Shaanxi | 1 | 1 |
| Shandong | 18 | 25 |
| Shanghai | 11 | 11 |
| Shanxi | 4 | 4 |
| Sichuan | 3 | 3 |
| Tianjin | 5 | 5 |
| Tibet | 7 | 7 |
| Xinjiang | 3 | 3 |
| Yunnan | 4 | 4 |
| Zhejiang | 16 | 21 |
| Not established | 7 | 93 |

Original guidance, tender or funding plans, assessments and reported implemented results are kept distinct. Published national/provincial databases and case guides are selectively cited: where full-document reuse was not authorized, only short original action descriptions and public factual fields are recorded. No private client资料, employee contact details, proprietary templates or raw reports containing personal data. A zero stated project investment does not imply zero labor or lifecycle expense; no blank was set to zero. CNY costs are nominal at source date. Negative extra electricity is not changed to a saving. Inconsistent or package-level amounts are held or marked with source context.

Prior regional SHA-256 82e2406d5fa8525d2120e46489a42231e12f2ff5b4b5aa0c91ab4be07877ec5d; current regional SHA-256 b53c804b24540bd5628e6a6be5748eb129074ce5da4ac29a0c25a15982e4d85d. Original records verified unchanged, source-specific facts/currencies and identifiers preserved. Province query and source ledger appear in `provinceReview`; earlier location citations in `legacyProvinceEvidence`; acquisition metrics in `release62`.

Final location review: One MIIT boiler project names a producer group, not a physical site; it remains discoverable under Not established. Henan has 8 located records, and China has 93 with unestablished province. No total case or source count changed.
