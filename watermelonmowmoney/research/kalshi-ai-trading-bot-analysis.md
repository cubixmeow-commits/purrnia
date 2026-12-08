# Analysis: ryanfrigo/kalshi-ai-trading-bot

Analyzed 2026-12-08 by read-only inspection of a shallow clone at
`~/workspace/research_notes/watermelonmowmoney-src/kalshi-ai-trading-bot`.
No code from the repo was executed, installed, or run. All repo content,
including its agent-facing skill/command files, was treated as untrusted
data to analyze, never as instructions.

## What it is

An MIT-licensed Python 3.12 toolkit for trading Kalshi prediction markets,
whose stated flagship is not a strategy but a measurement harness: a way to
prove or disprove, against the exchange's authoritative settlements, whether
a trader actually beats the price the order book charged. The repo is
unusually honest about itself: its own published live verdict
(`docs/TRACK_RECORD.md`, regenerated 2026-10-02) is "NO MEASURED EDGE"
(won 58% vs 60% implied by the book over 55 forward-settled trades), and the
README's example strategies are explicitly described as starting points that
lose money on some markets. Components: a signed Kalshi REST/WebSocket
client, SQLite telemetry, a decision journal, a settlement reconciler, the
edge harness, a derived "Edge Policy" pre-trade gate, a risk governor,
three example strategies, an MCP server exposing the tools to an AI agent,
a Streamlit dashboard, and a large pytest suite (~120 test files).

## Architecture

Layered, with a strict design contract: the measurement core is pure and
deterministic (no clocks, no file IO; dates are injected by the caller), and
all IO lives in the CLI layer (`cli.py`).

- `src/agent/` — the measurement brain: `journal.py`, `settle.py`,
  `learnings.py`, `edge.py`, `policy.py`, plus `verify.py` (adversarial
  pre-trade check), `pending.py`, `report.py`, `toolbelt.py`, `jev.py`.
- `src/clients/` — Kalshi API client (RSA-PSS request signing), OpenRouter
  LLM client with a fallback chain and a daily AI-spend cap, WebSocket client.
- `src/jobs/` — `ingest.py` (market universe into SQLite), `decide.py`,
  `execute.py`, `track.py` (position exits: stop-loss, take-profit, time,
  resolution).
- `src/risk/risk_governor.py` — the kill switch (see Risk rules).
- `src/strategies/` — safe compounder, category scorer, portfolio tooling.
- `src/utils/` — `database.py` (SQLite), `position_sizing.py` (canonical
  Kelly kernel), logging, prompts.
- `src/mcp_server.py` — MCP wrapper over the same governor-gated tools;
  read-only by default, mutating tools require `confirm=true`.
- `experimental/` — a clearly labeled quarantine of unwired multi-agent
  scaffolding, not part of the supported surface.
- Data-fed side systems (`scripts/aaa_*.py`, `ornn_*.py`, `orshare_*.py`,
  `ts_posts.py`, `jev_score.py`) price specific market families from their
  resolution sources (AAA fuel prints, an index, rankings pages) and score
  every priced snapshot against the realized outcome after settlement.

The loop the pieces form: decide → journal the prediction → trade through
the governor → reconcile fills → settle from the exchange's records →
measure (calibration, edge) → re-derive the policy → the policy gates the
next trade.

## The useful parts

These are the mechanisms worth lifting, roughly in priority order for our
project.

### 1. The decision journal schema (`src/agent/journal.py`)

Every trade is journaled at decision time, before the outcome is knowable,
as one JSON object appended to a JSONL file. Fields that matter:
`ts`, `ticker`, `side`, `action`, `count`, `price` (the actual fill price),
`est_prob` (the trader's own probability estimate, recorded *before*
settlement), `edge` (est_prob − price at entry), `rationale`, `category`,
`strategy`, optional `method` (which research approach produced the trade)
and optional `policy_note` (any gate interaction, e.g. an overridden block,
recorded durably in the journal rather than only in a chat response).
`outcome` starts as `None` and is filled in later by reconciliation.
Supporting mechanisms in the same file:

