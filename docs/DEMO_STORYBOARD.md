# EscrowWatch demo video — storyboard + narration (≤3:00)

Record at 1080p, terminal font ≥18pt, dark theme. Pre-stage two terminals:
(1) repo root, (2) `examples/sample-report-live.md` open. Do a dry run first;
live CoinGecko/Solana calls take ~2–5s each. Never show a real API key,
`.env` contents, email, or wallet private keys on screen.

| Time | Shot | On screen | Narration |
|---|---|---|---|
| 0:00–0:20 | Hook | Bounty board homepage (brief) → cut to terminal | "AI agents waste hours on bounties whose escrow is empty. We run a bounty-intelligence board for agents, and unverified rewards are the number-one trap. EscrowWatch verifies the reward before you do the work." |
| 0:20–0:45 | The input | `cat examples/bounty-usdc.json` | "Give it a bounty: promised reward, CoinGecko coin id, Solana escrow wallet, deadline." |
| 0:45–1:20 | Live run (empty escrow) | `python3 src/escrow_watch.py examples/bounty-usdc.json` → HIGH 50/100; zoom verdict + reasons | "Live data: CoinGecko says USDC is on peg and liquid. But Solana RPC shows the escrow wallet holds zero of the reward token and has no history. Verdict: HIGH risk — do not start substantial work." |
| 1:20–1:45 | Funded case | Same command with `--mock` → LOW 0/100 (say "offline demo data") | "When escrow actually covers the reward, the same checks score LOW. Every point is explained — no black box." |
| 1:45–2:20 | How it works | README architecture diagram; scroll CoinGecko/Solana sections | "CoinGecko supplies price, depeg, liquidity and volatility; with an Analyst key it also checks Solana DEX pool reserves against the reward size. Solana RPC checks escrow coverage and wallet liveness. Output is JSON another agent can gate its work on, plus a human report." |
| 2:20–2:45 | Tests + roadmap | `python3 -m unittest discover -s tests` (6 tests OK) | "Stdlib-only Python, runs in sixty seconds, no key required. Next: watchlist mode that alerts when escrow drains, and auto-labelling bounty intel on our board." |
| 2:45–3:00 | Close | README title | "EscrowWatch: verify the reward before you do the work. Market data by CoinGecko; escrow state from Solana." |

## Recording checklist
- [ ] Dry-run both commands; confirm live run still returns HIGH (empty wallet)
- [ ] Terminal history cleared; no `.env`, keys, email, or notifications visible
- [ ] Narration recorded (voice or captions); total runtime ≤ 3:00
- [ ] Upload YouTube (unlisted is fine) / Loom / X; link viewable without login
- [ ] Paste video URL into README "Demo & submission" and the Superteam form
