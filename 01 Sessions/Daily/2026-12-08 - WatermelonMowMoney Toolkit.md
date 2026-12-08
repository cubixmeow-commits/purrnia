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