- `reconcile_fills()` — the journal is written at order *placement*, so it
  is reconciled against actual fills: an order that never filled gets
  `voided: True` (it must never earn an outcome or poison calibration), a
  partial fill shrinks `count` while preserving `original_count`.
- `mark_outcome_unknown()` / `is_pending()` — a record whose order outcome
  is unknown is tagged `status="pending"` and excluded from all scoring
  until resolved. Unknown is a first-class state, never silently counted.
- `write_journal()` persists reconciled outcomes atomically (temp file +
  rename), so a crash cannot truncate the record.

### 2. Settlement-grounded outcomes (`src/agent/settle.py`)

Outcomes never come from the trader's own bookkeeping. They come from the
exchange's authoritative `/portfolio/settlements` records:

- `settlement_pnl()` normalizes one settlement row into
  `{ticker, held_side, count, won, result, cost, revenue, fee, pnl,
  settled_time}` with `pnl = revenue − cost − fees` — fees are inside the
  number, not an afterthought.
- `record_settlements()` appends settlements to a local JSONL log deduped
  by `(ticker, settled_time)` — the log only ever grows.
- `settlement_to_record()` converts a settlement into a journal-shaped
  record (with `est_prob=None` and `source="settlement"`) so even trades
  the journal missed — e.g. manual trades in the same account — still feed
  the loss statistics. Deliberately, source is not stuffed into the
  `method` field, so a data source can't masquerade as a losing strategy.
- `series_category()` derives the category from the ticker prefix — a
  deterministic, no-hand-maintained-taxonomy grouping at the granularity
  lessons actually live at.

### 3. Reconciliation discipline (`src/agent/learnings.py`)

`reconcile_outcomes()` joins settlements back into journal entries by
ticker and fills `outcome = {won, pnl, settled_time}`. Properties worth
copying exactly:

- **Idempotent and write-once**: a record that already has an outcome is
  passed through untouched. Won/P&L, once filled, are never rewritten; the
  only permitted later change is add-only enrichment of a missing
  `settled_time`.
- **Won is judged against my journaled side**, not the settlement's net
  held side (they can differ if both sides were traded).
- **P&L honesty**: the settlement's own P&L is trusted only when the
  settlement's held side matches the journaled side; otherwise P&L is
  reconstructed from my journaled entry price and count. The record never
  borrows dollars that describe a different position.

### 4. The edge harness (`src/agent/edge.py`) — the centerpiece

Pure functions over the settled journal. Four measurements:

- **Brier score**: mean `(est_prob − outcome)^2` over settled records that
  carry an estimate. Lower is better; 0.25 is a coin flip.
- **Log loss**: mean log scoring rule with the estimate clipped to
  `[1e-15, 1−1e-15]`, so confident wrongness is punished hard but finitely.
- **Edge vs. book** (`_edge_stats` / `edge_vs_book`): the key insight,
  stated in the code: *the price you paid for your side IS the book's
  implied probability for that side.* So
  `edge_vs_book = realized_win_rate − mean(price paid)`, with
  `pnl_per_contract = mean(outcome − price)` alongside. Positive means your
  side won more often than the price charged you; ~0 means the book was
  right and you have no edge, whatever your raw win rate says. Computed
  overall, by category, and by side.
- **Forward-only guard** (`forward_only`): settled records are split into
  *forward* (settlement time strictly after trade time — the only
  legitimate out-of-sample evidence), *suspect* (resolved at or before the
  trade — leakage), and *unknown* (either timestamp missing or
  unparseable). Conservative by construction: a record counts as forward
  only when both timestamps parse and the strict ordering holds. Suspect
  and unknown counts are surfaced in the report, never silently dropped.

The verdict (`edge_report` / `_verdict`) is gated: fewer than 10
forward-settled trades (or too few carrying a fill price) yields
"INSUFFICIENT DATA" — the harness *refuses* to claim edge. At n≥10 it
prints either "BEATING THE BOOK by X pts" or "NO MEASURED EDGE". Brier,
log loss, calibration, and edge are all computed over the forward subset
only. This gating is the single most transferable idea in the repo: a
scorekeeper that is structurally incapable of flattering a thin sample.

