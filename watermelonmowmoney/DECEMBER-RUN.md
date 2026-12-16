# The December Run (Noa, 2026-12-08)

A defined build, in Noa's words: "I'll put in the 60 and you just build it until Dec 30, with the goal of making 20-40 dollars, but mostly building a balanced investing strategy." Daily discussion so he learns as it goes. After three or four months of this, a solid strategy.

## Terms

- **Stake:** $61.96, confirmed exact by Noa from his Robinhood portfolio overview on 2026-12-08 ($41.96 in the main account plus the $20 already in the MCP account). At the 50/30/20 split that is $30.98 core, $18.59 picks, $12.39 high-risk. Only the MCP account is agent-tradable, so the main-account share needs Noa's in-app transfer into the MCP account before the full stake can be worked.
- **Window:** first working session through **2026-12-30**, when the run is read and the strategy written up from what actually happened.
- **Dashboard rule (Noa, 2026-12-09):** the online dashboard is updated whenever anything happens in the run: every trade, verdict, journal event, or state change is followed in the same turn by a dashboard-state update, rebuild, commit, push, and deployer sync. The link to use and share is **iainreid.dev/purrnia/watermelonmowmoney/dashboard.php** (added 2026-12-10 at Noa's request): a no-cache PHP wrapper that streams the current dashboard.html, because mobile browsers cache the plain .html hard. The build flow still writes and syncs dashboard.html; the .php page always shows the latest build. The in-app dashboard stays on its daily evening sync.
- **Approvals:** Noa turns trade approvals OFF for this run. Muse executes through the same gates as always (bankroll check, journal record first, order review before placing, outcome verified after). His oversight is the daily discussion and his ability to halt everything by turning approvals back on or saying stop. The constitution never graduates: floor, daily loss cap, and position caps bind every automated order. **Confirmed 2026-12-09 in chat, in Noa's words: "place the trade, you can build this out without my authorization for the trades, I want to automate it."** The daily discussion is the report on what the rules did, not an approval step; the veto and the halt still stand.
- **Status:** the connection was restored on the evening of Dec 8 and verified up on the Dec 9 pre-trading check (06:20 PT). First trade filled Dec 9, 07:19 PT: $20 of VOO for the core layer. The $41.96 main-account share had not swept into brokerage buying power yet that morning; the run proceeds on the $20 until it lands.

## The stretch goal, honestly labeled

$20 to $40 on $61.96 in about three weeks is a 32 to 65 percent return. A balanced strategy does not produce that; only the high-risk sleeve swinging hard could, and aiming the whole account at it would stop the run from being balanced. So the number stays on this page as Noa's stretch goal, and the run's real pass line is the deliverables below. If the stretch lands, it lands as a bonus, not as the plan working.

## What success looks like on Dec 30

1. A written balanced strategy, built from this run's real decisions, ready to run for the three to four month season that follows.
2. A complete journal: every order, its reason, its rule, its result.
3. Costs known to the cent, and the account's standing measured against simply holding the index over the same days.
4. Noa can explain every position in the account and why it is there.

## Shape of the build

Three layers, as in the standing plan. The split for this run, Noa's pick on 2026-12-08: **50 core / 30 picks / 20 high-risk**. At the $61.96 stake that is $30.98 core, $18.59 picks, $12.39 high-risk.

- **Core:** the index position, bought first, held. The retired Dec 9 VOO proposal folds into this layer as the run's first buy.
- **Picks:** quality names bought on dips, the approach Noa has made money with before (Nvidia dips, and the Motley Fool style of buying strong companies and holding). A dip gets a mechanical definition before any buy: a name on the earnings watchlist or of that quality, down at least 5 percent from its recent high or at least 3 percent on the day, with no thesis-breaking news. NVDA is the first name on this list by Noa's own history.
- **High-risk sleeve:** Test 7 (TQQQ trend rule) and, now that Level 2 options are live behind the long-only gate, small long option tickets when a written test calls for one. Sized by the sleeve's share and the constitution's caps.

## Daily rhythm

One short exchange a day: what the account holds, what the rules say today, one thing worth learning from it. Noa discusses, questions, and can veto any planned order in chat before it goes in. The journal is the shared memory; the track record page shows the standing.

## After Dec 30

The strategy that survives this run becomes the three to four month season's system: same gates, same journal, size decided from the record, per the doctrine: plan, test small, get it stable, then scale.

## Paycheck funding, from January 2027 (Noa, 2026-12-10)

Noa's call, the morning the build-out completed: the strategy is fun, so scale it a little at every paycheck until the next raise makes TSP affordable again. Size picked the same morning: **$20 a paycheck, starting January**.

- **December stays clean.** The December Run finishes at its $61.96 stake through Dec 30, so the first read is never muddied by deposits.
- **Rhythm:** paychecks land biweekly on Tuesdays (Dec 1, 15, 29, then Jan 12). First contribution paycheck: **Tuesday, January 12, 2027**. A reminder fires on paycheck mornings; Noa deposits the $20 into the MCP account himself, and Muse deploys it once it has landed and settled.
- **Each $20 is labeled 50/30/20 on arrival:** $10 core buys VOO right away; $6 picks cash waits for a clean dip or a drift qualifier; $4 high-risk cash waits for Test 7 to turn on or a written test to call for it. Cash waiting on a rule is the system working, not money idle.
- **Contributions are tracked separately from returns.** Deposits never count as performance; the journal and dashboard always show total contributed next to account value, and the bankroll gate's net-deposits figure moves with each contribution.
- **Contributions are the only household money that ever goes in, in exactly two forms.** The scheduled $20, and **treat swaps** (Noa, 2026-12-10: "I will add a little at different points when I have a few extra dollars, instead of treats or whatever"): small deposits of money that would have been spent on treats anyway. A treat swap is allowed only because the money was going to be spent; never because the account is down, never because a trade looks good, never sized like anything but a treat. Treat swaps are labeled and tracked like any contribution and deployed by the same rules. Loss-chasing refills and discretionary top-ups stay banned; the floor and the daily loss cap still bind every order.
- **The honest flag, recorded:** $20 a paycheck is almost exactly 1 percent TSP, and TSP matches the first 3 percent dollar for dollar, so TSP is the stronger wealth move. Noa's answer, 2026-12-10: the learning is worth more than the TSP right now, and he wants **5 percent TSP again, the full match, when he can afford it**. When the NPMHU arbitration award or the next raise lands, the TSP match gets first claim on the new money and this account gets what is comfortably left; the contribution size is revisited then, with the real numbers.
- **Constitution:** amended 2026-12-10 by Noa's explicit say-so. `rules.json` now carries a contributions rule ($20 a paycheck from Jan 12, treat swaps allowed, loss refills banned) and the stake note matches. The file stays human-owned; agents edit it only when Noa says so in so many words.

## Closing note (2026-12-15, author decision)

The December Run is closed early. Peak season is too distracting to give the run its daily discussion, so all positions are being sold at the Wednesday 2026-12-16 open and the proceeds withdrawn by Noa. WatermelonMowMoney restarts in January 2027, when he and Brut have more time. The Dec 30 read and the season plan above are superseded by this note; the journal stands as the run's record.
