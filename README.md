# European Corporate Credit Research
**Taha Chouk | Quantitative Finance Lab - Project 06**

A comparative, reproducible credit research case study of Ryanair and easyJet. It separates reported FY26 leverage and liquidity indicators from five-year no-refinancing scenario sensitivities grounded in their annual reports and contractual debt/lease schedules.

![Credit analysis](results/credit_stress.svg)

## Reproduce

    py -3.12 -m pip install -r requirements.txt
    py -3.12 -m unittest -v
    py -3.12 run.py

Source data and all assumptions are included; no API or network required. See [credit committee memo](CREDIT_MEMO.md) and [primary sources](data/SOURCES.md).

## FY26 reported-input analysis

| Metric | Ryanair (EUR m) | easyJet (GBP m) |
|---|---:|---:|
| EBIT + D&A (EBITDA) | 3,747.6 | 891.0 |
| EBITDA margin | 24.11% | 8.30% |
| Gross lease-inclusive debt / EBITDA | 0.40x | 3.19x |
| Net cash including relevant investments | 2,085.5 | 268.0 |
| EBIT / gross reported finance charges | 62.81x | 0.51x |
| Cash / next-year contractual debt and lease service | 2.84x | 9.57x |
| Total reported undiscounted debt and lease obligations | 1,542.0 | 3,138.0 |

The last measure includes contractual interest and is not the carrying value of debt. The two companies report in different currencies with March and September year-ends; ratios are compared, nominal amounts are not combined.

## Five-year sensitivity methodology

- Start from FY26 reported revenue, fuel expense, cash, debt, EBIT and D&A. Derive other cash operating costs as revenue less fuel and EBITDA.
- Model three transparent demand/fuel/cost scenarios. The year-one revenue / fuel price / other operating cost inflation assumptions are +2%/+2%/+2% (base), -10%/+20%/+4% (adverse), and -20%/+35%/+6% (severe). Later assumptions are in data/scenarios.csv.
- Revenue growth also proxies volume change in fuel expense; other operating costs have assumed 60% variable sensitivity to that growth plus the scenario inflation. D&A and cash PPE grow 2% annually. Cash tax is 10% or 25% of positive modeled EBIT; incremental working capital equals 3% of the revenue change. These are assumptions, not empirically fitted parameters.
- Cash flow available for debt service (CFADS) = EBITDA less modeled tax, cash PPE and working capital. Subtract reported contractual debt/lease principal and interest once. Debt service coverage is CFADS / contractual service. Negative CFADS is not positive coverage.
- Starting usable gross cash receives a hypothetical 10% haircut. No refinancing, new debt, new leases, equity issuance, dividend distributions, interest on cash or liquidity facilities. A negative cumulative cash proxy signals an **illustrative funding gap on these assumptions**, not company insolvency or a predicted cash balance.
- easyJet's years 3-5 aggregate is spread evenly; Ryanair's remaining amount after year 4 is assigned to year 5 conservatively. easyJet's beyond-five-year obligations remain outside this horizon. The actual disclosed buckets are retained separately.

## Outcomes in the illustrative no-refinancing model

| Company | Scenario | Year 1 DSCR | Year 5 cash proxy (local m) |
|---|---|---:|---:|
| Ryanair | Base | 1.17x | 7,469.8 |
| Ryanair | Adverse | -0.02x | 1,392.3 |
| Ryanair | Severe | -0.96x | -8,346.4 |
| easyJet | Base | -1.88x | -4,747.9 |
| easyJet | Adverse | -4.79x | -8,754.9 |
| easyJet | Severe | -6.98x | -14,583.9 |

The negative easyJet base-case figure reflects mechanically extending weak FY26 economics and capex without refinancing or management responses. It is not a forecast of the business or its actual financing position. Ryanair's large next-year debt service should be considered alongside its stronger earnings; easyJet's lower next-year maturities explain its higher near-term cash coverage. Neither indicator alone is a sufficient credit assessment.

## Files

- data/credit_inputs.csv: reported fiscal-year inputs plus disclosed/allocated maturity schedule.
- data/reported_maturity_buckets.csv: as-reported debt/lease cash flow groupings.
- data/scenarios.csv: explicitly hypothetical scenario assumptions.
- results/reported_credit_metrics.csv, results/scenario_results.csv, results/credit_stress.svg.
- CREDIT_MEMO.md: comparative qualitative risk discussion.
- test_credit.py: 11 passing numerical and validation checks.

## Scope limitations

This model does not incorporate contractual purchase obligations beyond cash PPE, full working capital, actual covenants, facility drawdowns, hedges, actual current ratings, or market bond spreads. Its historical as-of point is FY26; it is not a live credit assessment. No specific buy, sell, hold, risk grade or agency rating is issued.
