# WatermelonMowMoney

## What this is

A man keeps a small learning account at Robinhood. The account holds about $40. The money is tuition, not savings. The season runs thirty days, one subscription cycle. The goal is modest: in a good season, the account earns enough to cover one monthly Muse Power renewal. In a plain season, it teaches him how his own bets actually do.

This folder is the toolkit that keeps that experiment honest. It has a constitution, a worksheet, a journal, and a scorekeeper. Four small Python scripts do the arithmetic. Nothing here trades. The man places every trade himself, in the Robinhood app, with his own hands.

## The constitution

The constitution lives in rules.json. A human owns that file. Every script reads it fresh on every run. No script ever writes to it. To change a rule, the human edits the file by hand.

The rules are few. The stake is $40, and household money never refills it. No bet may exceed ten percent of the current account value, which is $4 at the stake. If the account reaches $10, everything halts and the human reviews before another bet. Realized losses of $4 in one day stop entries for that day. Profit counts only once it is banked: when the account reaches the stake plus one month of subscription, that amount is swept out and the stake resets. The subscription target sits in rules.json as a blank the human fills in. While it is blank, no sweep can trigger.

scripts/bankroll.py enforces this layer. Give it the current account value, today's realized profit or loss, and total net deposits. It answers with the largest allowed bet, whether the floor halt is active, whether the daily loss cap is hit, and whether the sweep condition is met. It measures profit against net deposits, what the human actually put in, never against a flattering base. Bad input returns a halt with the reason printed. The script never guesses.

## The EV worksheet

Prediction contracts need a second gate, because a price is not just a price. scripts/ev_check.py is that gate. It follows the design of AstroTick's fee-aware decision function.

The worksheet takes three inputs: your estimated probability, the contract price, and a fee rate. The fee rate is required. Robinhood's own fee schedule for these contracts is unverified, so the script never assumes one in silence. The output always states which fee rate was used.

The fee model is the quadratic shape: fee per contract equals the rate times P times one minus P. The open fee is charged at the entry price. The close fee is charged at a price of one half, where the fee is largest, because a contract held to settlement may pay no close fee at all. The worksheet overstates the cost on purpose.

A bet is blocked when the price sits in the forbidden band in rules.json, 0.35 to 0.56, where fees peak and the spread eats the edge. A bet is blocked when the stated edge is under ten cents. A bet is blocked when the net expected value after worst-case fees is not positive. A bet placed inside the final two minutes of a window is blocked too, when the time left is supplied. The script returns pass or block, with a machine-readable reason for every block.

## The journal and the score

The journal lives at journal/decisions.jsonl. It is append-only. scripts/journal.py adds one line at a time and never rewrites an old line.

A decision is recorded before the outcome is knowable. The record carries the time, the market or symbol, the side, the price paid, the estimated probability, the size, a one-line reason, and a category. A settlement is recorded later, keyed to the decision it settles. It carries the outcome, the realized profit or loss, and the source the outcome came from. Outcomes come from the broker's own records, not from memory. A bet that never executed gets no settlement and is never scored. A bet still open is pending and is not counted.

scripts/score.py grades the journal. Its method comes from the Kalshi toolkit's edge harness. For a binary contract, the price paid is the market's own implied probability. So the edge is the realized win rate minus the mean price paid. Winning half your bets at an average price of 0.60 means the market was right and there is no edge. The score also reports a Brier score for the stated probabilities, a calibration table that sets stated probabilities beside what actually happened, and total profit or loss across every settled decision. Stock picks that recorded a benchmark price are counted against that benchmark, which is how the stock side answers whether picking beat just owning VOO.

One guard matters most. A settlement counts only when its timestamp is strictly after its decision's timestamp. Backdated or broken records are quarantined and counted in the open. And below ten forward settled probability bets, the verdict line reads NO VERDICT YET, with the count. The scorekeeper cannot flatter a thin sample.

TRACK_RECORD.md is the standing summary page. It is regenerated from score.py output. Its numbers are never edited by hand.

## The season

The season runs thirty days. The Fed watch trio and the VOO control were the first lesson: a bank, a growth stock, and a sentiment proxy, each moving for its own reason, graded against the index. The bitcoin fifteen-minute bets are the second lesson, and they are the reason the EV worksheet and the forbidden band exist.

At the end of the season, the journal says what happened. The verdict line, the edge, the calibration table, and the months banked are read from the record. If the record says the bets were entertainment with a tuition cost, the system is working.

## Where each piece came from

This toolkit is original code. Its designs were studied from four public projects, one per research note in the research folder.

The constitution and the fail-closed doctrine come from FriesTrader: one human-owned rules file, deterministic scripts for every number, an append-only log of decisions including the rejections, and loss limits measured against net deposits. Its autonomy was left behind on purpose.

The EV worksheet comes from AstroTick: a fee-aware expected-value check, a forbidden price band where fees peak, worst-case fee accounting, a refusal to bet in the final seconds of a window, and decision logs written for later grading. Its Kalshi fee constant was not copied. The fee rate here is an input, because the Robinhood schedule is a different and unverified thing.

The journal and the score come from the Kalshi AI trading bot: predictions journaled before outcomes exist, outcomes taken only from the authoritative settlement record and never rewritten, the forward-only guard, edge measured against the book, calibration buckets, and a verdict that refuses to speak below a minimum sample. That project's own published verdict on itself was no measured edge. This scorekeeper holds the same standard.

From the agentic trading desk comes the posture around the edges: clean inputs before any math, strict parsers that reject ambiguous values instead of guessing, honest reporting when data is partial, and a session habit of reconciling the local log against the broker's own order history. Its autonomous execution mandate was not adopted. Nothing from it runs here.

## The standing posture

This toolkit is advisory only. It places no orders. It previews no orders. It cancels no orders. The Robinhood connection behind it is read-only, with every order tool blocked. The human approves everything, because the human does everything: the toolkit advises, sizes, checks, and keeps the books.

No credentials, account numbers, or secrets live in this folder. No script makes a network call. Every script runs on the Python standard library alone, reads rules.json fresh, and fails closed on bad input.

## Running the scripts

Check the bankroll before a session:

    python3 scripts/bankroll.py --value 38.50 --today-pnl -1.25 --net-deposits 40

Run a prediction bet through the worksheet before placing it:

    python3 scripts/ev_check.py --est-prob 0.62 --price 0.30 --fee-rate 0.07

Record a decision when the bet is placed:

    python3 scripts/journal.py add --market KXBTC15M --side yes --price 0.30 --est-prob 0.62 --size 4 --category btc-15min --rationale "one plain line on why"

Record the settlement when the window closes:

    python3 scripts/journal.py settle --decision-id <id from the add output> --outcome win --pnl 6.00 --source "robinhood settlement"

Read the score at the end of the week, and at the end of the season:

    python3 scripts/score.py

Every script carries its own known-answer tests:

    python3 scripts/bankroll.py --selftest
    python3 scripts/ev_check.py --selftest
    python3 scripts/journal.py --selftest
    python3 scripts/score.py --selftest
