# AstroTick — Analysis for WatermelonMowMoney

Source: github.com/Razzleberryss/AstroTick, cloned shallow to `~/workspace/research_notes/watermelonmowmoney-src/astrotick` on 2026-12-08 and read in full (code, not just README). Nothing from the repo was executed or installed. License: Apache-2.0.

## What it is

A rule-based Python trading bot for Kalshi's crypto Up/Down 15-minute prediction markets: BTC by default (`KXBTC15M`), with optional parallel ETH and SOL series. Every few seconds it builds a signal from settlement-index momentum and orderbook skew, filters the trade through a fee-aware expected-value check and a risk manager, and places immediate-or-cancel limit orders through Kalshi's Trade API v2.

The repo contains two generations of the bot:

- The **legacy loop** (`bot.py`, `strategy.py`, `risk_manager.py`, `config.py`), guarded behind `LEGACY_BOT=1`. This is where the momentum + skew composite signal and the original fee-aware decision function live.
- The **engine** (`engine/`, run as `python -m engine.runner`), a demo-first rewrite with a proper probabilistic fair-value model, Decimal money math, hard risk caps, a fail-closed order cutoff, and an append-only decision log. This is the generation worth learning from.

It also has a `backtest/` package that replays historical markets through the same strategy, fair-value, risk, and order-gateway code (no orders sent, no keys read), and a large test suite (29 test files, including `test_safety_gates.py` and `test_money_path_fixes.py`).

## Architecture

One synchronous decision cycle (legacy poll interval 10s; the engine runs per invocation or looped):

1. **Discovery** (`engine/discovery.py`, `engine/public_read.py`): find the currently open 15-minute markets from public endpoints.
2. **Index series** (`engine/index_series.py`): parse the event's own settlement-index feed (Kalshi `/live_data/events/{ticker}`, CF Benchmarks) into timestamped prints; can identify which per-second samples are already locked in the final minute.
3. **Volatility** (`engine/vol.py`): realized sigma from log returns of index prints, blended short/long windows.
4. **Fair value** (`engine/fair_value.py`): probability that the settlement average finishes at or above the strike.
5. **Strategies** (`engine/strategies.py`): turn fair value plus the book into at most one quote intent per market.
6. **Risk** (`engine/risk.py`): hard caps checked before any order.
7. **Order gateway** (`engine/orders.py`): the only path to the exchange; enforces the near-close cutoff and the risk check inside the submit path itself, not just in strategy code.
8. **Decision log** (`engine/decision_log.py`): one JSON line per decision, trade or no-trade, written every cycle.
9. **State store** (`engine/state_store.py`): tracked orders, positions, and daily PnL, persisted so limits survive restarts.

The legacy path adds an **envelope layer** worth knowing about: every order result is a structured JSON envelope (`kalshi_inprocess_orders.py`), `kalshi_agent_envelope.py` holds a `DECISION_POLICY` mapping each response code to three flags (retryable, halt_trading, requires_human_review), and `agent_decision_engine.py` deterministically maps envelopes to CONTINUE / RETRY / RETRY_AND_ESCALATE / ESCALATE_TO_HUMAN / HALT_TRADING, failing closed to HALT_TRADING on malformed input.

## The useful parts

### 1. The fee-aware expected-value check — `strategy.py`, `decide_trade_fee_aware()`

The single most transferable mechanism in the repo. It is a pure function: given the market's YES price and a model probability, it returns BUY_YES, BUY_NO, or NO_TRADE plus a size. The gauntlet, in order:

- **Mispricing**: `model_p − market_p` must clear `MIN_EDGE_PCT` (default 0.10, i.e. a full 10 cents of disagreement with the market) before anything else is considered.
- **Forbidden price band**: trades are refused outright when the YES price sits between `FORBIDDEN_PRICE_LOW` (0.35) and `FORBIDDEN_PRICE_HIGH` (0.56). This is where the quadratic fee `P(1−P)` is near its maximum and the spread eats the edge — the middle of the book is structurally unprofitable for a taker.
- **Edge-scaled sizing**: size interpolates from `BASE_SIZE` (1 contract) at minimum edge to `MAX_SIZE` (10) at `MAX_EDGE_PCT` (0.30), with deliberate half-up rounding.
- **Net EV after worst-case fees**: open fee `ceil(0.07 · C · P · (1−P))`, plus a close fee computed at `P_exit = 0.5` — the price that *maximizes* the fee — because a position held to settlement pays no close fee, so this deliberately overestimates cost. The trade dies if expected net value per contract is below `MIN_EXPECTED_NET_PER_CONTRACT`.

