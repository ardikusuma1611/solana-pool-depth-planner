# Pool Depth & Slippage Plan — Demo Long-Tail Token (DEMO)

Generated: 2026-12-12T06:52:34+00:00 (UTC)  
Planned order: **$5,000**  
Verdict: **TOO BIG AS ONE ORDER — estimated impact 2–5%; split across pools/time**

Total reported reserve: $520,000 across 3 pool(s); concentration HHI 0.63

## Pools (deepest first)

| Pool | Reserve | Share | 24h volume | Impact for this order | Max @1% | Max @2% |
|---|---|---|---|---|---|---|
| DEMO / SOL (fictional pool A) | $400,000 | 76.9% | $180,000 | 2.50% | $2,000 | $4,000 |
| DEMO / USDC (fictional pool B) | $100,000 | 19.2% | $30,000 | 10.00% | $500 | $1,000 |
| DEMO / SOL (fictional pool C) | $20,000 | 3.8% | $2,500 | 50.00% | $100 | $200 |

## Split plan (pro-rata to reserve, equalises pool impact)

| Pool | Share | Order slice | Est. impact |
|---|---|---|---|
| DEMO / SOL (fictional pool A) | 76.9% | $3,846 | 1.92% |
| DEMO / USDC (fictional pool B) | 19.2% | $962 | 1.92% |
| DEMO / SOL (fictional pool C) | 3.8% | $192 | 1.92% |

## Depth ladder (deepest pool only)

| Order | Est. impact |
|---|---|
| $100 | 0.05% |
| $500 | 0.25% |
| $1,000 | 0.50% |
| $5,000 | 2.50% |
| $10,000 | 5.00% |
| $50,000 | 25.00% |

## Model and limits

- Balanced constant-product approximation: quote reserve = reserve_in_usd/2; impact premium = order/quote_reserve. Concentrated-liquidity pools differ; verify against a live quote.
- Splitting over time only helps if arbitrage/other flow replenishes the pool; chunking into the same untouched pool does not reset impact.
- Fees, MEV, oracle lag, and token taxes/transfer hooks are not modelled.
- Missing reserve data stays UNKNOWN; the planner never invents depth.

Data attribution: Offline fixture (fictional demo data)

_Not financial advice._
