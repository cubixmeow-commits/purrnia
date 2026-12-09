# WatermelonMowMoney

## What this is

A man keeps a small learning account at Robinhood. The account holds about $40. The money is tuition, not savings. The season runs thirty days, one subscription cycle. The goal is modest: in a good season, the account earns enough to cover one monthly Muse Power renewal. In a plain season, it teaches him how his own bets actually do.

This folder is the toolkit that keeps that experiment honest. It has a constitution, a worksheet, a journal, and a scorekeeper. A handful of small Python scripts do the arithmetic. Nothing here trades. The man places every trade himself, in the Robinhood app, with his own hands.

## The constitution

The constitution lives in rules.json. A human owns that file. Every script reads it fresh on every run. No script ever writes to it. To change a rule, the human edits the file by hand.

The rules are few. The stake is $40, and household money never refills it. No bet may exceed ten percent of the current account value, which is $4 at the stake. If the account reaches $10, everything halts and the human reviews before another bet. Realized losses of $4 in one day stop entries for that day. Profit counts only once it is banked: when the account reaches the stake plus one month of subscription, that amount is swept out and the stake resets. The subscription target sits in rules.json as a blank the human fills in. While it is blank, no sweep can trigger.

scripts/bankroll.py enforces this layer. Give it the current account value, today's realized profit or loss, and total net deposits. It answers with the largest allowed bet, whether the floor halt is active, whether the daily loss cap is hit, and whether the sweep condition is met. It measures profit against net deposits, what the human actually put in, never against a flattering base. Bad input returns a halt with the reason printed. The script never guesses.

## The EV worksheet

Prediction contracts need a second gate, because a price is not just a price. scripts/ev_check.py is that gate. It follows the design of AstroTick's fee-aware decision function.

The worksheet takes three inputs: your estimated probability, the contract price, and the fee picture. It runs in two fee modes, and the output always states which mode and parameters were used. In generic mode the fee rate is a required input and is never assumed in silence. In robinhood mode the worksheet uses the schedule in FEES.md, with the Gold rate available on a flag. The next section gives that schedule.

The fee model is the quadratic shape: fee per contract equals the rate times P times one minus P. The open fee is charged at the entry price. The close fee is charged at a price of one half, where the fee is largest, because a contract held to settlement may pay no close fee at all. The worksheet overstates the cost on purpose.

A bet is blocked when the price sits in the forbidden band in rules.json, 0.35 to 0.56, where fees peak and the spread eats the edge. A bet is blocked when the stated edge is under ten cents. A bet is blocked when the net expected value after worst-case fees is not positive. A bet placed inside the final two minutes of a window is blocked too, when the time left is supplied. The script returns pass or block, with a machine-readable reason for every block.

## The fee schedule

FEES.md holds what Robinhood actually charges, as reported by four secondary sources consistently quoting Robinhood's official help center, schedule effective June 1, 2026. Verify in the app before relying on it. The short version: commission per contract is k times P times one minus P, with k at 0.10 standard or 0.05 with Gold, capped at one cent per contract, plus an exchange fee of up to one cent per contract. Fees are charged on opening and closing trades, and a contract held to settlement has no closing trade. Worst case, all in, at mid prices: two cents per contract per side.

scripts/fees.py is the fee module both modes of the worksheet use. Run it on its own to see what a price costs:

    python3 scripts/fees.py --price 0.50
    python3 scripts/fees.py --price 0.90 --contracts 100

At our size the numbers stay small. A $4 bet near 50 cents is about 8 contracts, and its worst case entry fees are about $0.16.

## The journal and the score

The journal lives at journal/decisions.jsonl. It is append-only. scripts/journal.py adds one line at a time and never rewrites an old line.

A decision is recorded before the outcome is knowable. The record carries the time, the market or symbol, the side, the price paid, the estimated probability, the size, a one-line reason, and a category. A settlement is recorded later, keyed to the decision it settles. It carries the outcome, the realized profit or loss, and the source the outcome came from. Outcomes come from the broker's own records, not from memory. A bet that never executed gets no settlement and is never scored. A bet still open is pending and is not counted.

Every settled loss also owes the journal a loss tag: exactly one cause from a fixed list of ten, chosen as the first cause that showed up in time, with the evidence for it, or the word "missing" where the evidence was never recorded. A guessed cause is worse than a missing one, because the record would trust it. The scorekeeper groups losses by cause, so the end-of-run review reads which mistake cost the money, in dollars, instead of trading impressions. The cause list lives in scripts/journal.py and changes only by a deliberate human edit, never mid-argument.

scripts/score.py grades the journal. Its method comes from the Kalshi toolkit's edge harness. For a binary contract, the price paid is the market's own implied probability. So the edge is the realized win rate minus the mean price paid. Winning half your bets at an average price of 0.60 means the market was right and there is no edge. The score also reports a Brier score for the stated probabilities, a calibration table that sets stated probabilities beside what actually happened, and total profit or loss across every settled decision. Stock picks that recorded a benchmark price are counted against that benchmark, which is how the stock side answers whether picking beat just owning VOO. The report also keeps the trials count in plain sight: ideas tried means every decision placed plus every bet the gates blocked, overall and per category, so a surviving strategy's numbers are always read against the full set of attempts that produced it, not only the trades that ran.

One guard matters most. A settlement counts only when its timestamp is strictly after its decision's timestamp. Backdated or broken records are quarantined and counted in the open. And below ten forward settled probability bets, the verdict line reads NO VERDICT YET, with the count. The scorekeeper cannot flatter a thin sample.