The engine's version of the fee math is cleaner: `engine/fees.py` builds a `FeeSchedule` from the series' own API payload (`fee_type`, `fee_multiplier`), does everything in `Decimal` with explicit ceiling rounding, charges takers 0.07 and makers 0.0175 on the quadratic schedule, and — the telling detail — if the fee type cannot be read, it *assumes maker fees exist* rather than assuming zero. Unknown costs are priced as costs, never as free.

### 2. Settlement-index fair value — `engine/fair_value.py` (with `engine/vol.py`, `engine/index_series.py`)

The engine does not trade on a score; it prices the actual settlement rule. Kalshi's 15-minute contract settles on the average of 60 one-second samples of the index in the final minute; YES wins if that average is at or above the strike. `fair_value_yes()` computes P(average ≥ strike) under driftless Brownian motion using the exact pairwise-min variance of a sampled average, and inside the final minute it substitutes the already-observed **locked samples** for the elapsed seconds, so the probability sharpens as the window closes. It returns `None` — refuses to price — when locked samples are missing, when sigma is zero, or when inputs are unusable. Sigma comes from `engine/vol.py`: per-second log-return volatility of the index prints, blended across short and long lookback windows.

### 3. Settlement-index momentum — `index_feed.py`, `momentum_from_closes()`

The legacy signal, and the idea is the source, not the formula: momentum is the percent change over `MOMENTUM_LOOKBACK_BARS` (5) one-minute bars **of the event's own settlement index**, normalized by a full-scale percent and clipped to [−1, 1]. Because the signal is computed on the exact number the contract settles on, there is no basis mismatch against an external exchange price. The yfinance spot feed survives only as a fallback, and `strategy.py` gives that fallback a hard staleness expiry (180s): a dead feed returns None and the cycle is skipped, rather than trading on a direction from several windows ago.

### 4. Orderbook skew — `strategy.py` `get_orderbook_skew()`, `orderbook_utils.py` `get_weighted_bid_liquidity()`

Skew is computed from price-weighted bid liquidity: each of the top 10 bid levels per side contributes `price × size`, and `skew = (YES_liq − NO_liq) / (YES_liq + NO_liq)` in [−1, 1]. The legacy composite is `0.6 · momentum + 0.4 · skew`, mapped to a model probability as `mid + composite · 0.5`, clipped to [0.01, 0.99], and rejected if it deviates from the mid by more than `MAX_PRICE_DEVIATION` (0.20) — a plausibility cap on the model's own confidence. Supporting guards in `generate_signal()`: a ghost-book check (spread ≥ 0.99 means a dead book, skip), a max-spread/slippage check, and side-aware minimum depth on the side being entered (you exit into your own side's bids, so that side needs depth).

The engine's book handling (`engine/book.py`) carries a principle worth copying verbatim: **bids only, no invented asks**. YES ask is derived as 1 − best NO bid and only when that bid exists; a one-sided book stays one-sided; a crossed book is flagged, never traded through blindly.

### 5. The decision log and later scoring — `engine/decision_log.py`, record schema in `engine/runner.py`, scoring in `backtest/report.py`

This is the scorekeeping machinery our project actually wants. Every cycle appends one JSON line to `logs/decisions.jsonl`, **including the no-trade decisions**, with:

- `ts` (UTC ISO), `ticker`, `tau_seconds` (seconds to close)
- `inputs`: spot, strike, sigma, locked samples, sample count, vol parameters, fee type, and the full fair-value breakdown (`fair_value.as_log_dict()`: probability, expected average, std of the average, locked/future sample counts)
- `fair_value_yes` and the `book` snapshot (yes/no bid and ask, crossed flag)
- `action` and a machine-readable `reason` (`daily_loss_kill`, `stale_feed`, `cutoff`, `strategies_disabled`, `no_fair_value`, …)
- `strategy`, the full `intents` list (side, limit price, count, human-readable reason), the `gateway` outcome counts, and the run `mode`

The log writer scrubs secret-looking keys (`api_key`, `private_key`, `signature`, `token`, …) recursively before writing and chmods the file 0600. Scoring lives in `backtest/report.py`: Brier score and log loss over (predicted probability, outcome) pairs, bucketed by time-to-close, plus per-market edge and hit rate reported with standard error and a t-stat — i.e. it grades calibration, not just wins. The legacy loop keeps a second, simpler ledger: `trades.csv` via `risk_manager.py`, from which daily trade count and realized PnL are rebuilt on restart so the daily-loss gate cannot be dodged by restarting the bot.

### 6. Smaller mechanisms worth lifting

