# Solana Pool Sentinel
Mode: **FIXTURE** | Observed: 2026-12-12T16:56:07.806957+00:00
Data: Synthetic demo; CoinGecko-shaped schema
Read-only operational monitoring, not a safety certification or trading recommendation.
Skipped malformed records: 0

## Synthetic Alpha
Pool: `AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA`
Liquidity: 9000.0 USD | 5m volume: 14000.0 USD
Source: synthetic fixture (not real market data)
- [THIN_LIQUIDITY] Observed liquidity $9,000 below configured $10,000 threshold. (fields: liquidity)
- [LIQUIDITY_DROP] Liquidity declined 70.0% between observations. (fields: liquidity, previous_liquidity)
- [HIGH_TURNOVER] Five-minute volume is 1.56 times observed liquidity; investigate activity. (fields: volume_5m, liquidity)
- [SELL_IMBALANCE] 92% of 40 observed five-minute trades were sells. (fields: buys_5m, sells_5m)
Unknowns: mint/freeze authority and holder concentration not assessed

## Synthetic Beta
Pool: `BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB`
Liquidity: 22000.0 USD | 5m volume: 2000.0 USD
Source: synthetic fixture (not real market data)
- No configured alert triggered; safety is not established.
Unknowns: mint/freeze authority and holder concentration not assessed