TRACK_RECORD.md is the standing summary page. scripts/track_record.py regenerates it from the journal. Its numbers are never edited by hand.

## Reading the account: the bridge

scripts/bridge.py is the one place the toolkit touches the broker, and it only reads. It calls the read-only Robinhood connector, selects the agent account, takes its total value and cash, and runs the bankroll gate on the real numbers. Net deposits are an input: pass them when you know them. When they are absent, the bridge still reports, with the profit against deposits marked unknown rather than guessed. Any failure at any step prints a halt with the reason.

    python3 scripts/bridge.py --net-deposits 40

## The one door: the session

scripts/session.py is the pre-bet flow every prediction bet goes through. It runs the bankroll gate and the EV worksheet in one pass. The account value comes from an argument, or live through the bridge on a flag. If both gates pass, the decision is written to the journal and the script prints the decision id. The bet itself is then placed by hand, in the app, as always. If either gate blocks, the script prints every block reason and writes a blocked record to the journal, so the saves are on the record too. The scorekeeper counts those as gate saves and never scores them as bets.

    python3 scripts/session.py --market KXBTC15M --est-prob 0.62 --price 0.30 --size 4 --value 40 --fee-mode robinhood --rationale "momentum still rising"

## The track record page

scripts/track_record.py rebuilds TRACK_RECORD.md from the journal, using the same scoring code as the scorekeeper, so the page can never drift from the report. It fills in the verdict, the edge, the Brier score, the calibration summary, the gate saves, and the months banked from any sweep events in the journal. The season dates stay blank. When a season starts is a human fact, and the human writes it in.

    python3 scripts/track_record.py

## The season

The season runs thirty days. The Fed watch trio and the VOO control were the first lesson: a bank, a growth stock, and a sentiment proxy, each moving for its own reason, graded against the index. The bitcoin fifteen-minute bets are the second lesson, and they are the reason the EV worksheet and the forbidden band exist.

At the end of the season, the journal says what happened. The verdict line, the edge, the calibration table, and the months banked are read from the record. If the record says the bets were entertainment with a tuition cost, the system is working.

## Where each piece came from

This toolkit is original code. Its designs were studied from four public projects, one per research note in the research folder.

The constitution and the fail-closed doctrine come from FriesTrader: one human-owned rules file, deterministic scripts for every number, an append-only log of decisions including the rejections, and loss limits measured against net deposits. Its autonomy was left behind on purpose.

The EV worksheet comes from AstroTick: a fee-aware expected-value check, a forbidden price band where fees peak, worst-case fee accounting, a refusal to bet in the final seconds of a window, and decision logs written for later grading. Its Kalshi fee constant was not copied. The Robinhood schedule here comes from FEES.md, and the generic mode still takes any rate as an input.

The journal and the score come from the Kalshi AI trading bot: predictions journaled before outcomes exist, outcomes taken only from the authoritative settlement record and never rewritten, the forward-only guard, edge measured against the book, calibration buckets, and a verdict that refuses to speak below a minimum sample. That project's own published verdict on itself was no measured edge. This scorekeeper holds the same standard.

From the agentic trading desk comes the posture around the edges: clean inputs before any math, strict parsers that reject ambiguous values instead of guessing, honest reporting when data is partial, and a session habit of reconciling the local log against the broker's own order history. Its autonomous execution mandate was not adopted. Nothing from it runs here.

## The standing posture

This toolkit is advisory only. It places no orders. It previews no orders. It cancels no orders. The Robinhood connection behind it is read-only, with every order tool blocked. The human approves everything, because the human does everything: the toolkit advises, sizes, checks, and keeps the books.

No credentials, account numbers, or secrets live in this folder. Every script runs on the Python standard library alone, reads rules.json fresh, and fails closed on bad input. Only bridge.py touches the network, and only by calling the read-only connector client to read the account. Every other script works from local files alone.

## Running the scripts

Check the bankroll before a session:

    python3 scripts/bankroll.py --value 38.50 --today-pnl -1.25 --net-deposits 40

Run a prediction bet through the worksheet before placing it:

    python3 scripts/ev_check.py --est-prob 0.62 --price 0.30 --fee-rate 0.07
    python3 scripts/ev_check.py --est-prob 0.62 --price 0.30 --fee-mode robinhood

Or run the whole pre-bet session in one door, which checks the bankroll and the worksheet and journals the outcome either way:

    python3 scripts/session.py --market KXBTC15M --est-prob 0.62 --price 0.30 --size 4 --value 40 --fee-mode robinhood --rationale "momentum still rising"

Read the live agent account and run the bankroll gate on it:

    python3 scripts/bridge.py --net-deposits 40

See what a contract price costs under the schedule:

    python3 scripts/fees.py --price 0.50

Record a decision when the bet is placed:

    python3 scripts/journal.py add --market KXBTC15M --side yes --price 0.30 --est-prob 0.62 --size 4 --category btc-15min --rationale "one plain line on why"

Record the settlement when the window closes:

    python3 scripts/journal.py settle --decision-id <id from the add output> --outcome win --pnl 6.00 --source "robinhood settlement"

Read the score at the end of the week, and at the end of the season:

    python3 scripts/score.py

Regenerate the track record page from the journal:

    python3 scripts/track_record.py

Every script carries its own known-answer tests:

    python3 scripts/bankroll.py --selftest
    python3 scripts/fees.py --selftest
    python3 scripts/ev_check.py --selftest
    python3 scripts/journal.py --selftest
    python3 scripts/score.py --selftest
    python3 scripts/bridge.py --selftest
    python3 scripts/session.py --selftest
    python3 scripts/track_record.py --selftest
