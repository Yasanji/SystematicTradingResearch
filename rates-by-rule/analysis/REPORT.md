# Do on-chain lending markets price tail risk? Results for review

Sample: 277 Morpho Blue markets whose borrowing ever exceeded $10m, on 14 chains, with 140 collateral tokens in seven classes; 138,815 market-days (January 2024 to December 2026) and 2,531 market-months with ex-ante charges (January 2025 to December 2026). Every number below was printed by code in this analysis; files are named where they hold the rows.

## 1. Institutional setting

Every market uses Morpho's AdaptiveCurveIRM, one deployment per chain; Morpho's documentation confirms it is the only governance-approved rate model. Borrow rates therefore respond to utilisation alone, and collateral risk can enter only through the liquidation threshold (LLTV) and through the quantities that lenders and vault curators supply.

## 2. Realised losses

Of $1.25bn of bad debt reported by the API, $1.24bn sits in 24 markets with implausible sizes or rates: oracle failure, exploits or data artefacts. In the 277-market sample, bad debt totals $2.25m across 65 markets, of which $2.24m comes from five events over $10k: a Resolv RLP depeg ($1.18m), PEPE and Mog price falls ($0.73m together), an unpriced sNUSD collapse ($0.29m) and Renzo's April 2024 ezETH depeg ($0.04m). The last two are flagged as ambiguous. Large depegs also occurred without bad debt, among them USR, which fell from 1.00 to 0.12 over ten days in March 2026.

`../data/bad_debt_events.csv`

## 3. Ex-ante charges and what followed

Charges follow the method of the companion paper: expected three-day gap loss at the liquidation threshold, plus a 10% cost of capital on each market's marginal 99% expected shortfall and a bucketed systemic surcharge, re-estimated each month from earlier data only. A three-day window is used because the API's daily prices lag (their three-day returns correlate 0.88 with DefiLlama for BTC and 0.93 for ETH, against 0.65 and 0.84 at one day).

| Test | Result |
| --- | --- |
| Charge vs realised gap loss over the next three months (mean monthly Spearman) | 0.28 (t = 8.28, 24 months) |
| Past three-month realised loss vs the next three months | 0.23 (t = 2.95) |
| Borrow rate vs charge (mean monthly Spearman) | -0.48 (t = -30.70) |
| Borrow rate vs realised loss over the next three months | -0.09 (t = -4.26) |
| Borrow rate on log charge, month x loan and chain fixed effects | -0.66 (t = -1.87) |
| The same with collateral-class fixed effects | -0.02 (t = -0.05) |
| Bad debt within three months: top charge quartile vs the rest | 10.2% vs 5.4% of market-months |

![Ex-ante charges and borrow rates by collateral class](../paper/figures/fig_rates_vs_charges.png)

Ex-ante risk charges (a) and average borrow rates (b) for 265 markets, one point per market, bars at class medians. Charges are highest for BTC, ETH and other volatile tokens; BTC and ETH borrowers pay the lowest rates. The market-level rank correlation between rate and charge is -0.46.

## 4. Do quantities price the risk instead?

| Margin | Result |
| --- | --- |
| LLTV at launch on the collateral's ex-ante 1-in-100 three-day fall | -0.0057 per point (t = -4.31, 265 markets) |
| Next-month supply growth on log charge, within class | -0.005 (t = -0.26) |
| Curator allocation growth on log charge, same vault and month, within class | -0.028 (t = -1.64, 101 vaults) |
| Placebo: past supply growth on the charge three months ahead | -0.06 (t = -0.71) |
| USR collapse: vault portfolio share in 21 other synthetic and yield dollar markets, +/-45 days | +7.1 points (t = 1.28); +9.1 (t = 1.95) at +/-30 days; +5.1 (t = 0.92) at +/-60 days |

LLTV is the one margin that responds to tail risk. Lenders and curators do not move money away from riskier markets within a class, and after USR collapsed curators did not cut their exposure to similar collateral; their shares in those markets were already rising before the shock, so this is weak evidence of no response, not a causal estimate.

## 5. Borrowers

Borrowers keep a cushion to liquidation that rises much less than one for one with their collateral's tail risk.

| Specification | Elasticity of cushion to tail risk | t-test against 1 |
| --- | --- | --- |
| Month x loan and chain fixed effects, equal weight | 0.37 | -11.25 |
| The same, debt-weighted | 0.44 | -10.00 |
| Adding class fixed effects, rate and utilisation, equal weight | 0.21 | -16.4 |
| The same, debt-weighted | 0.15 | -20.1 |
| Independent recheck, interacted month x loan x class x chain cells | 0.12 | |

![Borrower cushion against collateral tail risk](../paper/figures/fig_cushion_vs_tail.png)

Debt-weighted median cushion to liquidation against the collateral's ex-ante 1-in-100 three-day fall, 2,146 market-months, log scales. The fitted slope is 0.45; full adjustment would be 1.

Liquidations rise with a market's own collateral fall (t = -2.2). Net deleveraging follows falls in peer collateral of the same class (t = -2.88 with market fixed effects), but the effect disappears once day fixed effects are added (t = 0.74), so it reflects market-wide down days and no class-specific crowding is identified.

## 6. Robustness

All headline results hold when the largest market (Base cbBTC, 88,395 positions), each of the four largest chains, tokens with under 180 days of their own prices, or the quarter of the USR collapse are left out, and for a cost of capital of 6% or 14%. The rate regression is the weakest result throughout (t between -0.77 and -2.20). A recheck written separately and run in a fresh process reproduces the two rank correlations exactly.

`../data/robustness_main.csv`

## 7. Limits

Borrow rates and health factors are measured from daily API snapshots, which lag and miss intraday moves. Health factors use market prices, while some oracles price at the peg, so about 8% of synthetic-dollar market-months show a median below 1 and are left out of the cushion tests. Incentive points paid to lenders are not in the archive, so the paper cannot test whether they explain why quantities ignore risk. Causal claims rest on timing and on the rate model's design, not on randomisation.

## 8. For you to decide

1. Which results carry the paper: the inverse rate-risk relation and the borrower under-adjustment are the strongest; LLTV as the margin that prices risk is a clean institutional result; the curator and crowding nulls are supporting.
2. How to frame the USR test given its pre-trend: as descriptive evidence of no flight, or move it to an appendix.
3. Positioning against the companion paper, Charging for Risk, and the DeFi literature on liquidations and exploits.
