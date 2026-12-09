# X find: 0xGull, "How to Connect Grok Bot to All Your Trading Platforms"

Source: X article by @0xGull (Gull), posted 2026-11-09, read in full
2026-12-08 via FxTwitter. Article id 2119600739861372928, post id
2119612227397272009. Graded against the WatermelonMowMoney toolkit the
same way as the RohOnChain and savipww articles.

## The claim

$100 to $12,418.63 in 7 days, 112 trades, 71% win rate, trading
pumpfun memecoins on Solana with a desk of Grok bots. No auditable
record is offered: no wallet address to check, no export, no third
party tally. Unverified, and the venue is the riskiest corner of
crypto. The claim is rejected, in the same class as the savipww
trencher piece.

## The three repos it pushes

- GMGNAI/gmgn-skills (live pumpfun launch data): wrong venue. Nothing
  in it serves a Robinhood stock portfolio. Rejected.
- HKUDS/Vibe-Trading (agent desk framework with a paper mode): we
  already run this shape, the toolkit plus the gated Robinhood
  connector. Swapping frameworks mid-run is churn. No graft.
- mnemox-ai/tradememory-protocol (structured memory of past losses):
  the carrier of the one real idea, below. The repo itself was not
  installed or run; only the idea was taken, restated in our own
  terms, which is the standing rule for X finds.

## What it describes that we already have

- Fixed fractional sizing that never grows with confidence: our 10
  percent cap and fixed $10 drift entries.
- Hard stops set before entry: Test 6.
- A separate small bank only the executor seat can touch, withdrawals
  by hand: the MCP account, with transfers only by Noa.
- Paper mode before live: our paper-first tests.
- A weekly honesty check on blocked trades (of 57 skips, 49 dumped):
  the scorekeeper's gate saves, plus the drift system's paper record.
- "Memory can only say no; it decides if, never how much": our gate
  design, well stated.

## The graft taken (Noa's pick, 2026-12-08)

Every loss becomes a uniform record tagged with exactly ONE cause,
the first that showed up in time, and any field not recorded is
written as "missing", never guessed. Our journal recorded decisions,
settlements, and blocks, but nothing forced a single cause onto a
closed loser, so the season review would have run on impressions.

Implemented the same evening in our own form: a `loss_tag` record
type in scripts/journal.py with a fixed ten-cause list fitted to this
portfolio (THESIS_BROKE, MARKET_WIDE, GAP_THROUGH_STOP, CHASED_ENTRY,
OVERSIZED, RULE_VIOLATION, REVENGE_REENTRY, AVERAGED_DOWN, FEES_ATE_IT,
WITHIN_RULES), evidence defaulting to "missing", one tag per loss
enforced, and a Loss causes section in scripts/score.py grouping
losses by cause with dollars attached. Both selftests pass.

## Verdict

An unverified 124x claim wrapped around a desk design that mostly
mirrors ours, in a venue we do not trade. One discipline was worth
taking: single-cause loss tagging with the missing-not-guessed rule.
Taken, implemented, and credited here. The rest is skipped.
