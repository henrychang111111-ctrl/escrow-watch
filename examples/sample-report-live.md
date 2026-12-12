# Escrow risk report: Example $10 USDC one-liner bounty (make.fun-style)

**Verdict: HIGH (risk 50/100)** — Do not start substantial work until escrow is verifiably funded.

- Promised reward: 10 usd-coin (~$10.00)
- Escrow wallet: `Erw6NCkdboZf6vnMUJzjQg8eR8p9VgCkGbxEwhwm9zVT` holds 0 reward tokens, 0.0 SOL
- Token price: $0.999873 | 24h 0.02028% | 7d 0.0512%
- 24h volume: $10,322,774,369 | market cap: $69,748,720,578
- DEX liquidity (CoinGecko onchain, top 10 Solana pools): $32,828,957,078 reserves, $9,598,373 24h DEX volume

## Why (transparent scoring)
- (+0) Stablecoin on peg ($0.9999)
- (+40) Escrow wallet holds 0 of the reward token — reward is a promise, not escrow
- (+0) Healthy liquidity: volume/mcap 14.80%
- (+0) DEX exit liquidity healthy: $32,828,957,078 in top Solana pools (3,283,312,688x reward value)
- (+10) Escrow wallet has no transaction history

_Market data by CoinGecko; escrow state from Solana mainnet. Generated 2026-12-12T08:19:50.939164+00:00._
