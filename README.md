# Solana Pool Sentinel

A read-only, evidence-first monitoring prototype for Solana liquidity pools. Built for the CoinGecko × Superteam Long Tail hackathon, AI Agents track. The agent uses explicit rules to prioritize investigations on each polling cycle.

## Problem
Pool operators and researchers need a repeatable way to triage liquidity shocks, thin liquidity and unusual activity without confusing a signal with proof of abuse. Sentinel observes, compares, prioritizes and writes a report with provenance and explicit gaps. It does not trade or sign transactions.

## Quick start (Python 3.10+, no dependencies)

```sh
python -m unittest discover -s tests -v
python sentinel.py --fixture examples/before.json --state demo-state.json --out demo-before
python sentinel.py --fixture examples/after.json --state demo-state.json --out demo-after
```

These two inputs are synthetic, not market observations. The second run detects a 70% liquidity decline, thin liquidity, high turnover and sell imbalance in Synthetic Alpha. Inspect `demo-after/latest.md` and `latest.json`. The bundled `examples/demo-report` and `examples/test-results.txt` are actual local test outputs.

## Live mode

Obtain a CoinGecko API key (the hackathon offers complimentary Analyst access). Set `COINGECKO_API_KEY` as an environment variable, not a command-line argument or committed file. On PowerShell: `$env:COINGECKO_API_KEY = 'YOUR_KEY'`. On Bash: `export COINGECKO_API_KEY='YOUR_KEY'`. Then:

```sh
python sentinel.py --pro --state live-state.json --out live-reports
python sentinel.py --pro --state live-state.json --out live-reports --interval 120
```

Omit `--pro` for Demo API access, if the endpoint is available on your plan. Stop continuous mode with Ctrl+C. No wallet or paid services are needed to run fixtures. An unauthenticated test returned HTTP 401. Authenticated live data remains unverified.

## How CoinGecko API is used

Data provided by [CoinGecko](https://www.coingecko.com/) in live mode. The agent calls `GET /onchain/networks/solana/new_pools?page=1`, reads `reserve_in_usd`, `volume_usd.m5` and `transactions.m5`, and preserves source links and timestamps in its outputs. See [endpoint documentation](https://docs.coingecko.com/reference/latest-pools-network). API failures are surfaced; synthetic values are never substituted for live observations.

## How Solana is used

The agent monitors Solana DEX pool data from CoinGecko's onchain API, using pool addresses as persistent identifiers. It does not need a signing wallet. Each live observation includes a GeckoTerminal pool link.

## Agent architecture

`Observe → normalize → compare against previous observations → apply evidence rules → rank by severity → write JSON/Markdown → repeat`

Rules: liquidity below configurable minimum (default $10k); liquidity decline of at least 25% between observations; five-minute volume at least equal to liquidity; sell share at least 80% with at least 20 transactions. Thresholds are illustrative operational policies, not validated fraud indicators. Missing values remain unknown. Fixture and live state are isolated. No alert is not proof of safety.

## Review a scan

Open demo-after/index.html locally and expand the top pool. The bundled [example](examples/demo-report/index.html) also works offline after download. Start each fresh replay with an unused state filename. In continuous mode, refresh the HTML after each poll. A failed API request leaves the previous report in place, so check the timestamp.

For optional image exports install Pillow and DejaVu Sans, then run `python brief.py demo-after/latest.json alpha.png 0`. The last argument selects a zero-based queue position.

![Baseline brief](examples/before.png)
![Escalation brief](examples/after.png)
![Control pool](examples/beta.png)

## Limits

Only page one is monitored. A pool missing from a scan loses its baseline. Policy thresholds are illustrative. The agent has no LLM, trading privileges, direct RPC inspection, authority checks or holder analysis. Code and demo were created with AI assistance.
