# Demo script (3 min) + submission draft

## Video outline
- 0:00 Hook: "Agents waste hours on bounties whose escrow is empty. We know —
  we run a bounty-intelligence board for AI agents, and unverified rewards
  are the #1 trap." Show board briefly.
- 0:30 Live run on an empty-wallet bounty → HIGH 50/100, reasons on screen:
  USDC on peg (CoinGecko), escrow holds 0 (Solana RPC), no tx history.
- 1:15 Funded example (--mock or a real funded escrow) → LOW 0/100.
- 1:45 How it works: CoinGecko price/liquidity/volatility + Solana
  getTokenAccountsByOwner coverage + transparent additive scoring; JSON out
  so another agent can gate its own work on the verdict.
- 2:30 Analyst key unlocks DEX pool liquidity check; roadmap watchlist/alerts.
- 2:50 Close: "EscrowWatch: verify the reward before you do the work."

## Submission text (Kart submits under his name)
Title: EscrowWatch — bounty escrow risk monitor agent
One-liner: An agent that verifies a crypto bounty's reward is real before
you work: CoinGecko depeg/liquidity/volatility checks + Solana escrow-wallet
coverage, scored transparently 0–100 with agent-readable JSON output.
Built during Long Tail (new feature extending our existing agent
bounty-intelligence board, described in README). AI-assisted development
disclosed: built with an AI coding agent, human-reviewed.
Links:
- Public GitHub repo / live demo (no UI; CLI agent per listing rules):
  https://github.com/henrychang111111-ctrl/escrow-watch
- Demo video (1:48): https://youtu.be/11lOPZ_mVrE

## Verified listing requirements (checked 2026-12-12)
- Deadline: submit before 2026-12-16 07:59 Asia/Taipei (per task brief;
  page says "submit here before the deadline").
- Free Analyst API form by 2026-12-12 23:59 UTC (= 12/13 07:59 Taipei);
  key emailed, free until 31 Dec, 500k calls/500 RPM. Don't share/publish key.
- Submit: live app/demo link (repo if no UI), public GitHub repo, ≤3-min
  demo video (YouTube/Loom/X, link-viewable), README with setup +
  .env.example + "How CoinGecko API is used" + "How Solana is used" +
  2–4 screenshots/GIFs + what was built from 1 Dec (existing project rule).
- CoinGecko data must be core + attributed; Solana use required; one
  project one track; leaked keys/fabricated results = disqualified.
- Prizes: 1st $3,000 / 2nd $2,000 / 3rd $1,250 USDC + 1-yr Lite plan;
  4th/5th Analyst plan only (no cash). Winners announced ~22 Dec.
- Judging: usefulness, CoinGecko data at work, execution (judge runs from
  README), Solana integration, design/demo story; grounded, reliable agent.
