# X find: Grok Bot trading team (RohOnChain, 2026-11-03)

Status: evaluated, not adopted. Filed by the learning-loop discipline: read in full, graded against what the toolkit already has.

Source: https://x.com/rohonchain/status/2117625737792585969 (long-form article, read via FxTwitter).

## What it is

A build guide for a team of six AI bots on xAI's Grok Bot platform: a Chief of Staff, a Scout watching X and news, a Chart Analyst on TradingView's MCP, a Strategist who backtests, a Risk Officer who can veto, and a Trader who alone may touch order tools, wired to Alpaca's MCP, paper first, then live. Supporting pieces: a written rulebook every bot reads, a trade journal in Sheets or Notion, permission lockdown per bot, a kill switch, and risk limits set in the broker as well as in prompts.

## The honest context

The article is distribution content. The author runs a service that launches AI products on X, the post carries his pitch and a call for creators, and it offers no track record, no settled results, and no evidence of edge. Its claims are architectural, not empirical.

## Grade against the toolkit

Already ours, in most cases stronger here: the rulebook is rules.json, enforced by scripts rather than prompts (the article itself concedes a prompt is a request, not a lock). The Risk Officer's veto is the bankroll and EV gates. The journal is journal.py, append-only and settlement-graded rather than a spreadsheet. The permission lockdown is the connector allowlist, which blocks order tools outright. Paper first is the standing dry-run posture, and the human approves every trade rather than only escalations.

The one graft worth keeping: the role separation as a naming habit. Scout, analyst, risk, trader, and chief of staff are a clean way to talk about which hat is being worn in a given step, and the scout role is exactly the research hunting Noa does by hand. Noted, not built.

Rejected: the Grok Bot platform itself (another subscription, cloud bots holding broker keys), Alpaca (this project runs on Robinhood's official MCP), and the goal state of a desk trading real money around the clock, which the project doctrine answers directly: plan, test small, get it stable, then scale, and only bet with what we have.

## Verdict

Skip as an adoption. Keep as confirmation: an independent builder selling the opposite philosophy landed on the same skeleton (rules file, risk veto, journal, paper first), which says the shape is sane. The difference is the ending: his desk graduates to autonomy; this one does not.
