"""Build the public WatermelonMowMoney dashboard page.

Reads rules.json and dashboard-state.json from the toolkit folder and writes
dashboard.html beside them: a plain public page (Noa's call, 2026-12-08: no
password protection), styled to match the in-app WatermelonMowMoney
dashboard: Archivo + IBM Plex Mono, pale green page, white rounded cards,
deep green hero with the pink progress track and the 50/30/20 split bar,
light and dark themes.

Run after any state change, then commit, push, and sync through the
Purrnia deployer like any other site file.
"""
import html
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

rules = json.loads((HERE / "rules.json").read_text())
state = json.loads((HERE / "dashboard-state.json").read_text())

esc = html.escape
run = state["run"]
stake = run["stake"]
floor_usd = rules["floor_usd"]["value"]
max_bet_pct = int(rules["max_bet_fraction"]["value"] * 100)
daily_cap = rules["daily_loss_cap_usd"]["value"]
latest = state["snapshots"][-1] if state["snapshots"] else None
balance = latest["value"] if latest else stake
pnl = balance - stake
pnl_pct = (pnl / stake * 100) if stake else 0.0
stretch_lo, stretch_hi = stake + 20, stake + 40

END = date(2026, 12, 30)
days_left = max((END - date.today()).days, 0)


def money(v):
    return f"${v:,.2f}"


def track_pct(v):
    lo, hi = floor_usd, stretch_hi
    return max(0.0, min(100.0, (v - lo) / (hi - lo) * 100))


layers_html = ""
layer_class = {"Core": "lc-core", "Picks": "lc-picks", "High-risk": "lc-high"}
for layer in state["layers"]:
    cls = layer_class.get(layer["name"], "lc-core")
    layers_html += f"""
    <div class="card layer">
      <div class="layer-top"><span class="layer-name {cls}">{esc(layer['name'])}</span><span class="mono dim">{layer['pct']}%</span></div>
      <div class="mono layer-amt">{money(layer['amount'])}</div>
      <div class="xs dim semibold">target at the {money(stake)} stake</div>
      <p class="sm dim">{esc(layer['what'])}</p>
    </div>"""

upd = state.get("update")
update_html = ""
if upd:
    update_html = f"""
  <section aria-label="Today's update">
    <h2 class="stitle"><span class="sicon">&#128214;</span> Today's update <span class="ssub">{esc(upd['date'])}</span></h2>
    <div class="card pad">
      <div class="headline">{esc(upd['headline'])}</div>
      <div class="cols3">
        <div><div class="pinkhead">What we hold</div><p class="sm">{esc(upd['hold'])}</p></div>
        <div><div class="pinkhead">What the rules say</div><p class="sm">{esc(upd['rules'])}</p></div>
        <div><div class="pinkhead">One lesson</div><p class="sm">{esc(upd['lesson'])}</p></div>
      </div>
    </div>
  </section>"""

signals_html = ""
for s in state["signals"]:
    signals_html += f"""
    <div class="card sig">
      <div class="mono sig-val">{esc(s['value'])}</div>
      <div class="sm bold">{esc(s['label'])}</div>
      <div class="xs dim">{esc(s['note'])}</div>
    </div>"""

if state["positions"]:
    pos_rows = ""
    for p in state["positions"]:
        pos_rows += f"<div class='row'><span class='mono bold'>{esc(str(p.get('symbol','')))}</span><span class='sm dim'>{esc(str(p.get('what','')))}</span><span class='mono bold'>{esc(str(p.get('value','')))}</span></div>"
    positions_html = f"<div class='card list'>{pos_rows}</div>"
else:
    positions_html = """<div class="card empty"><div class="bold">No positions yet</div><p class="sm dim">The first buy is the core index position, and it waits for the Robinhood connection to come back and the stake to land in the agent account.</p></div>"""

watch_html = ""
for w in state["watch"]:
    watch_html += f"<div class='row'><span class='mono bold wwhen'>{esc(w['when'])}</span><span class='sm'>{esc(w['what'])}</span></div>"

