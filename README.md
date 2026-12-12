# Pool Sentinel · Solana

**A new pool leaves the feed. Should it leave your watchlist?**

For Solana DEX operators, a fast-moving discovery page can hide the next change in liquidity. Sentinel selects up to five pools and checks them again by address, even if every pool on the page has changed.

[Open the two-scan replay](https://forcedscripter.github.io/solana-pool-sentinel/) · [Download the standalone HTML](https://raw.githubusercontent.com/ForcedScripter/solana-pool-sentinel/main/index.html) · [Inspect the follow-up JSON](examples/scan1.json)

![Second observation with three signals](examples/shock.png)

## Reproduce the incident in under a minute

Open the downloaded index.html in your browser. No account, wallet or API key is needed. The replay is archived and does not refresh.

1. Choose **Discovery → Watchlist**. At 17:04:53 UTC on 12 December 2026 the agent scanned 20 Solana pools and saved five addresses.
2. Choose **Follow-up**. None of the five appeared on the next discovery page. One batched lookup recovered all five. Of the resulting 25 pools, one crossed the 25% decline threshold.
3. Open **View evidence** for 3SRUKPmu…waXQ3. The reported reserve moved from $146.0767 to $35.8541 in about 73 seconds. The change was (35.8541 / 146.0767 − 1) × 100 = −75.5%. Five-minute volume was $299.90, or 8.36 times the latest reserve. This was a small pool. The change alone cannot identify its cause.
4. Select **Recheck** to see how an unavailable reserve differs from zero. **Export JSON** preserves the normalized observations for auditing.

[First scan](examples/scan0.json) · [Second scan](examples/scan1.json) · [Pool on GeckoTerminal](https://www.geckoterminal.com/solana/pools/3SRUKPmuV5w9SAazZMLfujDREQmgaYgytCP8oJAwaXQ3)

![Address watchlist](examples/queue.png)
![Evidence for the top alert](examples/proof.png)

## Run now

Python 3.10+ with the standard library. From the repository root run

```sh
python -m unittest discover -s tests -v
python scout.py
python scout.py --interval 120
```

The first scan establishes a baseline. Open reports/public/index.html and refresh after each poll. Ctrl+C stops polling. Each provider has isolated state. The CLI also writes latest.md and latest.json. Check timestamps after network failures. To regenerate the offline replay from the archived observations, run `python studio.py`.

## How CoinGecko API is used

Data provided by [CoinGecko](https://www.coingecko.com/) via [GeckoTerminal](https://www.geckoterminal.com/). The tested public path uses https://api.geckoterminal.com/api/v2. For CoinGecko Demo or Pro, set COINGECKO_API_KEY in your shell or secret manager, then run `python scout.py --provider demo` or `python scout.py --provider pro --interval 120`. The .env.example file documents the variable, and no .env file is loaded automatically. The public client strips the key. [Authenticated Pro verification](examples/pro-verification.json) on 12 December 2026 returned 20 pools, then 25 after 79 seconds including all five watched addresses. This independent test used CoinGecko Analyst access and both Pro endpoints. The Demo plan remains untested.

CoinGecko v3 requests use /onchain/networks/solana/new_pools?page=1 and /onchain/networks/solana/pools/multi/{addresses}. The public adapter uses the same resources without /onchain. Only two logical requests are needed per cycle at most, with bounded retries. Endpoint links return current values. Snapshot times are local UTC receipt times, not block times. Both observations are archived as normalized fields, not full provider responses.

## How Solana is used

The network is fixed to Solana. Pool addresses join observations across discovery and follow-up. Each record links to the corresponding GeckoTerminal Solana pool. No signer, transaction or wallet access is involved.

## Decision policy and limits

The agent ranks liquidity declines of at least 25% first, then thin reserves below $10,000 and sell share of at least 80% over 20 or more trades, then turnover of at least 1× and cohort volume outliers. Ties use signal count and address. The next batch takes up to five flagged or reserve-incomplete pools in rank order. Extra candidates can be missed. Missing follow-ups are listed in JSON and are not carried indefinitely.

Volume outliers use a robust z-score on log(1 + five-minute volume), with median absolute deviation, minimum eight observations, nonzero dispersion and a threshold of 3.5. The cohort includes followed pools and can be biased. This is a deterministic monitoring agent. No LLM determines alerts. These thresholds have not been validated as fraud predictors. Mint authority, holder distribution and transaction causes are outside scope.

The original synthetic CLI examples remain available via sentinel.py and brief.py. They are independent of the two real observations above. This AI-assisted build was developed for the December 2026 Long Tail AI Agents track.
