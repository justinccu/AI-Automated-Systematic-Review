# Gate 0 report (PROTOCOL.md, section 2)

## Drift on 100 dev records

| Agent | rerun ok | agree with T9 cache | changed records |
|---|---|---|---|
| first_gate0 | 100/100 | 100/100 (threshold 95) | - |
| c2_gate0 | 100/100 | 94/100 (threshold 85) | CD008892/12014769: include->exclude; CD009175/11176567: exclude->include; CD009175/16506088: exclude->include; CD010296/544703: exclude->include; CD012009/26117433: include->exclude; CD012216/26422359: include->exclude |

## Intervention smoke test

| Review | agent | parse ok | include rate, random candidates | include rate, TA-eligible |
|---|---|---|---|---|
| CD011140 | first | 52/52 | 2/50 | 2/4 |
| CD011140 | c2_second | 52/52 | 2/50 | 2/4 |
| CD012342 | first | 56/56 | 0/50 | 3/6 |
| CD012342 | c2_second | 56/56 | 0/50 | 0/6 |
| CD012120 | first | 56/56 | 1/50 | 1/7 |
| CD012120 | c2_second | 56/56 | 1/50 | 0/7 |

Parse success: 328/328 = 100.0% (threshold 98%)

## Ten stated reasons (seed 2026)

- CD011140 / c2_second / PMID 15134116: **exclude**. This study involves phakic refractive lens and iris-claw lens implantation in myopic patients, not the implantable miniature telescope for age-related macular degeneration.
- CD012342 / c2_second / PMID 10828863: **exclude**. The study involves patients receiving high-dose chemotherapy and stem cell transplantation, which is explicitly excluded by the review's selection criteria.
- CD012120 / first / PMID 26554413: **exclude**. The title indicates a case of unilateral shoulder weakness in a military recruit, not a randomized or quasi-randomized trial of physical exercise training in people with genetically confirmed SMA type 3.
- CD012120 / first / PMID 28120463: **exclude**. This is a case report of McArdle disease (PYGM mutation), not an RCT or quasi-RCT of physical exercise training in SMA type 3, so it clearly fails the study design and population criteria.
- CD011140 / c2_second / PMID 10485555: **exclude**. The record describes a nonrandomized trial of pars plana vitrectomy for retinal detachment, which does not involve the implantable miniature telescope or age-related macular degeneration and does not meet the RCT/quasi-RCT design criterion.
- CD012342 / first / PMID 15452914: **exclude**. This is a survey of physician practices, not a controlled study comparing therapeutic versus prophylactic platelet transfusion policies, and it concerns pediatric oncology patients rather than the eligible bone marrow failure population.
- CD012120 / c2_second / PMID 25597614: **exclude**. The study is not a randomized controlled trial or quasi-RCT, as it appears to be a single-group feasibility study without a comparator, failing the study design criterion.
- CD012120 / c2_second / PMID 28120463: **exclude**. The record describes a case report of two patients with McArdle disease (PYGM mutation), not an RCT or quasi-RCT of physical exercise training in people with SMA type 3.
- CD012120 / c2_second / PMID 18379217: **exclude**. The study involves healthy males with immobilization-induced disuse atrophy, not participants with SMA type 3, so it clearly fails the population criterion.
- CD012342 / c2_second / PMID 9806109: **exclude**. The study focuses on abciximab (an antiplatelet drug) in patients with ischaemic heart disease undergoing coronary revascularisation, not on platelet transfusion policies in people with congenital or acquired bone marrow failure disorders.

## Verdict

- first_gate0: PASS (100/100)
- c2_gate0: PASS (94/100)
- smoke parse: PASS
