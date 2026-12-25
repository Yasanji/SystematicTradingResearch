# Rates set by rule

Code and data for *Rates Set by Rule: Tail Risk, Contract Terms and Borrower Buffers in On-Chain Lending* (working paper, December 2026). The paper is [`Ratnaike_Rates_Set_by_Rule.pdf`](Ratnaike_Rates_Set_by_Rule.pdf), and its LaTeX source and figures are in [`paper/`](paper/).

On the Morpho Blue lending protocol every market sets its borrow rate with the same utilisation-based rule, which ignores the collateral. The paper uses 277 markets on 14 chains and 215,329 borrower histories to ask where collateral tail risk is priced: in rates, in liquidation thresholds, in lenders' and curators' allocations, or in borrowers' own buffers. It is an empirical companion to [*Charging for Risk*](../charging-for-risk/), which sets out the risk-based charge used here.

## Folders

| Folder | What it holds |
| --- | --- |
| `analysis/` | The analysis notebook with recorded outputs, the independent recheck script, the first results report (superseded by the paper) and the package lock |
| `data/` | Intermediate data that the tables and figures are built from |
| `paper/` | LaTeX source and figures |

## Raw data

The raw archive of the Morpho Blue API (markets, daily market history, liquidations, borrow, repay and collateral ledgers, borrower positions and vaults), taken on 25 December 2026 before the API's retirement on 31 January 2027, is on the [`morpho-archive`](https://github.com/Yasanji/SystematicTradingResearch/tree/morpho-archive) branch of this repository, with the scripts that pulled it, a README and checksums.

## Data files

| File | Contents |
| --- | --- |
| `markets_sample.csv` | The 277 sample markets: assets, LLTV, chain, collateral class and peak borrowing |
| `clean_panel.parquet` | Market-day panel: rates, utilisation, balances, collateral prices in loan units and three-day returns |
| `charges_monthly.parquet` | Ex-ante risk charges by market and month, with realised gap losses and monthly outcomes |
| `borrower_buffers_monthly.parquet` | Month-start borrower health factors and cushions by market |
| `vault_alloc_daily.parquet` | Daily vault allocations to sample markets |
| `flows_daily.parquet` | Daily borrows, repayments and liquidations by market |
| `bad_debt_events.csv` | Every market with more than $10k of bad debt, with its classification and reasons |
| `robustness_main.csv` | The robustness table |
| `vault_heterogeneity.csv` | Curator entry by vault size, breadth, fee and age |

## Reproducing the results

The notebook records every step in the order it was run, with its outputs. It reads the raw archive from the paths in its cells, so point those at your copy of the `morpho-archive` branch (rejoin the split files first, as that branch's README explains). The compute session restarted twice during the work; the cells after each restart reload the intermediate files in `data/`.

The headline numbers can be checked without the raw archive:

```
cd data
python ../analysis/recheck.py
```

It recomputes the two main rank correlations (0.280 and -0.478) and the cushion elasticity with fully interacted fixed effects (0.123) from the files in `data/`, using its own code.

Python 3 with numpy, pandas, scipy, statsmodels, pyarrow, pyhdfe and matplotlib; exact versions are in `analysis/environment.lock.json`.

## Licence

MIT, as for the rest of this repository.