- **Settlement reconciliation** (`bot.py` position management): a position that cannot be exited before close is reconciled at settlement (100c or 0c, `exit_reason=settled`) so settlement losses count against the daily-loss limit instead of silently vanishing from the books.
- **Record only actual fills**: orders are IOC and never auto-retried; a total miss records no position, a partial fill is booked at its real average price.
- **Exits are exempt from the entry price band**: the 10–90c entry filter does not trap a position that needs to be sold outside it.
- **Backtest honesty conventions** (`backtest/FILL_MODEL.md`, `backtest/run.py`): conservative fill model by default, a fixed out-of-sample split date, chunked replay that must aggregate to the same counts as a single load.

## Risk rules and guardrails

**Engine risk caps** (`engine/risk.py`, defaults in `engine/settings.py`), checked in `RiskBook.check_order()` with reason-coded rejections: max 1 contract per market, 2 contracts total, $25 total across all open windows, $10 max daily realized loss (`daily_loss_kill`), and a stale-feed block (feed older than 15s, or of unknown age, refuses new orders).

**Legacy risk manager** (`risk_manager.py`, defaults in `config.py`): $10 max per trade, 3 open positions, $50 total exposure, $10 daily loss cap, 20 entries per UTC day, entry prices restricted to 10–90c. Daily limits block new entries while open positions continue to be managed and exited.

**The live-trading gates.** Real orders require two independent switches, both off by default:

1. `DRY_RUN=false` (default `true`: orders are logged and simulated, never sent), **and**
2. `KALSHI_TRADING_LIVE=1` set to exactly `1` — with only the first gate open, the envelope layer rejects every order with `LIVE_TRADING_BLOCKED`.

Production is a second two-key gate on top: `KALSHI_ENV=prod` **and** `KALSHI_ALLOW_PROD=1`, with a printed warning banner; the code default environment is demo. The engine runner adds a balance gate before any live send: the funding shard's balance must be known and above `MIN_SHARD_BALANCE_DOLLARS`, and an unknown or zero balance refuses orders. A third, independent kill switch exists alongside the gates: if the `STOP_TRADING` file exists (default path `~/.openclaw/workspace/STOP_TRADING`), all order placement halts immediately; the decision engine writes this file itself on a HALT_TRADING outcome.

**The near-close cutoff** (`engine/cutoff.py`), the strongest single guardrail in the repo: no order creates, amends, or size decreases inside T-50 seconds of a market's close, plus a clock-skew margin (default 2s). The 50s floor is an owner rule ("never trade in the last 45 seconds") that configuration *cannot lower* — the loader clamps attempts and the dataclass raises. It is enforced in the gateway's submit path, a strategy that does not know a market's close time cannot submit at all (missing close time fails closed), and cancels are always allowed so resting orders can still be pulled. Positions inside the cutoff are held to settlement, never force-flattened.

**Exit rules** (legacy loop): stop-loss at entry −20c, take-profit at entry +30c, optional signal-reversal exit when the signal flips against the position with sufficient confidence, and a timed expiry exit before close.

## What to avoid

- **The strategies as strategies.** The repo says so itself. `engine/strategies.py` opens with: "Neither strategy is claimed to have an out-of-sample edge. The fade study found no retail-fade edge that survived fees." Both engine strategies (`ExtremeFade`, `FavoriteMaker`) default to disabled and exist to be paper-tracked. The backtest README likewise warns that the fade study's +5.4c figure was a taker execution and the maker replay should not be expected to reproduce it. Anyone citing AstroTick as a proven money-maker is misreading it; its value is the machinery and the honesty.
- **The legacy composite as a probability.** `mid + composite · 0.5` with 0.6/0.4 weights is an admitted heuristic. The engine's settlement-average model supersedes it; do not lift the composite without the fair-value upgrade.
- **`reddit_time_delay`** (`strategy.py`): a copied forum strategy (late-window price trigger with a stop). It has no model and no fee logic at all.
- **The legacy `bot.py` path generally**: duplicated logic, looser types, integer cents. The engine is the reference implementation.
- **Kalshi plumbing**: `kalshi_client.py`, CreateOrderV2 single-book semantics, RSA/Ed25519 request signing, balance shards, and the OpenClaw coupling (`openclaw_kalshi.py`, the STOP file living in an OpenClaw workspace path) are platform-specific and transfer nowhere.
- **The default dollar limits as sizing guidance**: the legacy defaults ($50 total exposure) exceed our entire bankroll. The *shape* of the caps transfers; the numbers must not.
- **yfinance as anything but a fallback**: the repo's own evolution away from it is the lesson.

## Red flags and trust notes

