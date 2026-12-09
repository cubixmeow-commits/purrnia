#!/usr/bin/env python3
"""Build the public WatermelonMowMoney dashboard page.

Reads rules.json and dashboard-state.json from the toolkit folder and writes
dashboard.html beside them: a plain public page (Noa's call, 2026-12-08: no
password protection).

Run after any state change, then commit, push, and sync through the
Purrnia deployer like any other site file.
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

rules = json.loads((HERE / "rules.json").read_text())
state = json.loads((HERE / "dashboard-state.json").read_text())

stake = rules["stake_usd"]["value"]
floor_usd = rules["floor_usd"]["value"]
cap = rules["daily_loss_cap_usd"]["value"]
maxbet = int(rules["max_bet_fraction"]["value"] * 100)

run = state["run"]
latest = state["snapshots"][-1] if state["snapshots"] else None


def money(v):
    return f"${v:,.2f}"


def layer_cards():
    out = []
    for layer in state["layers"]:
        out.append(
            '<div class="card layer">'
            f"<h3>{html.escape(layer['name'])} <span class='pct'>{layer['pct']}%</span></h3>"
            f"<div class='amt'>{money(layer['amount'])}</div>"
            f"<p>{html.escape(layer['what'])}</p></div>"
        )
    return "\n".join(out)


def signal_rows():
    out = []
    for s in state["signals"]:
        out.append(
            "<tr>"
            f"<td>{html.escape(s['label'])}</td>"
            f"<td class='num'>{html.escape(s['value'])}</td>"
            f"<td>{html.escape(s['note'])}</td></tr>"
        )
    return "\n".join(out)


def position_rows():
    if not state["positions"]:
        return "<tr><td colspan='4'>No positions yet. The run's first buy is the core index position, once the connection is back.</td></tr>"
    out = []
    for p in state["positions"]:
        out.append(
            "<tr>"
            f"<td>{html.escape(p['name'])}</td><td>{html.escape(p['layer'])}</td>"
            f"<td class='num'>{money(p['value'])}</td><td>{html.escape(p.get('note', ''))}</td></tr>"
        )
    return "\n".join(out)


def watch_items():
    return "\n".join(
        f"<li><strong>{html.escape(w['when'])}:</strong> {html.escape(w['what'])}</li>"
        for w in state["watch"]
    )


def journal_items():
    if not state["journal"]:
        return "<li>No entries yet. Every order, pass, and lesson lands here as the run goes.</li>"
    return "\n".join(
        f"<li><strong>{html.escape(j['date'])}:</strong> {html.escape(j['text'])}</li>"
        for j in reversed(state["journal"])
    )


def snapshot_rows():
    return "\n".join(
        f"<tr><td>{html.escape(s['date'])}</td><td class='num'>{money(s['value'])}</td>"
        f"<td>{html.escape(s['note'])}</td></tr>"
        for s in reversed(state["snapshots"])
    )


body = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>WatermelonMowMoney: {html.escape(run['name'])}</title>
<style>
  body {{ font-family: Georgia, 'Times New Roman', serif; margin: 0; background: #101418; color: #e8e4da; }}
  .wrap {{ max-width: 860px; margin: 0 auto; padding: 28px 18px 60px; }}
  h1 {{ font-size: 30px; margin: 0 0 4px; }}
  h2 {{ font-size: 20px; margin: 34px 0 10px; border-bottom: 1px solid #333c44; padding-bottom: 6px; }}
  .sub {{ color: #a9b2ba; margin: 0 0 18px; }}
  .hero {{ background: #171d23; border: 1px solid #2b343d; border-radius: 12px; padding: 18px 20px; }}
  .hero .big {{ font-size: 40px; font-weight: bold; }}
  .hero .lbl {{ color: #a9b2ba; font-size: 14px; }}
  .banner {{ background: #3a2f16; border: 1px solid #6b5a26; color: #f0dfae; border-radius: 10px; padding: 12px 16px; margin: 16px 0; }}
  .cards {{ display: flex; gap: 12px; flex-wrap: wrap; }}
  .card {{ flex: 1 1 220px; background: #171d23; border: 1px solid #2b343d; border-radius: 12px; padding: 14px 16px; }}
  .card h3 {{ margin: 0 0 6px; font-size: 17px; }}
  .card .pct {{ color: #8fd18b; }}
  .card .amt {{ font-size: 24px; font-weight: bold; margin-bottom: 6px; }}
  .card p {{ margin: 0; color: #c9c2b2; font-size: 14px; line-height: 1.45; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 15px; }}
  td, th {{ padding: 8px 8px; border-bottom: 1px solid #262e36; text-align: left; vertical-align: top; }}
  td.num {{ font-weight: bold; white-space: nowrap; }}
  ul {{ line-height: 1.55; padding-left: 20px; }}
  .rules {{ color: #c9c2b2; line-height: 1.55; }}
  .foot {{ color: #77828b; font-size: 13px; margin-top: 40px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>WatermelonMowMoney</h1>
  <p class="sub">{html.escape(run['name'])} &middot; {html.escape(run['window'])} &middot; a $61.96 portfolio, built in the open, for learning</p>

  <div class="hero">
    <div class="lbl">Account value, latest snapshot</div>
    <div class="big">{money(latest['value']) if latest else 'Not recorded yet'}</div>
    <div class="lbl">Stake {money(stake)} &middot; stretch goal {html.escape(run['stretch_goal'])}</div>
    <div class="lbl">The real pass line: {html.escape(run['pass_line'])}</div>
  </div>

  <div class="banner"><strong>Connection status: down.</strong> {html.escape(state['connection_note'])}</div>

  <h2>The three layers</h2>
  <div class="cards">
{layer_cards()}
  </div>

  <h2>Signals at the last close</h2>
  <table>
{signal_rows()}
  </table>

  <h2>Positions</h2>
  <table>
    <tr><th>Name</th><th>Layer</th><th>Value</th><th>Note</th></tr>
{position_rows()}
  </table>

  <h2>On watch</h2>
  <ul>
{watch_items()}
  </ul>

  <h2>Journal</h2>
  <ul>
{journal_items()}
  </ul>

  <h2>Snapshots</h2>
  <table>
    <tr><th>Date</th><th>Value</th><th>Note</th></tr>
{snapshot_rows()}
  </table>

  <h2>The constitution, in short</h2>
  <p class="rules">Rule 1: only bet with what we have; anything Robinhood allows, just no chance of going negative.
  No margin borrowing, no short selling, no naked options, no unsettled funds.
  Floor: at {money(floor_usd)} everything halts for a human review. Daily loss cap: {money(cap)}.
  No single bet over {maxbet} percent of the account. Every order is journaled before it is placed.</p>

  <p class="foot">Updated {html.escape(state['updated'])}. Built by Watermelon Mow for Noa and Brut. Not financial advice; a family learning project with tuition-sized money.</p>
</div>
</body>
</html>
"""

out = HERE / "dashboard.html"
out.write_text(body)
print(f"wrote {out} ({len(body)} bytes)")
