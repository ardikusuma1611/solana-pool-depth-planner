# Solana Pool Depth & Slippage Planner

A read-only execution-planning tool for Solana long-tail tokens. Give it a
mint and a planned order size; it reads the token's top DEX pools from
CoinGecko and answers the sizing question traders usually guess at:

- How much estimated price impact will this order take in each pool?
- What is the largest order that stays within 0.5% / 1% / 2% / 5% impact?
- How should the order be split across pools to equalise impact?
- How concentrated is the token's liquidity (HHI across pools)?

It never connects a wallet, signs, routes, or trades. Built during the
Long Tail hackathon window (from 1 Dec 2026) for the **Trading &
Financial Markets with CoinGecko Data** track. This is a separate project
from any other Long Tail entry: different question (order sizing vs.
research), different model, different output.

## Run the offline demo (no key needed)

```bash
python3 src/planner.py --fixture fixtures/demo_pools.json --order-usd 5000
python3 -m unittest discover -s tests -v
```

The fixture is a fictional token with three fictional pools, clearly
labelled, so judges can run the full pipeline deterministically without
credentials. Add `--json` for the machine-readable plan.

## Run live

```bash
cp .env.example .env   # fill COINGECKO_API_KEY locally; never commit it
export $(grep -v '^#' .env | xargs)
python3 src/planner.py --mint <SOLANA_MINT_ADDRESS> --order-usd 1000 --out plan.md
```

## How CoinGecko API is used

- Live mode calls the CoinGecko onchain endpoint
  `/onchain/networks/solana/tokens/{address}?include=top_pools` and uses
  each top pool's `reserve_in_usd` and 24h `volume_usd` — the reserve
  figures drive every impact, sizing, and split calculation.
- The pro host is used for Analyst/hackathon keys, the demo host otherwise
  (`COINGECKO_PLAN`). Response mapping is unit-tested; any field the API
  does not return stays `UNKNOWN` rather than being fabricated.
- CoinGecko data is attributed in every plan. No API key is committed;
  `.env.example` contains placeholders only.

## How Solana is used

- The pools analysed are Solana DEX pools for a Solana mint; pool
  concentration and per-pool depth are Solana long-tail execution risks
  (one thin Raydium/Orca/Meteora pool carrying most of the reserve).
- Read-only only: no wallet connection, signing, routing, or funds.

## Model (transparent, deterministic)

Each pool is approximated as a balanced constant-product pool, so the
quote-side reserve is half of `reserve_in_usd`. For an order of S USD into
quote reserve Q, the effective-price premium over spot is S/Q; the largest
order at target impact p is p·Q. Splitting pro-rata to reserve equalises
each pool's estimated impact, minimising the worst pool impact for a given
total under this approximation.

Verdict bands for the deepest pool: ≤1% EXECUTABLE SIZE; 1–2% SPLIT OR
SHRINK; 2–5% TOO BIG AS ONE ORDER; >5% DO NOT SEND AS ONE ORDER; no
reserve data → UNKNOWN.

## Screenshots

![Demo plan for a $5,000 order](docs/screenshot-demo-plan.png)

![Split plan and depth ladder](docs/screenshot-split-plan.png)

![Model, verdict bands, and limits](docs/screenshot-model-limits.png)

Screenshots are rendered from the offline fictional fixture output
(`examples/demo_plan_5000.md`, `examples/demo_plan_500.json`) and are
labelled as such. Live mode was verified on 2026-12-13 against wrapped SOL
(`examples/live_sol_plan.md`): 3 top pools, $4.40B reported reserve,
HHI 0.36, $50,000 order at ~0.01% estimated impact in the deepest pool.

## Limits

Concentrated-liquidity pools (Orca Whirlpools, Raydium CLMM) can be deeper
near spot and thinner away from it than this approximation; fees, MEV,
oracle lag, and transfer hooks are not modelled. Chunking an order over
time only helps if arbitrage or other flow replenishes the pool. Verify
against a live quote before trading. Not financial advice.
