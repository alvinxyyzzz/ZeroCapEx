# ZeroCapEx MVP purpose & acceptance (v9.2.1)
Product objective: help industrial facilities with limited data and capital identify relevant real precedents, establish site-specific inputs, compare investments and plan a feasible reduction pathway. APAC-first is an ordering and source-acquisition priority; it is not a claim of validated commercial demand or market representativeness. No paid features, enterprise account management, automatic engineering recommendation, supplier ranking or optimization claim in this release.

| Public surface | User decision it supports | Primary action |
|---|---|---|
| Home | Understand the product in seconds | Explore Action Library |
| Action Library | Find measures in similar equipment/industry and screen economics | Read a case title or select multiple references for shared Action Plan |
| Case evidence (individual pages and archive anchors) | Understand the reported evidence, economics, limitations, original source | Add public reference to Action Plan; find related actions in same filtered library |
| Field guides | Determine site evidence to collect and review before acting | Read requirements, then find related actions; interactive applicability only where a supported screening path exists |
| Action Plan | Build one portfolio with assumptions, owner and cost/reduction data | Add/edit/choose measures; select which are ready for screening |
| Calculators | Quantify energy and economics using the facility's own inputs | Quantify a selected existing action in-place or add a new one |
| MACC | Compare annualized cost, capital efficiency and payback in one currency without double counting | Review held items and compare investments; move to timeline |
| Roadmap | Set baseline/target, schedule actions, compare year-by-year pathway, renewables and alternative assumptions | Model schedule and export scenario results from existing shared actions |
| Sources & Data | Understand coverage, provenance, rights, data limitations | Inspect source register and country coverage; download attributed data |

Application behavior: public estimates are references only, never copied to site inputs. Selecting or adding a case establishes a candidate, not technical applicability. All actions, including archive records, lead to the same Action Plan. Existing case rows can be quantified directly; the calculator updates their original ID and keeps evidence links, rather than duplicating them. No duplicate finder or case-picker in normal Planning Studio navigation. Legacy research bookmarks remain available without replacing canonical Action Library. Committed action rows and live roadmap inputs survive same-tab library navigation using session storage; durable local storage remains explicit via Save on this device. Uncommitted editor/calculator fields and frozen snapshot comparisons are not automatically restored after navigation. No customer data uploaded; avoid sensitive identifiers in shared-browser storage. Exact source links, data SHA, formula/logic and evidence boundaries stay intact. Explicit manual selection and engineering review are still necessary.