- **No malicious patterns found in a full read.** Network hosts in the code are Kalshi API and demo hosts plus localhost for the dashboard. The alarming-looking strings in the tree (`evil.example`, `notkalshi.com`, `kalshi.com.evil.example`) are inside the test suite, exercising URL allowlist validation. The only subprocess use is `cli_executor.py` wrapping the repo's own `openclaw_kalshi.py`. No eval/exec or shell-outs in the trading path.
- **Good hygiene**: secrets are never printed (the runner checks the key file exists without reading it aloud), the decision log scrubs secret-shaped keys, money math in the engine is `Decimal` throughout, dependencies are mainstream (requests, cryptography, numpy, the official `kalshi-python-sync` SDK), and CI runs Bandit and CodeQL alongside the tests.
- **Self-flagged unknowns**: the code is candid about its own unverified assumptions, which raises trust in the rest. `engine/fair_value.py` states its settlement sampling window "is UNVERIFIED as the official settlement sampler"; `engine/fees.py` flags the fee rounding quantum as unverified. Treat those two spots — the settlement rule and the fee schedule — as claims to re-verify against any new platform, never as ground truth.
- **Maturity caveat**: this is a small single-author project, and the engine generation is a recent (October 2026) rewrite. The test suite is extensive for its size, but the fair-value engine has little live history behind it. Trust the design patterns; verify every platform constant.
- This analysis is from reading only. No repo code was run, so nothing here certifies runtime behavior.

## How it maps to our project

Our situation: the same bet shape played **by hand** on Robinhood (bitcoin up/down over 15 minutes, Robinhood prediction markets). Robinhood's agent MCP exposes no prediction-market order tool, so execution stays manual — which means what we lift from AstroTick is the brain and the books, not the hands. Concretely:

1. **A pre-bet EV check, on paper, before each bet.** AstroTick's `decide_trade_fee_aware()` becomes a four-line worksheet: state your own probability the window finishes up; edge = your probability − the contract price; subtract the *actual* cost of the bet; bet only if what remains clears a minimum edge (AstroTick demands a full 10 points of mispricing before fees — a human gut feeling should be held to at least that bar). The one thing that must **not** be copied is the 0.07 constant: that is Kalshi's quadratic fee schedule. Robinhood's event-contract pricing and fees are a different schedule and have to be looked up and written into our own version of `engine/fees.py` before any EV number is real.
2. **A forbidden band of our own.** The 0.35–0.56 refusal band exists because fees peak mid-book. Robinhood's fee shape will put the dead zone somewhere specific; once its schedule is known, we derive our band the same way and treat mid-priced contracts as structurally unbettable rather than tempting.
3. **Watch the settlement source, not a chart.** The settlement-index lesson transfers directly: Robinhood's 15-minute BTC markets settle on a specified price source. The bettor's screen should show that source. A signal read off a different exchange's price carries exactly the basis mismatch AstroTick engineered away.
4. **A decisions log for manual bets.** Adopt the `decisions.jsonl` schema nearly as-is, minus the order-gateway fields: timestamp, window, seconds remaining at bet time, the settlement-source price, the contract price paid, side, size, fee, *your stated probability*, and a one-line reason — plus a settlement entry when the window closes. Logging the no-bet windows where a bet was considered matters too; that is what makes the log a calibration record instead of a highlight reel. Weekly, grade it the `backtest/report.py` way: Brier score of your stated probabilities against outcomes, **benchmarked against the Brier score of the market prices themselves**. If your probabilities do not beat the market's own prices as forecasts, there is no edge, only entertainment — which is a fine thing to know for certain at $4 a bet.
5. **Risk rules, translated.** Our standing rules ($40 bankroll, no bet over 10% of the account = $4, stop and review when the account reaches $10) map onto AstroTick's cap *shapes*: the per-bet cap is its per-market cap; the $10 floor is its daily-loss kill made permanent rather than daily; and its restart-proof daily stats are why our log, not memory, must be the source of truth for the bankroll. One addition worth stealing outright: a daily loss cap (AstroTick's is $10) as a *session* rule inside the overall floor, so one bad evening cannot spend the whole distance to the floor at once.
6. **A manual cutoff.** AstroTick refuses to trade inside T-50s because late-window prices are noise and the samples are locking. The human version: no new bets inside roughly the final two minutes of a Robinhood window unless the outcome is already effectively decided by the settlement average — chasing the last minute is paying the maximum fee for the minimum information.
7. **Paper first.** The repo's deepest habit is that everything defaults to simulation and strategies earn live status through the log. Our equivalent: run the worksheet and the log for a couple of weeks of real windows at minimum size before treating any pattern as real. The log is the tuition receipt either way.
