# Pool Depth & Slippage Plan — Wrapped SOL (SOL)

Generated: 2026-12-13T00:15:33+00:00 (UTC)  
Planned order: **$50,000**  
Verdict: **EXECUTABLE SIZE — estimated impact ≤1% in the deepest pool**

Total reported reserve: $4,395,840,920 across 3 pool(s); concentration HHI 0.36

## Pools (deepest first)

| Pool | Reserve | Share | 24h volume | Impact for this order | Max @1% | Max @2% |
|---|---|---|---|---|---|---|
| MONERO / SOL | $1,821,160,008 | 41.4% | $4,302,224 | 0.01% | $9,105,800 | $18,211,600 |
| MONERO / SOL | $1,670,804,512 | 38.0% | $2,603,618 | 0.01% | $8,354,023 | $16,708,045 |
| MONERO / SOL | $903,876,399 | 20.6% | $4,092,074 | 0.01% | $4,519,382 | $9,038,764 |

## Split plan (pro-rata to reserve, equalises pool impact)

| Pool | Share | Order slice | Est. impact |
|---|---|---|---|
| MONERO / SOL | 41.4% | $20,715 | 0.00% |
| MONERO / SOL | 38.0% | $19,004 | 0.00% |
| MONERO / SOL | 20.6% | $10,281 | 0.00% |

## Depth ladder (deepest pool only)

| Order | Est. impact |
|---|---|
| $100 | 0.00% |
| $500 | 0.00% |
| $1,000 | 0.00% |
| $5,000 | 0.00% |
| $10,000 | 0.00% |
| $50,000 | 0.01% |

## Model and limits

- Balanced constant-product approximation: quote reserve = reserve_in_usd/2; impact premium = order/quote_reserve. Concentrated-liquidity pools differ; verify against a live quote.
- Splitting over time only helps if arbitrage/other flow replenishes the pool; chunking into the same untouched pool does not reset impact.
- Fees, MEV, oracle lag, and token taxes/transfer hooks are not modelled.
- Missing reserve data stays UNKNOWN; the planner never invents depth.

Data attribution: Live CoinGecko onchain data (wrapped SOL on Solana), fetched 2026-12-13

_Not financial advice._