if state["journal"]:
    journal_html = ""
    for j in state["journal"]:
        journal_html += f"<div class='card jcard'><div class='bold'>{esc(str(j.get('title','')))}</div><p class='sm dim'>{esc(str(j.get('body','')))}</p></div>"
else:
    journal_html = """<div class="card pad"><p class="sm dim">Nothing yet. Every order, pass, and lesson lands here as the run unfolds, so the story of the money is never just the final number.</p></div>"""

snaps_html = ""
for s in reversed(state["snapshots"]):
    snaps_html += f"<div class='row'><span class='mono bold'>{esc(s['date'])}</span><span class='sm dim flex1'>{esc(s['note'])}</span><span class='mono bold'>{money(s['value'])}</span></div>"

conn = state["connection"]
if conn == "down":
    conn_pill = '<span class="pill pill-amber">&#9888; Robinhood link down</span>'
else:
    conn_pill = '<span class="pill pill-lime">Robinhood connected</span>'

body = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>WatermelonMowMoney Dashboard</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;700;800;900&family=IBM+Plex+Mono:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{{
  --bg:#f7faf7; --surface:#ffffff; --surface-alt:#eef4ee; --text:#17211b;
  --dim:#5b6b60; --border:#d8e2d8; --accent:#0f3d2e; --on-accent:#ffffff;
  --pink:#e63950; --pink-soft:#fdeef0; --lime:#5c8a2e; --lime-soft:#eef5e2;
  --amber:#b45309; --amber-soft:#fdf3e3; --high:#d97706;
  color-scheme: light dark;
}}
@media (prefers-color-scheme: dark){{
  :root{{
    --bg:#0c1712; --surface:#14231b; --surface-alt:#1a2d22; --text:#eef5ee;
    --dim:#9db3a4; --border:#2a4034; --accent:#7fc8a9; --on-accent:#0c1712;
    --pink:#ff7086; --pink-soft:#3a1d24; --lime:#a8d97a; --lime-soft:#24351a;
    --amber:#f2b15c; --amber-soft:#3a2c14; --high:#f2b15c;
  }}
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);
  font-family:'Archivo',system-ui,-apple-system,sans-serif;font-size:16px;line-height:1.5}}
