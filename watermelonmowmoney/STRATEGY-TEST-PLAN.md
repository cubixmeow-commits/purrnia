# Strategy Test Plan

Status: working plan, written 2026-12-08, before the first funded bet. Every test here is pre-registered: the rules, the sample, and the kill criterion are written down before any results exist, and they do not change mid-test. Changing a rule starts a new test with a new name.

The evidence base is the two research reports filed beside this plan (ai-trading-what-works-report.md and robinhood-no-debt-catalogue-report.md). Where a test rests on a finding, the finding is named. Where a test rests on a hope, it is labeled a hope.

## A note on combinations

Combining strategies does not create profit. A combination of negative-expectancy bets is a negative-expectancy portfolio with smoother losses. Combinations earn their keep two ways only: by holding one position whose job is to be the yardstick (the index control), and by running independent tests in parallel so the season produces more than one answer. If anything on this slate makes money, it will be because one specific slice of the market is mispriced by more than the fees, not because several mediocre bets were stacked.

## The slate

### Control: the index position

Not a test. A broad-market index position (VOO or equivalent) held in the cash account, against which every active test is measured, the same design as the Fed watch. If an active test cannot beat simply owning the market over the season, the test's answer is in.

### Test 1: Favourite side, held to settlement — RETIRED before start (Noa, 2026-12-08)

Status: retired at Noa's direction on the day it was slated, before any bet was placed. Zero contracts were bought and no money was risked on it. Noa's call: steer away from prediction markets and build a legitimate portfolio instead, with the betting lane on stocks and research-backed strategies. The research behind this test stays filed in the research folder; the test may only return as a new, explicit author decision. Test 2, which depended on this test's markets, is retired with it.

The claim: prediction contracts priced as favourites win more often than their price implies. The favourite-longshot bias is one of the best-documented effects in this market (the Kalshi record: contracts at 5 cents won 4.18 percent of the time; the only profitable slice in 46,282 contracts was buyers at 50 cents and up, about +2.6 percent gross). Fees also shrink as prices move away from 50 cents, because the fee follows price times one minus price. This is the strongest evidence-backed hypothesis available inside Rule 1.

The rules: buy only contracts priced 0.60 to 0.92 (outside the constitution's forbidden band, clear of longshot territory). Limit orders only, at the ask or better. Hold to settlement; no early exits. Every bet passes the session gate (bankroll check plus EV worksheet) and is journaled with an honest estimated probability before settlement. Size follows the constitution.

The sample and the verdict: the score report's verdict governs, and the research report's statistics govern expectations. Fifty settled bets is a first read, not a proof; distinguishing a small real edge from luck takes hundreds. The kill criterion: if after 50 settled bets the win rate is below the mean price paid plus the measured fee drag, the test stops and the finding is filed.

### Test 2: Limit orders against market orders — RETIRED with Test 1 (2026-12-08)

Status: retired before start, with the prediction-market lane it served. The execution question it asked (do limit orders beat market orders after fees) survives in spirit in the stock lane, where the same journal discipline records order type on every live order.

The claim: the profitable Kalshi slice was makers, not takers. Posting limit bids one to two cents under the ask on contracts at 50 cents and up may capture part of the spread that takers pay. This tests execution, not prediction, so it can be measured on fewer samples: fill rate, average price improvement, and missed fills, logged per order.

The rules: same markets and price floor as Test 1. Alternate limit and market entries in matched pairs where practical, and journal the order type on every record. Caveat, labeled unverified: how Robinhood routes event-contract limit orders to its partner exchanges is not fully documented in public sources, so this test measures what actually happens to our orders rather than assuming maker economics.

### Test 3: Fifteen-minute bitcoin momentum, paper only

The claim: price movement in the settlement index near the end of a 15-minute window predicts the settlement. This is AstroTick's hypothesis, and the evidence report is against it: market makers reprice off the settlement index within seconds, and no retail edge after fees has been demonstrated. It is on the slate because it is cheap to falsify and Noa's own bets live in this market.

The rules: paper only, in a separate paper journal, never the live one. At three minutes before each chosen window closes, record the signal, the contract price at that moment, and the side the rule would take. Settle against the actual outcome. One hundred paper samples minimum. Graduation criterion: the paper record must show an edge at least twice the measured fee drag before a single real dollar is risked, and graduation is Noa's decision, not the plan's.

### Test 4: A simple trend rule on stocks, paper only

The claim: a pre-registered monthly trend or momentum rule on a small set of large stocks beats buy-and-hold on a risk-adjusted basis. The evidence is real but slow (trend following has been positive across many decades in diversified form) and a 30-day window cannot prove it. This test exists to build the habit of following a written rule exactly, on the Fed watch names plus the index, with decisions journaled monthly in the paper journal.

### Test 5: Earnings drift, the lead live test (paper record continues alongside)

Status: promoted to the lead live test at Noa's direction (2026-12-08), when the betting lane moved from prediction markets to research-backed stock strategies. Its working home is the earnings folder (`earnings/README.md` in this directory): the watchlist, the calendar, and one card per report carrying expectations, the print, the verdict, and the entry and exit. If it is not on a card there, it does not get traded. The live form keeps every rule below unchanged: one position at a time in the MCP account at the fixed $10 notional, entered only on a qualifying beat, exited exactly 20 trading days later, executed through the gated connector flow (bankroll check, journal, review, proposal, the author's tap, verified fill). The paper record continues across the full watchlist in parallel, because one live position at a time builds the sample slowly and the paper journal is where the statistical read will come from. First possible live entries: Broadcom and Adobe report Wednesday December 9; if either prints a qualifying beat, its entry window is the first regular-session price on Thursday December 10.

