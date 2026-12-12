#!/usr/bin/env python3
"""EscrowWatch: bounty escrow risk monitor agent.

Checks whether a crypto bounty's reward is actually safe to work for:
CoinGecko market data (depeg, liquidity, volatility) + Solana escrow
wallet state (funded? active?) -> transparent risk score, JSON + Markdown.
Stdlib only. API key optional (free public tier works; Analyst key unlocks
onchain pool liquidity via COINGECKO_API_KEY env var, never committed).
"""
import argparse, json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone

USDC_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
SOLANA_RPC = os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")

def http_json(url, payload=None, headers=None, timeout=20):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "escrow-watch/0.1", "Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def coingecko(path):
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if key:  # Analyst/demo key: pro host accepts x-cg-pro-api-key, demo x-cg-demo-api-key
        try:
            return http_json("https://pro-api.coingecko.com/api/v3" + path,
                             headers={"x-cg-pro-api-key": key})
        except urllib.error.HTTPError:
            return http_json("https://api.coingecko.com/api/v3" + path,
                             headers={"x-cg-demo-api-key": key})
    return http_json("https://api.coingecko.com/api/v3" + path)

def fetch_market(coin_id, mint=None):
    """CoinGecko: price, 24h/7d change, volume, market cap (+ pool liquidity if key)."""
    out = {"source": "CoinGecko API", "coin_id": coin_id}
    d = coingecko(f"/coins/{coin_id}?localization=false&tickers=false&community_data=false&developer_data=false")
    md = d.get("market_data", {})
    g = lambda k: (md.get(k) or {}).get("usd")
    out.update(price_usd=g("current_price"), market_cap_usd=g("market_cap"),
               volume_24h_usd=g("total_volume"),
               change_24h_pct=md.get("price_change_percentage_24h"),
               change_7d_pct=md.get("price_change_percentage_7d"))
    if mint and os.environ.get("COINGECKO_API_KEY"):
        try:  # onchain DEX pool liquidity for the reward token on Solana
            pools = coingecko(f"/onchain/networks/solana/tokens/{mint}/pools")
            out.update(parse_dex_pools(pools))
        except Exception as e:
            out["dex_liquidity_error"] = str(e)[:120]
    return out

def parse_dex_pools(payload, top_n=10):
    """Summarise CoinGecko onchain pools: reserves + 24h DEX volume, top pools."""
    rows = []
    for p in payload.get("data", []):
        a = p.get("attributes", {}) or {}
        try: reserve = float(a.get("reserve_in_usd") or 0)
        except (TypeError, ValueError): reserve = 0.0
        vol = (a.get("volume_usd") or {}).get("h24")
        try: vol = float(vol) if vol is not None else None
        except (TypeError, ValueError): vol = None
        dex = ((p.get("relationships", {}) or {}).get("dex", {}) or {}).get("data", {}) or {}
        rows.append({"name": a.get("name"), "dex": dex.get("id"),
                     "reserve_usd": reserve, "volume_24h_usd": vol})
    rows.sort(key=lambda r: r["reserve_usd"], reverse=True)
    top = rows[:top_n]
    return {"dex_liquidity_usd_top10_pools": sum(r["reserve_usd"] for r in top),
            "dex_volume_24h_usd_top10_pools": sum(r["volume_24h_usd"] or 0 for r in top),
            "dex_pools_checked": len(top),
            "dex_top_pools": top[:3]}

def solana_rpc(method, params):
    return http_json(SOLANA_RPC, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})

def fetch_escrow(wallet, mint):
    """Solana: SOL balance, reward-token balance, recent activity."""
    out = {"source": "Solana mainnet RPC", "wallet": wallet, "mint": mint}
    bal = solana_rpc("getBalance", [wallet])
    out["sol_balance"] = (bal.get("result") or {}).get("value", 0) / 1e9
    ta = solana_rpc("getTokenAccountsByOwner",
                    [wallet, {"mint": mint}, {"encoding": "jsonParsed"}])
    accts = (ta.get("result") or {}).get("value", [])
    out["token_balance"] = sum(
        float(a["account"]["data"]["parsed"]["info"]["tokenAmount"]["uiAmount"] or 0)
        for a in accts)
    out["token_accounts"] = len(accts)
    sigs = solana_rpc("getSignaturesForAddress", [wallet, {"limit": 5}])
    rows = sigs.get("result") or []
    out["recent_tx_count_sampled"] = len(rows)
    out["last_activity_unix"] = rows[0].get("blockTime") if rows else None
    return out