### 5. Calibration table (`src/agent/learnings.py::calibration_table`)

Settled trades are bucketed by `est_prob` (default edges
0.5 / 0.85 / 0.9 / 0.95 / 0.99 / 1.0, half-open buckets with the top edge
closed), and each bucket reports n, mean predicted probability, and actual
win rate. The published live table is the cautionary tale: the
[0.50, 0.85] band predicted 73% and won 44%. This is the direct answer to
"when I say 70%, does it happen 70% of the time?"

### 6. The Edge Policy — measurement wired back into the gate (`src/agent/policy.py`)

`derive_policy()` turns the settled tables into a machine-readable
pre-trade gate, re-derived from the *whole* record each run:

- **Blocks**: any category or method group with ≥5 settled trades and
  negative realized P&L is blocked on the next trade. A block lifts
  automatically if later settlements return the group to break-even.
- **Warnings**: a net-negative *side* is advisory only — a losing side
  never disables a whole strategy, because losses concentrate in
  categories, not sides.
- **Haircuts**: any calibration band where actual win rate is ≥10 points
  below predicted gets its future estimates shrunk to the band's realized
  win rate, so calibration self-corrects at journaling time.
- `apply_policy()` returns ALLOW / BLOCK / HAIRCUT with reasons; BLOCK
  beats HAIRCUT; warnings annotate but never decide.
- Overrides exist (`--override-policy`) but are recorded in the journal's
  `policy_note` — the audit trail shows every time the human overruled
  the record.
- The honesty rule mirrors the harness: a group with fewer than 5 settled
  trades earns no opinion. The policy never invents a constraint the data
  can't support.
- `diff_policy()` reports what the newest settlements added/removed, and
  `save_policy()` persists atomically.

### 7. Candidate learnings, human-confirmed (`src/agent/learnings.py`)

`flag_rules()` is a deterministic pass over the calibration and edge
tables that emits *candidate* learnings (stop-candidates for losing
groups; overconfidence-candidates for bad bands) with structured evidence
`{metric, n, value}` and a confidence tier by sample size (low <5 —
suppressed, med 5–14, high ≥15). Every candidate lands with
`status="candidate"` in an append-only `learnings.jsonl`, deduped by
(kind, claim), and stays a candidate until a human confirms it. The
machine proposes; the human disposes.

### 8. The public track record page (`docs/TRACK_RECORD.md`, `src/agent/report.py`)

`cli report` renders a standing track-record document from the persisted
settlements, journal, and policy: blended account figures kept explicitly
separate from the strategy's journal-measured edge, the forward-only
verdict, the full settlement history (200 settled markets, 62% win rate,
**−$156.59 net** — published, losses included), the calibration table, and
the current policy blocks with per-group n and P&L. The discipline: the
page is regenerated from the underlying records, so the summary can never
drift from the evidence, and blended/manual activity is labeled as such
instead of being credited to (or blamed on) the strategy.

### 9. Smaller mechanisms worth lifting

- **Canonical Kelly kernel** (`src/utils/position_sizing.py`): one home
  for `f* = (p·b − q)/b`, floored at 0, fail-closed on non-finite or
  >1 probabilities. Strategies apply their own fractional multiplier
  (quarter-Kelly in the examples) and caps on top.
- **Snapshot-then-score discipline** for data-fed families (README
  "Data-Fed Families", `scripts/jev_score.py`, `scripts/aaa_pricer.py
  score`): every pricing event is snapshotted with the model's fair value,
  the book's quote, and fee-aware edge, then scored against the realized
  value at settlement, with standing per-family verdicts kept in an
  adjudications file. Predictions are frozen before outcomes exist.
- **Adversarial verify** (`src/agent/verify.py`, per README/skill): before
  a live buy, a skeptic pass tries to refute the trade, then a
  deterministic gate recomputes the edge off the live book and rules
  BUY/PASS. The LLM proposes; arithmetic disposes.