The claim: stocks that beat earnings expectations and raise or reaffirm guidance keep drifting upward for weeks after the report (post-earnings announcement drift, documented since Bernard and Thomas). The published returns come from diversified portfolios, so at single-name scale the gaps will be noisy; that is what the paper journal is for. Trading the announcement itself is not part of this test: no entries before the print, no entries in the first reaction, and no options, whose premiums inflate before the report and collapse after it.

The rules: a fixed watchlist of large, liquid names (the Fed watch trio plus the major index heavyweights). When a watchlist company reports an earnings per share and revenue beat with guidance raised or reaffirmed, record a buy of a fixed $10 notional at the first regular-session price observable the next morning, with the reported figures journaled at entry; live if the sleeve is free, paper otherwise. Exit exactly 20 trading days later at the observed price. No discretion at either end. Every trade is benchmarked against the index over the same window. Twenty completed trades in the paper record minimum before any statistical read. The author's promotion decision of 2026-12-08 stands in place of the usual graduation bar for the live sleeve; the live sleeve risks tuition-scale money while the paper record builds the evidence.

### Test 6: The earnings gap rule, paper only (Noa's design)

The claim, in Noa's words: buy the stock the day before the earnings call, sell immediately if it drops slightly after the call, and if it goes up, let it run and then sell. The known objection is mechanical: earnings moves are gaps, not slides, so a stop set a few percent below the close will usually be jumped over and filled at the first existing price, far below the stop. This test exists to measure that objection in our own numbers rather than settle it by argument.

The rules: same watchlist as Test 5. Paper buy a fixed $10 notional at the close on the day before a scheduled report. Downside exit: a stop at 3 percent below the entry; the recorded fill is the first observable price after the report, whatever it is, and the gap between the stop price and the recorded fill is journaled on every trial, win or lose. Upside exit: sell at 8 percent above the entry, or after 5 trading days, whichever comes first. Twenty trials minimum. The headline measurement is the average realized downside exit versus the 3 percent the stop promised. Graduation follows the house bar: a paper edge at least twice realistic costs, and Noa's decision.

## Combinations