STABLE = {"usd-coin", "tether", "dai", "usd1", "paypal-usd"}

def score(bounty, market, escrow, now=None):
    """Transparent additive risk score 0 (safe) .. 100 (do not work)."""
    now = now or datetime.now(timezone.utc)
    pts, reasons = 0, []
    def add(p, why):
        nonlocal pts; pts += p; reasons.append({"points": p, "reason": why})
    price = market.get("price_usd")
    if bounty["reward_coin_id"] in STABLE and price:
        dev = abs(price - 1.0) * 100
        if dev > 2: add(30, f"Stablecoin depegged {dev:.2f}% from $1")
        elif dev > 0.5: add(15, f"Stablecoin off peg by {dev:.2f}%")
        elif dev > 0.1: add(5, f"Stablecoin slightly off peg ({dev:.3f}%)")
        else: add(0, f"Stablecoin on peg (${price:.4f})")
    reward = float(bounty["reward_amount"]); held = escrow.get("token_balance")
    if held is None: add(20, "Escrow balance could not be verified")
    elif held >= reward: add(0, f"Escrow fully funded: {held:g} >= promised {reward:g}")
    elif held > 0: add(25, f"Escrow underfunded: holds {held:g} of promised {reward:g} ({held/reward:.0%})")
    else: add(40, "Escrow wallet holds 0 of the reward token — reward is a promise, not escrow")
    vol, mcap = market.get("volume_24h_usd"), market.get("market_cap_usd")
    if vol and mcap:
        ratio = vol / mcap
        if ratio < 0.001: add(20, f"Thin liquidity: 24h volume is {ratio:.3%} of market cap")
        elif ratio < 0.01: add(10, f"Modest liquidity: volume/mcap {ratio:.2%}")
        else: add(0, f"Healthy liquidity: volume/mcap {ratio:.2%}")
    liq = market.get("dex_liquidity_usd_top10_pools")
    if liq is not None and price:
        if liq < reward * price * 5:
            add(15, f"DEX liquidity ${liq:,.0f} is <5x the reward value — exit slippage risk")
        else:
            add(0, f"DEX exit liquidity healthy: ${liq:,.0f} in top Solana pools "
                   f"({liq/(reward*price):,.0f}x reward value)")
    c24, c7 = abs(market.get("change_24h_pct") or 0), abs(market.get("change_7d_pct") or 0)
    if bounty["reward_coin_id"] not in STABLE:
        if c24 > 20 or c7 > 40: add(20, f"High volatility: 24h {c24:.1f}%, 7d {c7:.1f}%")
        elif c24 > 8 or c7 > 20: add(10, f"Elevated volatility: 24h {c24:.1f}%, 7d {c7:.1f}%")
    if escrow.get("last_activity_unix"):
        age_d = (now.timestamp() - escrow["last_activity_unix"]) / 86400
        if age_d > 90: add(10, f"Escrow wallet inactive for {age_d:.0f} days")
    elif escrow.get("recent_tx_count_sampled") == 0:
        add(10, "Escrow wallet has no transaction history")
    dl = bounty.get("deadline")
    if dl:
        left_h = (datetime.fromisoformat(dl.replace("Z", "+00:00")) - now).total_seconds() / 3600
        if left_h < 0: add(70, "Deadline already passed")
        elif left_h < 24: add(10, f"Deadline in {left_h:.0f}h — little time to verify/dispute")
    pts = min(100, pts)
    verdict = "LOW" if pts < 20 else "MEDIUM" if pts < 45 else "HIGH" if pts < 70 else "CRITICAL"
    action = {"LOW": "Safe to work; re-check before submitting.",
              "MEDIUM": "Work only if effort is small; ask organizer to top up/confirm escrow.",
              "HIGH": "Do not start substantial work until escrow is verifiably funded.",
              "CRITICAL": "Do not work on this bounty."}[verdict]
    return {"risk_score": pts, "verdict": verdict, "recommended_action": action, "reasons": reasons}