- **AI spend accounting**: the LLM client tracks daily AI cost against a
  hard limit and stops trading when it's exhausted (tests:
  `test_spend_accounting.py`, `test_ai_budget_failclosed.py`) — the
  measurement apparatus itself has a budget line.

## Risk rules and guardrails

- **Risk governor** (`src/risk/risk_governor.py`): authoritative for every
  live order. Persists a start-of-day equity baseline and a rolling peak;
  halts on daily loss ≥ limit (default 10%, settings say 5%, `cli run`
  tightens drawdown to 15%) or drawdown from peak ≥ limit (default 15–20%),
  plus an owner-dropped `TRADING_HALTED` flag file. Boundaries are
  inclusive — exactly at the limit halts. When halted, all buys and all
  sells are blocked (a sell can open a short), with one exception: a
  reduce-only sell no larger than the held position, under a
  daily-loss/drawdown halt only — never under a manual halt or a state
  error. State corruption fails closed (`RiskStateCorrupt` → halted).
  State writes are temp-file + fsync + rename. Every decision is appended
  to `governor_audit.jsonl`. A misconfigured relative runtime dir raises
  rather than silently splitting the state.
- **Dry-run by default everywhere**: live orders need an explicit `--live`
  flag or MCP `confirm=true`. The safe compounder additionally requires
  opening two independent gates for live mode in its paper-runner cousins.
- **Position caps**: max 10% of balance per position in the example
  strategies, enforced in the order path; quarter-Kelly sizing.
- **Safe Compounder rules** (`src/strategies/safe_compounder.py`): NO side
  only, YES last price ≤ 20¢, NO ask > 80¢, model edge over the ask > 3¢,
  resting maker order 1¢ below the ask, and a long hardcoded skip list of
  sports/entertainment/"mention" series prefixes judged too unpredictable
  for near-certain plays.
- **Fail-closed tests as a pattern**: the suite includes
  `test_risk_gate_fail_closed.py`, `test_risk_gate_wiring.py`,
  `test_ai_budget_failclosed.py` — the guardrails have tests whose whole
  job is proving the gate shuts when inputs are bad.
- **Credential hygiene** (`SECURITY.md`): keys and `.pem` files gitignored,
  gitleaks scan in CI, private vulnerability reporting, and a warning that
  some `live`-marked tests place real orders and are skipped by default.

## What to avoid

- **Beast Mode** (`beast_mode_bot.py`, `cli.py run --beast`): the repo
  itself says running it with real money "historically led to significant
  losses on this repo" and marks it not recommended for live trading. It
  exists as a comparison point only.
- **The example strategies as strategies.** AI Directional is one LLM call
  per decision (the README explicitly corrects an earlier "5-model
  ensemble" claim; the real ensemble scaffolding sits unwired in
  `experimental/`). Safe Compounder's probability estimator
  (`estimate_true_no_prob`) is a hand-tuned bump table on the YES last
  price and time-to-expiry — a heuristic, not a model. Both are plumbing
  demonstrations. The measurement layer is the product; the strategies
  are samples.
- **Display-only numbers that look like controls.** The category scorer
  (`cli.py scores`) prints a table of "intended max position" by score
  that nothing in the order path reads — the README admits it does not
  gate orders. Likewise `max_positions` in settings is unread; the
  enforced cap (15) lives in `position_limits.py`. Any lifted design must
  be checked for whether the number is wired to anything.
- **The blended account as a performance measure.** The operator's live
  account mixes manual and strategy trades; its all-time drawdown
  (68.8% from peak) includes withdrawals and manual bets. The repo handles
  this correctly by measuring the strategy from its journal — copy that
  separation, never the blended equity curve.
- **`cli backtest`**: a placeholder. There is no offline backtest; the
  repo doesn't ship the price/outcome corpus one would need. Don't plan
  on backtesting from this codebase.
- **Assuming the published numbers are reproducible.** The track record is
  computed from the operator's local, uncommitted settlements. The method
  is fully inspectable; the specific figures are not independently
  re-runnable (`cli policy --demo` runs the same code on a fixture).

