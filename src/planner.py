#!/usr/bin/env python3
"""Solana Pool Depth & Slippage Planner.

A read-only execution-planning tool for Solana long-tail tokens, built for
the Long Tail: Trading & Financial Markets with CoinGecko Data track.

Question it answers (different from a due-diligence memo): *given the pools
CoinGecko reports for this mint, how large can an order be before estimated
price impact eats it, which pool should carry it, and how should it be
split?* It never connects a wallet, signs, routes, or trades.

Model (stated, not hidden): each pool is approximated as a balanced
constant-product pool, so the quote-side reserve is half of the pool's
reported reserve_in_usd. For an order of S USD into quote reserve Q, the
effective-price premium over spot is S/Q. Concentrated-liquidity pools
(Orca Whirlpools, Raydium CLMM) can be deeper near spot and thinner away
from it, so treat every figure as a planning estimate to verify against a
live quote before trading, never as a guaranteed fill.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

COINGECKO_PRO = "https://pro-api.coingecko.com/api/v3"
COINGECKO_DEMO = "https://api.coingecko.com/api/v3"
TARGETS_PCT = (0.5, 1.0, 2.0, 5.0)
LADDER_USD = (100, 500, 1_000, 5_000, 10_000, 50_000)


@dataclass
class Pool:
    name: str
    reserve_usd: float | None
    volume_24h_usd: float | None = None
    source: str = "reserve_in_usd"

    @property
    def quote_reserve_usd(self) -> float | None:
        return self.reserve_usd / 2 if self.reserve_usd else None


def _float(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def impact_pct(order_usd: float, reserve_usd: float | None) -> float | None:
    """Estimated effective-price premium (%) for one order into one pool."""
    if not reserve_usd or order_usd < 0:
        return None
    return 100.0 * order_usd / (reserve_usd / 2)


def max_order_usd(target_pct: float, reserve_usd: float | None) -> float | None:
    """Largest single order whose estimated impact stays at target_pct."""
    if not reserve_usd:
        return None
    return (target_pct / 100.0) * (reserve_usd / 2)


def split_plan(order_usd: float, pools: list[Pool]) -> list[dict]:
    """Pro-rata-to-reserve split across usable pools.

    Allocating in proportion to quote reserve equalises each pool's
    estimated impact, which minimises the worst pool impact for a given
    total under the constant-product approximation.
    """
    usable = [p for p in pools if p.reserve_usd]
    total = sum(p.reserve_usd for p in usable)
    if not usable or not total:
        return []
    return [
        {"pool": p.name, "share_pct": 100.0 * p.reserve_usd / total,
         "order_usd": order_usd * p.reserve_usd / total,
         "impact_pct": impact_pct(order_usd * p.reserve_usd / total, p.reserve_usd)}
        for p in usable
    ]


def concentration_hhi(pools: list[Pool]) -> float | None:
    usable = [p.reserve_usd for p in pools if p.reserve_usd]
    total = sum(usable)
    if not usable or not total:
        return None
    return sum((r / total) ** 2 for r in usable)


def verdict(order_usd: float, pools: list[Pool]) -> str:
    usable = [p for p in pools if p.reserve_usd]
    if not usable:
        return "UNKNOWN — no pool reserve data; do not size an order from this"
    best = max(usable, key=lambda p: p.reserve_usd)
    impact = impact_pct(order_usd, best.reserve_usd)
    if impact is None:
        return "UNKNOWN — impact could not be estimated"
    if impact <= 1:
        return "EXECUTABLE SIZE — estimated impact ≤1% in the deepest pool"
    if impact <= 2:
        return "SPLIT OR SHRINK — estimated impact 1–2% in the deepest pool"
    if impact <= 5:
        return "TOO BIG AS ONE ORDER — estimated impact 2–5%; split across pools/time"
    return "DO NOT SEND AS ONE ORDER — estimated impact >5% in the deepest pool"


def analyse(payload: dict, order_usd: float) -> dict:
    token = payload.get("token", {})
    pools = [Pool(name=str(p.get("name", "UNKNOWN pool")),
                  reserve_usd=_float(p.get("reserve_usd")),
                  volume_24h_usd=_float(p.get("volume_24h_usd")))
             for p in payload.get("pools", [])]
    pools.sort(key=lambda p: p.reserve_usd or 0, reverse=True)
    usable = [p for p in pools if p.reserve_usd]
    total_reserve = sum(p.reserve_usd for p in usable) or None
    return {
        "token": {"name": token.get("name", "UNKNOWN"),
                  "symbol": str(token.get("symbol", "UNKNOWN")).upper(),
                  "mint": token.get("mint")},
        "order_usd": order_usd,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "verdict": verdict(order_usd, pools),
        "total_reserve_usd": total_reserve,
        "pool_count": len(pools),
        "concentration_hhi": concentration_hhi(pools),
        "pools": [
            {"name": p.name, "reserve_usd": p.reserve_usd,
             "volume_24h_usd": p.volume_24h_usd,
             "share_pct": (100.0 * p.reserve_usd / total_reserve
                           if p.reserve_usd and total_reserve else None),
             "impact_pct_for_order": impact_pct(order_usd, p.reserve_usd),
             "max_order_usd": {f"{t:g}pct": max_order_usd(t, p.reserve_usd)
                               for t in TARGETS_PCT}}
            for p in pools
        ],
        "split_plan": split_plan(order_usd, pools),
        "depth_ladder": [
            {"order_usd": size,
             "best_pool_impact_pct": impact_pct(size, usable[0].reserve_usd) if usable else None}
            for size in LADDER_USD
        ],
        "model": "Balanced constant-product approximation: quote reserve = reserve_in_usd/2; "
                 "impact premium = order/quote_reserve. Concentrated-liquidity pools differ; "
                 "verify against a live quote.",
        "read_only": True,
        "disclaimer": "Planning estimate only. Not financial advice; no wallet, routing, or trading.",
    }


def _usd(value) -> str:
    return f"${value:,.0f}" if isinstance(value, (int, float)) else "UNKNOWN"


def _pct(value, digits=2) -> str:
    return f"{value:.{digits}f}%" if isinstance(value, (int, float)) else "UNKNOWN"


def render_markdown(plan: dict, attribution: str) -> str:
    t = plan["token"]
    lines = [
        f"# Pool Depth & Slippage Plan — {t['name']} ({t['symbol']})",
        "",
        f"Generated: {plan['generated_at']} (UTC)  ",
        f"Planned order: **{_usd(plan['order_usd'])}**  ",
        f"Verdict: **{plan['verdict']}**",
        "",
        f"Total reported reserve: {_usd(plan['total_reserve_usd'])} across "
        f"{plan['pool_count']} pool(s); concentration HHI "
        f"{plan['concentration_hhi']:.2f}" if plan["concentration_hhi"] is not None
        else "Total reported reserve: UNKNOWN",
        "",
        "## Pools (deepest first)",
        "",
        "| Pool | Reserve | Share | 24h volume | Impact for this order | Max @1% | Max @2% |",
        "|---|---|---|---|---|---|---|",
    ]
    for p in plan["pools"]:
        lines.append(
            f"| {p['name']} | {_usd(p['reserve_usd'])} | {_pct(p['share_pct'], 1)} "
            f"| {_usd(p['volume_24h_usd'])} | {_pct(p['impact_pct_for_order'])} "
            f"| {_usd(p['max_order_usd']['1pct'])} | {_usd(p['max_order_usd']['2pct'])} |")
    lines += ["", "## Split plan (pro-rata to reserve, equalises pool impact)", ""]
    if plan["split_plan"]:
        lines += ["| Pool | Share | Order slice | Est. impact |", "|---|---|---|---|"]
        lines += [f"| {s['pool']} | {_pct(s['share_pct'], 1)} | {_usd(s['order_usd'])} "
                  f"| {_pct(s['impact_pct'])} |" for s in plan["split_plan"]]
    else:
        lines.append("UNKNOWN — no usable pool reserve data to split across.")
    lines += ["", "## Depth ladder (deepest pool only)", "",
              "| Order | Est. impact |", "|---|---|"]
    lines += [f"| {_usd(r['order_usd'])} | {_pct(r['best_pool_impact_pct'])} |"
              for r in plan["depth_ladder"]]
    lines += [
        "", "## Model and limits", "",
        f"- {plan['model']}",
        "- Splitting over time only helps if arbitrage/other flow replenishes the pool; "
        "chunking into the same untouched pool does not reset impact.",
        "- Fees, MEV, oracle lag, and token taxes/transfer hooks are not modelled.",
        "- Missing reserve data stays UNKNOWN; the planner never invents depth.",
        "", f"Data attribution: {attribution}", "", "_Not financial advice._",
    ]
    return "\n".join(lines) + "\n"


def normalize_onchain(token_data: dict, mint: str) -> dict:
    """Map CoinGecko onchain top_pools to the planner payload."""
    attrs = (token_data.get("data") or {}).get("attributes") or {}
    pools = []
    for item in token_data.get("included") or []:
        if item.get("type") != "pool":
            continue
        a = item.get("attributes") or {}
        volume = a.get("volume_usd") or {}
        pools.append({"name": a.get("name") or item.get("id") or "UNKNOWN pool",
                      "reserve_usd": _float(a.get("reserve_in_usd")),
                      "volume_24h_usd": _float(volume.get("h24"))})
    return {"token": {"name": attrs.get("name"), "symbol": attrs.get("symbol"),
                      "mint": mint},
            "pools": pools,
            "_attribution": "CoinGecko API (onchain token data, top pools)"}


def http_json(url: str, headers: dict) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed https host
        return json.loads(resp.read().decode())


def fetch_onchain(mint: str) -> dict:
    key = os.environ.get("COINGECKO_API_KEY", "")
    if not key:
        raise SystemExit("COINGECKO_API_KEY is not set. Use --fixture for the offline demo.")
    pro = os.environ.get("COINGECKO_PLAN", "pro").lower() == "pro"
    base = COINGECKO_PRO if pro else COINGECKO_DEMO
    header = "x-cg-pro-api-key" if pro else "x-cg-demo-api-key"
    raw = http_json(f"{base}/onchain/networks/solana/tokens/{mint}?include=top_pools",
                    headers={header: key})
    return normalize_onchain(raw, mint)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", help="Normalised JSON payload (offline demo)")
    parser.add_argument("--mint", help="Solana mint address (live CoinGecko onchain)")
    parser.add_argument("--order-usd", type=float, default=1000.0,
                        help="Planned order size in USD (default 1000)")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown")
    parser.add_argument("--out", help="Write plan to this path instead of stdout")
    args = parser.parse_args(argv)
    if bool(args.fixture) == bool(args.mint):
        parser.error("choose exactly one of --fixture or --mint")
    if args.order_usd <= 0:
        parser.error("--order-usd must be positive")
    if args.fixture:
        payload = json.loads(Path(args.fixture).read_text())
        attribution = payload.pop("_attribution", "Offline fixture (fictional demo data)")
    else:
        payload = fetch_onchain(args.mint)
        attribution = payload.pop("_attribution", "CoinGecko API")
    plan = analyse(payload, args.order_usd)
    plan["attribution"] = attribution
    text = json.dumps(plan, indent=2) + "\n" if args.json else render_markdown(plan, attribution)
    if args.out:
        Path(args.out).write_text(text)
        print(f"Wrote {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