def build_report(bounty, market, escrow):
    s = score(bounty, market, escrow)
    return {"agent": "EscrowWatch", "generated_at": datetime.now(timezone.utc).isoformat(),
            "bounty": bounty, "market": market, "escrow": escrow, **s,
            "attribution": "Market data by CoinGecko; escrow state from Solana mainnet."}

def to_markdown(r):
    b, m, e = r["bounty"], r["market"], r["escrow"]
    lines = [f"# Escrow risk report: {b['title']}", "",
             f"**Verdict: {r['verdict']} (risk {r['risk_score']}/100)** — {r['recommended_action']}", "",
             f"- Promised reward: {b['reward_amount']} {b['reward_coin_id']}"
             + (f" (~${float(b['reward_amount'])*m['price_usd']:,.2f})" if m.get("price_usd") else ""),
             f"- Escrow wallet: `{e['wallet']}` holds {e.get('token_balance')} reward tokens, {e.get('sol_balance')} SOL",
             f"- Token price: ${m.get('price_usd')} | 24h {m.get('change_24h_pct')}% | 7d {m.get('change_7d_pct')}%",
             f"- 24h volume: ${m.get('volume_24h_usd'):,.0f} | market cap: ${m.get('market_cap_usd'):,.0f}"
             if m.get("volume_24h_usd") else "- Volume data unavailable"]
    if m.get("dex_liquidity_usd_top10_pools") is not None:
        lines.append(f"- DEX liquidity (CoinGecko onchain, top {m.get('dex_pools_checked', 10)} "
                     f"Solana pools): ${m['dex_liquidity_usd_top10_pools']:,.0f} reserves"
                     + (f", ${m['dex_volume_24h_usd_top10_pools']:,.0f} 24h DEX volume"
                        if m.get("dex_volume_24h_usd_top10_pools") else ""))
    elif m.get("dex_liquidity_error"):
        lines.append("- DEX liquidity check unavailable (see JSON for error)")
    lines += ["", "## Why (transparent scoring)"]
    lines += [f"- (+{x['points']}) {x['reason']}" for x in r["reasons"]]
    lines += ["", f"_{r['attribution']} Generated {r['generated_at']}._"]
    return "\n".join(lines) + "\n"

MOCK = {
 "market": {"source": "MOCK (offline demo)", "coin_id": "usd-coin", "price_usd": 0.9998,
            "market_cap_usd": 6.97e10, "volume_24h_usd": 1.06e10,
            "change_24h_pct": 0.02, "change_7d_pct": 0.01,
            "dex_liquidity_usd_top10_pools": 2.2e10,
            "dex_volume_24h_usd_top10_pools": 8.0e8, "dex_pools_checked": 10},
 "escrow": {"source": "MOCK (offline demo)", "wallet": "DemoEscrowWallet1111111111111111111111111",
            "mint": USDC_MINT, "sol_balance": 0.05, "token_balance": 10.0,
            "token_accounts": 1, "recent_tx_count_sampled": 3,
            "last_activity_unix": int(datetime.now(timezone.utc).timestamp()) - 86400}}

def main(argv=None):
    ap = argparse.ArgumentParser(description="Bounty escrow risk monitor agent")
    ap.add_argument("bounty_json", help="JSON file: title, reward_amount, reward_coin_id, escrow_wallet, deadline")
    ap.add_argument("--mock", action="store_true", help="offline deterministic demo data")
    ap.add_argument("--out-prefix", default=None, help="write <prefix>.json and <prefix>.md")
    a = ap.parse_args(argv)
    bounty = json.load(open(a.bounty_json))
    bounty.setdefault("reward_mint", USDC_MINT)
    if a.mock:
        market, escrow = MOCK["market"], {**MOCK["escrow"], "wallet": bounty["escrow_wallet"]}
    else:
        market = fetch_market(bounty["reward_coin_id"], bounty["reward_mint"])
        escrow = fetch_escrow(bounty["escrow_wallet"], bounty["reward_mint"])
    report = build_report(bounty, market, escrow)
    print(to_markdown(report))
    if a.out_prefix:
        json.dump(report, open(a.out_prefix + ".json", "w"), indent=2)
        open(a.out_prefix + ".md", "w").write(to_markdown(report))
    return 0

if __name__ == "__main__":
    sys.exit(main())