Two kinds, kept separate. A portfolio combination splits the stake across independent tests at fixed shares, each with its own journal and verdict; the current season shape is the index control plus the favourite-side sleeve, with all paper tests running free alongside. That combination buys information and caps damage; it does not manufacture edge, and no test's losses may be hidden inside another test's gains.

A rule combination, where one strategy filters another, is not a blend but a new hypothesis, and it gets its own number and its own pre-registration before it runs. First candidate, not yet active: Test 5b, earnings drift entries taken only when the stock is also above its trend line, scored against plain Test 5 to see whether the filter earns its complexity.

### Test 7: Leveraged ETF tactical, the automatable high-risk sleeve

The claim: a simple mechanical trend rule on a leveraged index ETF, executed without discretion, can beat holding the unleveraged index over the same days, even after the leveraged fund's decay. This is the high-risk sleeve's instrument because it is the aggressive play the agent can actually run: an ordinary stock order, loss capped at the position, no options approval needed, no prediction market.

The rules: the instrument is TQQQ (the 3x Nasdaq-100 fund). One decision a day, after the close, from public prices: be in TQQQ while QQQ sits above its 20-day average, be in cash while it sits below. Entries and exits happen at the next morning's first regular-session price. One position at a time, sized by the high-risk sleeve's allocation, whatever percentage the author sets. The benchmark is simply holding QQQ over the same days; a timing rule on a 3x fund that cannot beat the plain index it tracks has its answer. Paper phase first, in the paper journal, until the executor runs it through the gated flow; 10 completed round trips or 60 trading days before the first read, whichever comes later. Kill criterion: behind the QQQ benchmark at the first read, net of the fund's decay as it actually showed up in the fills.

## The automation path (Noa, 2026-12-08)

The direction, in Noa's words: do things that can be automated, test them, and once a strategy shows signs of promise, remove the need for his approval. Only strategies the agent can actually execute qualify for this path. Today that means equities and ETFs through the Robinhood connector, including leveraged ETFs. Prediction contracts are excluded: no agent tools exist for them, so they can never leave the author's thumb. Options are excluded until the account has an options level and the author enables the option tools. Both conditions were met on the evening of 2026-12-08: the MCP account verified at Level 2, and the option tools were enabled with the long-only gate, so options now qualify for this path in principle. No options test is active yet; any options test needs its own number, pre-registration, and the author's call before it runs.

Three stages:

**Stage 1, proposal testing (where everything starts).** Trade approvals are on in Robinhood. Every order runs the gates (bankroll check, journal record, order review) and lands in the author's app as a proposal; he places it or lets it expire. The strategy's pre-registered rules decide everything except the final tap.

**Stage 2, graduation.** A strategy graduates when its own pre-registered bar is met: its minimum sample completed, its measured result ahead of its benchmark, and zero rule violations in its journal. Graduation is judged from the journal and the score report, never from a feeling, and the author makes the call. The graduation read is blind-first: whoever reviews the journal for graduation writes their verdict before reading the strategy's rationale notes or any earlier review, so the check is an independent judgment rather than an echo of the case for the strategy. (Blind-first rule added 2026-12-08; graft source in research/x-botskills101-one-person-hedge-fund.md.)

**Stage 3, approvals off.** The author turns trade approvals off in the app, and graduated strategies execute through the same gates with no tap. Two honest constraints. First, Robinhood's toggle is account-wide, not per-strategy, so the software carries the distinction instead: with approvals off, the executor trades only graduated strategies, and anything ungraduated still comes to the author in chat before a single order is placed. Second, the constitution never graduates: the floor, the daily loss cap, the position caps, and the journal bind automated trading exactly as they bind manual trading, and a halt from bankroll.py stops the machine the same way it stops a thumb.

## What the season can and cannot decide

Thirty days can measure our true costs to the cent, prove whether the gates hold under real temptation, and falsify a bad process. It cannot certify an edge; the statistics in the evidence report are plain about the sample sizes that takes. The season's product is a trustworthy record. Scale, if it ever comes, is argued from that record.