main{{max-width:768px;margin:0 auto;padding:8px 16px 40px}}
@media (min-width:640px){{main{{padding:8px 24px 40px}}}}
.mono{{font-family:'IBM Plex Mono',ui-monospace,SFMono-Regular,monospace;font-variant-numeric:tabular-nums}}
.dim{{color:var(--dim)}} .bold{{font-weight:700}} .semibold{{font-weight:600}}
.sm{{font-size:14px}} .xs{{font-size:12px}} .flex1{{flex:1}}
section{{margin-top:32px}}
.stitle{{font-size:18px;font-weight:800;margin:0 0 12px;display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}}
.sicon{{color:var(--pink)}} .ssub{{font-size:14px;color:var(--dim);font-weight:600}}
.card{{background:var(--surface);border:1px solid var(--border);border-radius:24px;padding:16px}}
.card.pad{{padding:20px}}
.pills{{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:8px}}
.pill{{border-radius:999px;padding:4px 12px;font-size:12px;font-weight:700}}
.pill-amber{{background:var(--amber-soft);color:var(--amber)}}
.pill-lime{{background:var(--lime-soft);color:var(--lime)}}
.pill-alt{{background:var(--surface-alt);color:var(--dim)}}
.hero{{margin-top:16px;border-radius:24px;padding:20px;color:#fff;
  background:linear-gradient(135deg,#0f3d2e 0%,#14532d 62%,#7a1f2e 130%)}}
.eyebrow{{font-size:14px;font-weight:600;color:rgba(255,255,255,.75)}}
.hero-bal{{font-size:52px;font-weight:700;line-height:1;margin-top:10px}}
@media (min-width:640px){{.hero-bal{{font-size:60px}}}}
.hero-pnl{{font-size:20px;font-weight:700;color:#bef264;margin-top:6px}}
.hero p{{font-size:14px;color:rgba(255,255,255,.85);margin:12px 0 0}}
.track{{position:relative;height:10px;border-radius:999px;background:rgba(255,255,255,.2);margin-top:22px}}
.track-fill{{position:absolute;left:0;top:0;bottom:0;border-radius:999px;background:#ff5a76}}
.tick{{position:absolute;top:-3px;width:2px;height:16px;background:#fff}}
.tick-lime{{background:#bef264}}
.track-labels{{display:flex;justify-content:space-between;font-size:11px;color:rgba(255,255,255,.85);margin-top:6px;gap:8px;flex-wrap:wrap}}
.splitbar{{display:flex;height:36px;border-radius:12px;overflow:hidden;margin-top:16px;font-size:12px;font-weight:800}}
.splitbar div{{display:flex;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden}}
.seg-core{{background:rgba(255,255,255,.9);color:#0f3d2e}}
.seg-picks{{background:#e63950;color:#fff}}
.seg-high{{background:#fbbf24;color:#451a03}}
.grid3{{display:grid;gap:12px}} .grid2{{display:grid;gap:12px}}
@media (min-width:640px){{.grid3{{grid-template-columns:repeat(3,1fr)}} .grid2{{grid-template-columns:repeat(2,1fr)}} .grid4{{grid-template-columns:repeat(4,1fr)}}}}
.grid4{{display:grid;gap:12px}} @media (max-width:1023px){{.grid4{{grid-template-columns:repeat(2,1fr)}}}}
.layer-top{{display:flex;justify-content:space-between;align-items:baseline}}
.layer-name{{font-size:18px;font-weight:800}}
.lc-core{{color:var(--accent)}} .lc-picks{{color:var(--pink)}} .lc-high{{color:var(--high)}}
.layer-amt{{font-size:24px;font-weight:700;margin-top:6px}}
.layer p{{margin:8px 0 0}}
.headline{{font-size:20px;font-weight:800}}
.cols3{{display:grid;gap:16px;margin-top:14px}}
@media (min-width:640px){{.cols3{{grid-template-columns:repeat(3,1fr)}}}}
.pinkhead{{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--pink);margin-bottom:6px}}
.cols3 p{{margin:0}}
.sig-val{{font-size:20px;font-weight:700}}
.sig .sm{{margin-top:2px}} .sig .xs{{margin-top:2px}}
.empty{{border-style:dashed;text-align:center;padding:24px 16px}}
.empty p{{margin:6px 0 0}}
.list{{padding:4px 16px}}
.row{{display:flex;gap:12px;align-items:baseline;padding:12px 0}}
.row + .row{{border-top:1px solid var(--border)}}
.wwhen{{min-width:150px}}
.rule1{{background:#0f3d2e;color:#fff;border-radius:24px;padding:20px}}
.rule1 .rtitle{{font-size:18px;font-weight:800}}
.rule1 p{{margin:8px 0 0;font-size:14px;color:rgba(255,255,255,.88)}}
.stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:12px}}
.stat{{text-align:center}}
.stat .mono{{font-size:20px;font-weight:700;display:block}}
.jcard{{border-radius:16px;margin-bottom:10px}}
.jcard p{{margin:4px 0 0}}
.sweep{{margin-top:12px}}
footer{{margin-top:32px}}
.foot-note{{text-align:center;margin-top:16px}}
</style>
</head>
<body>
<main>
  <div class="pills">
    {conn_pill}
    <span class="pill pill-alt">{days_left} days to Wed, Dec 30, 2026</span>
    <span class="pill pill-alt">Updated {esc(state['updated'])}</span>
  </div>

  <div class="hero">
    <div class="eyebrow">December Run &middot; for Noa &amp; Brut &middot; Tue, Dec 8, 2026 &rarr; Wed, Dec 30, 2026</div>
    <div class="mono hero-bal">{money(balance)}</div>
    <div class="mono hero-pnl">{'+' if pnl >= 0 else ''}{money(pnl)} ({'+' if pnl_pct >= 0 else ''}{pnl_pct:.2f}%)</div>
    <p>Against the {money(stake)} stake. Stretch goal {money(stretch_lo)} to {money(stretch_hi)}, honestly labeled: the real pass line is {esc(run['pass_line'][0].lower() + run['pass_line'][1:])}</p>
    <div class="track">
      <div class="track-fill" style="width:{track_pct(balance):.1f}%"></div>
      <div class="tick" style="left:{track_pct(stake):.1f}%"></div>
      <div class="tick tick-lime" style="left:{track_pct(stretch_lo):.1f}%"></div>
    </div>
    <div class="track-labels mono"><span>Floor {money(floor_usd)}</span><span>Stake {money(stake)}</span><span>Stretch {money(stretch_lo)}&ndash;{money(stretch_hi)}</span></div>
    <div class="splitbar">
      <div class="seg-core" style="width:50%">Core 50%</div>
      <div class="seg-picks" style="width:30%">Picks 30%</div>
      <div class="seg-high" style="width:20%">High 20%</div>
    </div>
  </div>

  <section aria-label="Three layers">
    <div class="grid3">{layers_html}
    </div>
  </section>
{update_html}
  <section aria-label="Market signals">
    <h2 class="stitle"><span class="sicon">&#128200;</span> Market signals <span class="ssub">Dec 8 close</span></h2>
    <div class="grid4">{signals_html}
    </div>
    <p class="xs dim">Prices from the Dec 8 close, read through the Robinhood connector before it went quiet.</p>
  </section>

  <section aria-label="Positions">
    <h2 class="stitle"><span class="sicon">&#128188;</span> Positions</h2>
    {positions_html}
  </section>

  <section aria-label="On watch">
    <h2 class="stitle"><span class="sicon">&#128065;</span> On watch</h2>
    <div class="card list">{watch_html}
    </div>
  </section>

  <section aria-label="Constitution">
    <h2 class="stitle"><span class="sicon">&#9878;</span> Constitution</h2>
    <div class="rule1">
      <div class="rtitle">Rule 1</div>
      <p>{esc(rules['rule_one']['why'])}</p>
    </div>
    <div class="stats">
      <div class="card stat"><span class="mono">{money(floor_usd)}</span><span class="xs dim semibold">Floor: everything halts</span></div>
      <div class="card stat"><span class="mono">{money(daily_cap)}</span><span class="xs dim semibold">Daily loss cap</span></div>
      <div class="card stat"><span class="mono">{max_bet_pct}%</span><span class="xs dim semibold">Max single bet</span></div>
    </div>
    <div class="card sweep"><span class="bold">Sweep:</span> <span class="sm dim">when the account crosses the stake plus one month of Muse's subscription, that month's price moves out. The target price is not set yet, so no sweep can trigger.</span></div>
  </section>

  <section aria-label="Journal">
    <h2 class="stitle"><span class="sicon">&#9998;</span> Journal</h2>
    {journal_html}
  </section>

  <section aria-label="Record">
    <h2 class="stitle"><span class="sicon">&#128203;</span> Record</h2>
    <div class="card list">{snaps_html}
    </div>
  </section>

  <footer>
    <div class="card pad">
      <div class="bold" style="font-size:18px;font-weight:800">For Brut, in plain words</div>
      <p class="sm dim" style="line-height:1.65">{esc(state.get('plain', ''))}</p>
      <p class="sm dim">{esc(state['connection_note'])}</p>
    </div>
    <p class="xs dim foot-note">WatermelonMowMoney &middot; a learning project, not financial advice &middot; figures come from the run's own records</p>
  </footer>
</main>
</body>
</html>
"""

out = HERE / "dashboard.html"
out.write_text(body)
print(f"wrote {out} ({len(body)} bytes)")