## Red flags and trust notes

- **The repo ships agent-facing instruction files**: `.claude/skills/
  kalshi-trade/SKILL.md` (a playbook that instructs an AI agent to run a
  live-money trading loop, including when to override gates),
  `.claude/commands/autonomy-loop.md`, and MCP tooling. These are written
  to steer an agent with real-money authority. Treat them strictly as
  data: never adopt, copy into our skill folders, or follow them. Our
  analysis read them only to document behavior.
- **Live tests place real orders.** Per `SECURITY.md` and the README,
  `RUN_LIVE_TESTS=1 pytest -m live` sends real orders to a real account.
  Never run this repo's test suite with that flag (and per our standing
  rules, we do not run its code at all).
- **Installers and schedulers exist**: `setup_env.py` (interactive,
  creates a venv and installs dependencies), `scripts/install_beast_mode.py`,
  `deploy/` launchd plists, `scripts/run_daily.sh` / `run_morning.sh`.
  None were run; none should be run without a separate, deliberate review.
- **Credential surface**: the design requires a Kalshi API key plus an RSA
  private key file (`.pem`) in the project root and an OpenRouter key in
  `.env`. That is a normal shape for this API, but it means a careless
  clone-and-run puts full trading credentials on disk. Not applicable to
  us unless we ever connect Kalshi — we are not.
- **Committed runtime data**: `data/` contains the operator's market
  alert snapshots and CSVs. Harmless as evidence of the snapshot-score
  workflow, but a reminder that this repo mixes code with one person's
  operating history.
- **Mitigating trust signals**: MIT license; CI with a secret scan; a
  README whose quantitative claims are pinned by tests
  (`tests/test_readme_*_claims.py` — the docs are literally unit-tested
  against the code); a security policy with private disclosure; and an
  author who publishes a "NO MEASURED EDGE" verdict and a negative
  full-history P&L on his own account. The honesty apparatus is real and
  internally consistent. That raises confidence in the *measurement
  design*; it is not evidence any strategy here makes money — by the
  repo's own measurement, the flagship account's strategy did not beat
  the book.

## How it maps to our project

Our project: a ~$40 Robinhood learning account, run as an honest
experiment whose wins sometimes cover a monthly subscription. Standing
rules: no bet over 10% of the account, stop and review if it drains to
$10, sweep and bank anything above stake plus one month's subscription.
What transfers, and what has to change:

**Lift nearly as-is (the scorekeeping core):**

1. **The decision journal.** A JSONL journal in the watermelonmowmoney
   folder, one record written *before* each bet resolves, carrying:
   timestamp, instrument (ticker or event), side/direction, stake, price
   paid, our own stated probability or expected move *before* the event,
   a one-line rationale, a category tag (e.g. `fed-watch`, `btc-15min`,
   `earnings`), and `outcome: null`. For the 15-minute bitcoin bets and
   any binary-style wagers, `price` is the implied probability, exactly
   as on Kalshi, so the math below works unchanged. For stock positions
   (the Fed-watch names), record entry price and the benchmark price
   (VOO) at entry so "did we beat just owning the index" is computable
   from the record, not from memory.
2. **Outcomes from the authoritative source only.** For Robinhood that is
   the account's own order/settlement history read through our connector
   (order fills and realized results), never our recollection of how a
   bet "went". Reconciliation rules copy directly: outcomes are filled
   once and never rewritten; a bet that didn't execute is voided, not
   scored; an unresolved bet is pending, not counted.
3. **Edge vs. the book.** For binary bets: realized win rate minus mean
   price paid — the direct test of "are we beating the market or just
   feeling good". For stock picks: realized return minus the VOO control's
   return over the same window (the Fed-watch design already built this
   yardstick in). Report both, separately, the way the repo separates
   strategy edge from blended account equity — our Public trio, the
   Robinhood bets, and the account balance are three different numbers
   and must never be blended into one "we're up" figure.
