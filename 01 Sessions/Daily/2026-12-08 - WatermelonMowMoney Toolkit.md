---
type: session
status: working
date: 2026-12-08
---

# WatermelonMowMoney - the subscription season toolkit

Noa asked for a fun side project with teeth: a roughly $40 learning account at Robinhood, run over a 30-day season, with the aim that in a good season it covers one monthly Muse Power renewal. The money is tuition. Understanding is the return.

What happened today, in order. Noa found Robinhood's official agent page, and the Trading MCP was connected to Muse as a custom connector, read-only: every order tool is blocked in the client allowlist, so Muse can look and cannot trade. Robinhood gives the connection its own small account, nicknamed MCP, which sits empty until Noa funds it. Noa sold the VOO control position, played a few 15-minute bitcoin prediction bets by hand, and ended with about $40 earmarked for the experiment, still sitting in his main account.

Four public repos were then read in full, one reader each, code and all, nothing executed: Oft3r/agentic-trading-desk, YizhiSong/FriesTrader, Razzleberryss/AstroTick, and ryanfrigo/kalshi-ai-trading-bot. Their analyses live in watermelonmowmoney/research/. The combination was built as original code in watermelonmowmoney/: a human-owned rules.json constitution, a bankroll enforcer, a fee-aware EV worksheet for prediction bets, an append-only decision journal, and a grader that will not claim an edge on fewer than ten settled bets. All four scripts pass their self-tests. The toolkit advises, sizes, checks, and keeps the books. Noa places every trade himself.

Open items, all Noa's to settle: the subscription target in rules.json is blank until he fills in his Power renewal price; the MCP account is unfunded until he moves the $40 across in the Robinhood app; and Robinhood's own fee schedule for prediction contracts is unverified, so the EV worksheet requires a fee rate as an input and prints the one it used.

## Addendum, same day: round two and Rule 1

Round two was built while the Robinhood money settles: FEES.md documents Robinhood's real prediction-contract fee schedule (commission of 10% times price times one minus price per contract, capped at one cent, plus an exchange fee of up to one cent; four secondary sources quoting Robinhood's help center, effective June 1, 2026, to be verified in the app). One correction came out of the build: the fee cap binds across roughly 0.11 to 0.89 at the standard rate; the narrower 0.28 to 0.72 band is where it binds for Gold members. The toolkit also gained a fee module, a bridge that reads the MCP account through the connector and runs the bankroll verdict on real numbers, a one-door session flow that journals passed bets and blocked ones alike, and a track record page regenerated from the journal. All eight scripts pass their self-tests. The bridge was run live once against the empty MCP account and correctly answered halt at the floor.

Noa then set the first rule, in his words: we only bet with what we have. It is written into rules.json as rule_one: bets are funded only from settled cash already in the account. No margin, no borrowed money, no unsettled funds. The project's standing sequence, agreed the same afternoon: plan, test small, get it stable, then scale.

Noa widened Rule 1 the same afternoon: anything Robinhood allows is fair game, with the single hard limit that nothing may take the account negative. Long positions, long options, and prediction contracts qualify, since their worst case is the cash committed. Margin borrowing, short selling, and naked options are out. rules.json was amended on his word.
