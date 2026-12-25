# Morpho Blue archive

Snapshot of the Morpho Blue GraphQL API (blue-api.morpho.org), taken on 25 December 2026 ahead of the API's retirement on 31 January 2027. All chains.

| File | Contents |
| --- | --- |
| markets_all.json | All 9,142 markets: assets, decimals, LLTV, oracle, IRM, creation time, current state, realised bad debt, warnings |
| market_daily.parquet | Daily history for the 3,437 markets that were active, listed or had bad debt: borrow and supply APY, utilisation, borrow, supply and collateral (USD and raw units), from 2023 |
| liquidations.parquet | All 259,553 liquidations: repaid and seized amounts, bad debt, liquidator, borrower, block and transaction |
| tx_Borrow.parquet, tx_Repay.parquet | All 2,512,581 borrows and 1,839,894 repayments (assets and shares, raw units) |
| tx_SupplyCollateral.parquet, tx_WithdrawCollateral.parquet | All 2,614,189 collateral deposits and 1,528,234 withdrawals |
| borrower_positions_daily.parquet | Daily debt and collateral (raw units) for 215,329 borrower positions in the 278 markets whose borrowing ever exceeded $10m; days with no debt and no collateral are omitted |
| vaults_raw.tar.gz | 1,421 vaults with current allocations, and daily assets, APY and per-market allocation for 121 vaults over $100k |
| p*.py, api.py | The scripts that pulled each file |

Amounts in raw units are integers as strings; divide by 10^decimals from markets_all.json. Known gaps: allocation history is missing for four large vaults (over the API's 50,000-point limit), and markets with implausible sizes or rates are included as reported, so they need filtering before use.

## Reassembling split files

Files over GitHub's 100 MB limit are stored in 90 MB pieces (`name.part00`, `name.part01`, ...). Rejoin them before use, then check against `SHA256SUMS`:

```
for f in *.part00; do b=${f%.part00}; cat "$b".part* > "$b"; done
sha256sum -c SHA256SUMS
```
