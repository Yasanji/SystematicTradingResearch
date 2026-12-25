# Charging for risk

Code and data for *Charging for Risk: A G-SIB-Style Cost-of-Capital Framework for Trading Pods* (working paper, December 2026). The paper is [`Ratnaike_Charging_for_Risk.pdf`](Ratnaike_Charging_for_Risk.pdf), and its LaTeX source and figures are in [`paper/`](paper/).

The paper sets out how a platform that supplies risk capital to trading pods (a multi-strategy fund, a decentralised lending protocol or a bank's resource management function) can charge for that capital, and shows how the systemic part of the charge maps onto the indicator-based G-SIB surcharge. Section 7 compares four charging rules in a simulated platform of ten pods with jumps, stop-outs and fire sales. Section 8 is a short illustration on 13 Morpho Blue lending markets, and Appendix B is a calibrated three-pod example used as a running illustration.

## Folders

| Folder | What it holds |
| --- | --- |
| `simulation/` | The charging-rule comparison in Section 7 (Table 4) and its results |
| `calibration/` | The three-pod calibration in Appendix B, Figures 1 to 3 and the sensitivity tables |
| `defi/` | The Morpho Blue and DefiLlama data used in Section 8, and the scripts behind its numbers |
| `paper/` | LaTeX source and figure PDFs |

## Reproducing the results

Python 3 with numpy, pandas, scipy and matplotlib.

Charging rules compared, Section 7 (run from `simulation/`, about four minutes):

```
python regime_simulation.py            # Table 4; writes regime_comparison.csv
python regime_simulation.py --eta 0    # check with no fire sales; writes regime_comparison_no_firesale.csv
```

Calibration, Appendix B (run from `calibration/`):

```
python sim.py     # charges, transfers and Figure 1 inputs; writes out.json
python figs.py    # Figures 1 to 3, written to ../paper/figures/
python ext.py     # regime replay and sensitivity checks
python sec5.py    # Section 5 examples (hedging, linear vs tail, buckets)
```

On-chain evidence (run from `defi/`):

```
python build.py          # daily collateral prices and market sample
python analyse2.py       # ex-ante charges and realised gap losses
python verify_defi.py    # independent recomputation of the Section 8 figures
python book.py           # borrower positions
python fig4.py           # chart of rates against ex-ante spreads (not in the current version)
```

The archived data are a snapshot. `rates.json` holds daily market rates and borrowing from the Morpho API, `prices.json` and `collateral_prices_daily.csv` hold daily collateral prices from DefiLlama, `sane.json` lists the markets that passed the data filters, and `positions.json` holds borrower debt, collateral and health factor by market on 25 December 2026, with no wallet addresses. The `fetch_*.py` scripts show how the data were pulled. The Morpho API they call is scheduled to be retired on 31 January 2027, so after that date the archived files are the record.

## Licence

MIT, as for the rest of this repository.
