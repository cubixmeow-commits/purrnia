# X find: botskills101, "One-Person Hedge Fund on Grok Bot" (graded 2026-12-08)

- Source: @botskills101 (Mr. Bot, "not affiliated with XAI", account joined Nov 2026), post 2130241005911933058, Dec 8 2026. Read via FxTwitter API (post text) plus page 1 of the paper image, which Noa screenshotted. Pages 2-6 of the paper were not in the post; the same blueprint circulates as carousels elsewhere (Threads mirrors, Dec 5-7 2026), which supplied the gate numbers below.
- Headline framing: "AI trading is about to create a new wave of online millionaires." Distribution mechanism: "just paste this post into Grok Bot or tag the bot to have it build an AI trading team on the spot." That paste-into-agent pattern is the exact shape Noa flagged as unsafe with the memory-curator post. We grade these; we never paste them into an agent as instructions.
- Provenance: this is a re-skin of the RohOnChain hedge-fund paper graded earlier the same day (research/x-rohonchain-grok-trading-team.md). Eight bots there, six seats here: Chief of Staff, Alpha Researcher, Quant Developer, Validator, Risk Manager, Execution Trader. Same architecture, same claim (the fund is a separation of duties, not a model).

## What is real in it

- The core argument is sound and standard: no single mind should propose, test, approve, and size its own trade. Separation of duties is how real funds are organized.
- The statistical gates named across the blueprint family are legitimate quant practice, not invented jargon: out-of-sample Sharpe at least 1.0, deflated Sharpe at least 0.95 (Bailey and Lopez de Prado; corrects the Sharpe ratio for how many strategies were tried), t-stat at least 3.0 net of costs, max drawdown at most 20%, at least 100 trades before a strategy ships. Risk limits in the carousel version: 1% per trade, 3% daily stop, 10% max drawdown. Paper trading first, live only after 30 days with operator approval.

## What we already have

- Constitution with hard caps (rules.json) = the Risk Manager seat, owned by the human.
- Pre-registered test bars, paper-first, minimum samples, benchmark comparison = the Validator seat, in STRATEGY-TEST-PLAN and score.py.
- Append-only journal including rejections and passes = the audit trail the paper asks for.
- Gated, journaled execution through the bridge = the Execution Trader seat.
- Noa himself is the Chief of Staff and the final approver; the seats the paper staffs with bots are, here, one agent plus scripts plus a human, which at a $61.96 stake is the right size. The paper solves an org problem (a model grading its own homework at scale) that our human-in-the-loop structure already solves directly.

## The sharpest outside check

A newsletter critique of this exact blueprint family (Nonxerosum, Issue 25, "The Desk That Agrees With Itself") names the failure the paper skips: seats that share one handoff log do not produce independent judgments. Each seat reads the earlier seats' conclusions before forming its own, deference cascades, and a "unanimous" desk is one judgment echoed five times, reported as five. The fix costs almost nothing: each checker commits its verdict before seeing the others' work. Our expert-team passes (AGENTS.md agreement 10) already use separate subagents, but nothing yet requires the blind-first commit as a rule.

## Verdict

Derivative of an article already graded today; better statistical vocabulary than most of this genre, no performance claims to reject because it makes none for itself. Not installed, nothing pasted, nothing run. Two candidate grafts were offered and Noa picked both the same night:

1. Blind-first verification: any independent check (strategy graduation read, expert-team pass, second-pass review of a verdict) commits its conclusion before reading the original work's reasoning, so agreement actually means something. Implemented 2026-12-08: written into AGENTS.md working agreement 10 as the blind-first rule, and into the graduation stage of STRATEGY-TEST-PLAN.md.
2. Trials count in the scorekeeper: score.py surfaces how many ideas were tried and rejected alongside any surviving strategy's numbers, the poor-man's deflated Sharpe; a survivor picked from fifty tries reads differently than one from three. Implemented 2026-12-08: score.py now reports ideas tried (decisions placed plus bets blocked at the gate) overall and per category, with selftests; README documents it.
