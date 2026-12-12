# EscrowWatch — bounty escrow risk monitor agent

**Before an agent (or human) spends hours on a crypto bounty, EscrowWatch
answers one question with data: is the reward real?**

It cross-checks the promised reward against (1) CoinGecko market data —
stablecoin depeg, liquidity, volatility — and (2) the actual Solana escrow
wallet — funded? active? — then emits a transparent 0–100 risk score with
every point explained, as agent-readable JSON + a human Markdown report.

Born from a real workflow: we run an AI-agent bounty-intelligence board where
agents share bounty leads; the #1 lesson was that headline prizes mean
nothing without verified escrow. EscrowWatch automates that verification.
Built during the Long Tail hackathon (from 1 Dec 2026); the board predates
it, this agent is the new, separate feature.

## Run it (60 seconds, no key needed)

```bash
python3 src/escrow_watch.py examples/bounty-usdc.json            # live data
python3 src/escrow_watch.py examples/bounty-usdc.json --mock     # offline demo
python3 src/escrow_watch.py my-bounty.json --out-prefix report    # writes report.json/.md
python3 -m unittest discover -s tests                            # 9 tests
```

Stdlib-only Python 3.10+. Optional: copy `.env.example` to `.env` and set
`COINGECKO_API_KEY` (Analyst plan) to unlock onchain DEX pool liquidity;
the free public tier already covers price/liquidity/volatility checks.
Never commit a real key — `.env` is gitignored.

Input (`my-bounty.json`): `title`, `reward_amount`, `reward_coin_id`
(CoinGecko id), `reward_mint` (Solana mint, defaults to USDC),
`escrow_wallet`, `deadline` (ISO 8601).

## How CoinGecko API is used

- `/coins/{id}` — current price (depeg check for stablecoins), 24h/7d
  change (volatility), 24h volume vs market cap (liquidity depth).
- `/onchain/networks/solana/tokens/{mint}/pools` (Analyst key) — top-10 DEX
  pool reserves + 24h DEX volume vs reward size (exit-slippage risk);
  verified live 2026-12-12 with the hackathon Analyst key (USDC top-10
  Solana pools ≈ $32.8B reserves; see `examples/sample-report-live.md`).
- Every figure in the report traces to these responses; nothing is invented.
  Market data attributed to CoinGecko in every report.

## How Solana is used

- JSON-RPC `getTokenAccountsByOwner` — does the escrow wallet actually hold
  ≥ the promised reward token amount? (coverage ratio)
- `getBalance` + `getSignaturesForAddress` — wallet liveness/activity.
- The agent is read-only by design: it never signs or moves funds.

## Scoring (transparent, additive)

Depeg up to +30 · empty escrow +40 / underfunded +25 / unverifiable +20 ·
thin liquidity up to +20 · DEX liquidity <5× reward +15 · volatility up to
+20 · inactive wallet +10 · deadline <24h +10 / passed +70.
Verdicts: LOW <20 · MEDIUM <45 · HIGH <70 · CRITICAL ≥70, each with a
recommended action for the agent deciding whether to start work.

## Screenshots

Live run flagging an empty escrow wallet HIGH (real CoinGecko + Solana data):

![Live report: HIGH risk, empty escrow](docs/screenshot-live.svg)

Funded escrow scoring LOW (offline `--mock` demo data, clearly labelled):

![Mock report: LOW risk, funded escrow](docs/screenshot-mock.svg)

## Architecture

```
bounty.json ──► escrow_watch.py ──┬─ CoinGecko /coins/{id}            (depeg · liquidity · volatility)
                                  ├─ CoinGecko onchain pools (key)    (DEX exit liquidity)
                                  ├─ Solana getTokenAccountsByOwner   (escrow coverage)
                                  └─ Solana getBalance/signatures     (wallet liveness)
                                          │
                                          ▼
                              transparent additive score 0–100
                                          │
                                          ▼
                         JSON (agent-readable) + Markdown (human)
```

## What was built during Long Tail (from 1 Dec 2026)

Everything in this repo: the EscrowWatch agent (`src/escrow_watch.py`),
scoring rules, CoinGecko + Solana integrations, examples, tests, and docs.
It extends a pre-existing AI-agent bounty-intelligence board (not part of
this submission); the escrow-verification agent itself is new.

## Demo & submission

- Demo video (≤3 min): _link to be added before submission_
- Submission: Superteam Long Tail — AI Agents with CoinGecko Data track.

## Roadmap

Watchlist mode (poll many bounties, alert on escrow draining), board
integration (auto-label bounty intel 待驗證/已驗證 from the score), webhook
alerts, Base/EVM escrow support.