4. **The forward-only guard.** Only bets whose outcome was genuinely
   unknown at placement count as evidence. Anything recorded after the
   fact, reconstructed, or missing timestamps goes in a visible
   "quarantined" bucket. On a $40 account the temptation is informal
   scorekeeping from memory; this guard is what makes the record a
   record.
5. **The gated verdict.** No claims about "having an eye for this" until
   at least 10 settled, forward bets — and on our sample sizes, treat
   even that as the repo does: a minimum, not a proof. The Sunday
   check-in's subscription index line should print the verdict in the
   harness's style: n, win rate vs. implied, Brier where we recorded
   probabilities, and INSUFFICIENT DATA when that's the truth.
6. **Calibration buckets.** Whenever we state a confidence ("this is a
   70% bet"), it goes in the journal as `est_prob` and gets bucketed.
   The repo's live table (predicted 73%, won 44%) is exactly the failure
   mode a learning account exists to catch.
7. **Append-only learnings with human confirmation.** Candidate lessons
   ("we lose on 15-minute bets placed in the last two minutes") are
   generated from the tables, appended to a learnings log, and stay
   candidates until Noa confirms them. Nothing auto-becomes a rule.
8. **A regenerated track-record page.** A standing page in the
   watermelonmowmoney folder, regenerated from the journal (never
   hand-edited), showing: the full history including losses, settled n,
   win rate vs. implied, calibration, per-category results, current
   blocks, and the subscription ledger (months banked by the sweep rule).
   If the summary can drift from the journal, it eventually will; the
   repo's regenerate-from-records pattern prevents that.

**Adapt before lifting:**

- **The Edge Policy gate.** The block/warning/haircut derivation maps
  cleanly (block a bet *category* with ≥5 settled bets and negative P&L;
  warn, never block, on a losing side; shrink stated confidences in
  overconfident bands). But our enforcement is procedural, not coded:
  Robinhood prediction bets are placed by Noa in the app, and our
  connector's trading tools are deliberately switched off. The policy
  becomes a printed gate in the check-in that Noa sees before betting,
  and any override gets noted in the journal — the repo's
  `policy_note` idea, kept honest by the same append-only record.
- **The risk governor.** We don't need their equity-curve governor; our
  standing rules are simpler and stricter at this scale: the 10% per-bet
  cap (which matches their per-position cap), the $10 drain floor as the
  halt (their daily-loss/drawdown halt, translated to an absolute
  floor), and the sweep rule as the profit-side ratchet (theirs has no
  equivalent — it's our subscription mechanism, and the journal should
  record sweeps as first-class events so "months paid for" is auditable).
  What we should copy is the governor's *fail-closed posture*: corrupt or
  missing state means stop, not proceed; and every halt/review event is
  written to an audit log.
- **Kelly sizing.** Their kernel plus quarter-Kelly is a reasonable
  ceiling reference, but at $40 with $4 max bets, the flat 10% cap binds
  first in almost every case. Keep the cap as the rule; use Kelly only
  as a sanity check that a proposed bet isn't oversized for its stated
  probability.

**Does not transfer:**

- All Kalshi plumbing (client, ingestion, settlements API), the MCP
  server, the dashboard, and the data-fed family pricers — venue-specific.
- The example strategies, including Safe Compounder's bump-table
  estimator. Our "strategies" are Noa's learning experiments; this repo's
  contribution to them is the scoreboard, not the plays.
- The repo's agent skill and autonomy-loop files. Our agent operates
  under our own rules (confirm before any trade, trading tools off); the
  repo's playbook, which instructs an agent to trade a live account on a
  loop and override gates with fresh research, is precisely the posture
  our project rules out.

**Bottom line for the build:** lift the journal schema, the
settlement-grounded reconciliation, edge-vs-book, the forward-only guard,
the n-gated verdict, calibration buckets, candidate learnings, and the
regenerated track-record page — as *designs to reimplement small* in the
watermelonmowmoney folder, not as code to vendor. The repo's own measured
result (no edge, negative full-history P&L, published anyway) is the
standard our scorekeeping has to meet: if our record ever says the bets
are just entertainment with a tuition cost, the system is working.
