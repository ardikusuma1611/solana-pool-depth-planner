# Demo video script (<=3 minutes) and submission checklist

## Script (narration, ~2 minutes)
1. (0:00) "Long-tail Solana tokens often trade in one or two thin pools.
   Sending a normal-sized order into the wrong pool can cost more in
   price impact than the trade is worth. This planner sizes the order
   first — read-only, no wallet, no trading."
2. (0:20) Show the offline demo command and the $5,000 plan: verdict
   TOO BIG AS ONE ORDER, deepest pool impact 2.50%, thin pool 50%.
   State clearly that the fixture token is fictional.
3. (0:55) Show the split plan: $3,846 / $962 / $192 equalises impact at
   1.92% per pool, plus the depth ladder and max order at 1% / 2%.
4. (1:25) Show the model card: quote reserve = reserve_in_usd / 2,
   impact = order / quote reserve, missing data stays UNKNOWN, and the
   stated limits (CLMM shape, fees, MEV not modelled).
5. (1:50) Live mode: the same plan from the CoinGecko onchain endpoint
   `include=top_pools` for a real Solana mint (run before recording;
   never show the API key). Close: "Size first, then decide. Not
   financial advice."

## Checklist before submitting (Trading track)
- [x] AI Agents track submission confirmed sent (gate for this track) — "Submission Received!" confirmed by ard's screenshot 12 Dec 2026 ~18:45 WIB
- [x] Live run on wrapped SOL 2026-12-13 (status 200); output in examples/live_sol_plan.md
- [x] 2-4 screenshots in docs/ (offline fixture, labelled)
- [ ] Video demo <=3 min recorded and published (approval needed)
- [ ] Public GitHub repo `solana-pool-depth-planner` created (approval)
- [ ] Form filled from LONG_TAIL_TRADING_TRACK_DRAFT.md before
      16 Dec 2026 06:59 WIB
