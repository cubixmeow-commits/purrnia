#!/usr/bin/env python3
"""Scorekeeper for WatermelonMowMoney.

Reads the append-only journal (journal/decisions.jsonl) and grades the
record the way the Kalshi toolkit's edge harness does:

  Edge vs the book. For a binary contract, the price you paid IS the
  book's implied probability for your side. So the edge is the realized
  win rate minus the mean price paid. Win half your bets at an average
  price of 0.60 and the book was right: no edge, whatever the win rate
  feels like.

  Brier score. Mean (estimated probability minus outcome) squared over
  settled probability bets. Lower is better. 0.25 is a coin flip.

  Calibration. Stated probabilities are bucketed and each bucket's
  actual win rate is printed beside the stated average. This answers:
  when we said 70 percent, did it happen 70 percent of the time?

  Total P&L. The sum of realized P&L over every counted settlement,
  all categories together. Kept separate from the edge numbers on
  purpose: the account balance, the binary bets, and the stock picks
  are three different numbers and are never blended into one.

Probability bets are the settled decisions that carry an estimated
probability and a price strictly between 0 and 1. Stock picks (share
prices, no probability) feed total P&L and the benchmark count only.

Forward-only guard: a settlement counts only when its timestamp is
strictly after its decision's timestamp. Anything else (backdated,
missing or unparseable timestamps, a settlement for an unknown
decision, a second settlement for the same decision, a malformed line)
is quarantined and counted in the open, never silently dropped. A
decision with no settlement yet is pending and unscored.

Blocked records (action "blocked", written by the session gate when a
bet was refused before it was placed) are counted separately as gate
saves. They are not decisions: they never enter pending, settled,
edge, Brier, or P&L. The gate's saves stay on the record, and they
never inflate the score.

Trials count. Every report states how many ideas were tried in
total: decisions placed plus bets blocked at the gate, overall and
per category. A surviving strategy was selected from all of those
attempts, and its numbers must be read against the full count, not
just the trades that ran. This is the poor-man's deflated Sharpe:
no formula, just the denominator kept visible so a lucky survivor
cannot hide the tries that failed around it. (Added 2026-12-08 at
Noa's direction, grafted from the deflated-Sharpe gate in the
one-person-hedge-fund blueprint graded in
research/x-botskills101-one-person-hedge-fund.md.)

The verdict is gated by rules.json: below edge_claim_min_settled
forward settled probability bets, the verdict line reads NO VERDICT
YET with the count. The scorekeeper is built so it cannot flatter a
thin sample.

For stock picks that recorded a benchmark (VOO) entry price and whose
settlement recorded exit prices, the report counts how many beat their
benchmark return over the same window.

This script reads. It never writes to the journal. Fail closed: a
missing journal or rules file is an error, not an empty report.

Usage:
    python3 score.py
    python3 score.py --journal path/to/decisions.jsonl
    python3 score.py --selftest
"""

import argparse
import json
import math
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JOURNAL = ROOT / "journal" / "decisions.jsonl"
DEFAULT_RULES = ROOT / "rules.json"

CALIBRATION_BANDS = [
    (0.0, 0.5),
    (0.5, 0.65),
    (0.65, 0.8),
    (0.8, 0.9),
    (0.9, 1.01),
]


class BadInput(Exception):
    """Raised when the journal or rules cannot be read at all."""


def parse_ts(raw):
    """Parse an ISO timestamp. Returns None when it cannot be trusted."""
    if not isinstance(raw, str):
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment


def load_min_settled(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
        value = raw["edge_claim_min_settled"]["value"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise BadInput(f"cannot read edge_claim_min_settled from {path}: {exc}")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 1:
        raise BadInput("edge_claim_min_settled must be a positive number")
    return int(value)


def score_journal(path):
    """Join settlements to decisions and compute every reported number."""
    if not path.exists():
        raise BadInput(f"journal not found: {path}")
    decisions = {}
    settlements = []
    loss_tags = []
    blocked_records = []
    quarantine = []
    gate_saves = 0
    with open(path, "r", encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                quarantine.append(f"line {lineno}: not valid JSON")
                continue
            if not isinstance(record, dict) or "type" not in record:
                quarantine.append(f"line {lineno}: not a journal record")
                continue
            if record.get("action") == "blocked" or record["type"] == "blocked":
                gate_saves += 1
                blocked_records.append(record)
                continue
            if record["type"] == "decision":
                did = record.get("id")
                if not isinstance(did, str) or did in decisions:
                    quarantine.append(f"line {lineno}: decision with missing or duplicate id")
                    continue
                decisions[did] = record
            elif record["type"] == "settlement":
                settlements.append((lineno, record))
            elif record["type"] == "loss_tag":
                loss_tags.append((lineno, record))
            else:
                quarantine.append(f"line {lineno}: unknown record type {record['type']!r}")

    counted = []  # (decision, settlement) pairs that pass the forward-only guard
    settled_ids = set()
    for lineno, st in settlements:
        did = st.get("decision_id")
        if did not in decisions:
            quarantine.append(f"line {lineno}: settlement for unknown decision {did!r}")
            continue
        if did in settled_ids:
            quarantine.append(f"line {lineno}: second settlement for decision {did}; the first one stands")
            continue
        d_ts = parse_ts(decisions[did].get("ts"))
        s_ts = parse_ts(st.get("ts"))
        if d_ts is None or s_ts is None or not (s_ts > d_ts):
            quarantine.append(
                f"line {lineno}: settlement for decision {did} is not strictly after the decision (forward-only guard)"
            )
            continue
        if st.get("outcome") not in ("win", "loss"):
            quarantine.append(f"line {lineno}: settlement with unusable outcome")
            continue
        pnl = st.get("pnl_usd")
        if isinstance(pnl, bool) or not isinstance(pnl, (int, float)) or not math.isfinite(float(pnl)):
            quarantine.append(f"line {lineno}: settlement with unusable pnl_usd")
            continue
        settled_ids.add(did)
        counted.append((decisions[did], st))

    pending = [d for did, d in decisions.items() if did not in settled_ids]

    # Trials count: every idea that entered evaluation, placed or
    # blocked, grouped by category. A category's settled numbers are
    # read against its full attempt count, so selection cannot hide.
    def _category(record):
        cat = record.get("category")
        return cat if isinstance(cat, str) and cat else "(uncategorized)"

    trials = {}
    for d in decisions.values():
        bucket = trials.setdefault(
            _category(d), {"category": _category(d), "decisions": 0, "blocked": 0, "settled": 0}
        )
        bucket["decisions"] += 1
    for rec in blocked_records:
        bucket = trials.setdefault(
            _category(rec), {"category": _category(rec), "decisions": 0, "blocked": 0, "settled": 0}
        )
        bucket["blocked"] += 1
    for decision, _st in counted:
        trials[_category(decision)]["settled"] += 1
    result_trials = [trials[name] for name in sorted(trials)]

    # Loss causes: one tag per settled loss, grouped so the review shows
    # which mistake costs the money. Tags that point anywhere else (a
    # win, an unknown or unsettled decision, a second tag) are
    # quarantined, never silently dropped.
    loss_pnl = {
        decision["id"]: float(st["pnl_usd"])
        for decision, st in counted
        if st["outcome"] == "loss"
    }
    tagged = {}
    for lineno, tag in loss_tags:
        did = tag.get("decision_id")
        cause = tag.get("cause")
        if did not in loss_pnl or not isinstance(cause, str) or not cause:
            quarantine.append(
                f"line {lineno}: loss tag for {did!r} does not match a settled loss"
            )
            continue
        if did in tagged:
            quarantine.append(
                f"line {lineno}: second loss tag for decision {did}; the first one stands"
            )
            continue
        tagged[did] = cause
    by_cause = {}
    for did, cause in tagged.items():
        bucket = by_cause.setdefault(cause, {"n": 0, "pnl": 0.0})
        bucket["n"] += 1
        bucket["pnl"] = round(bucket["pnl"] + loss_pnl[did], 2)
    result_loss_causes = [
        {"cause": cause, "n": b["n"], "pnl": b["pnl"]}
        for cause, b in sorted(by_cause.items(), key=lambda kv: kv[1]["pnl"])
    ]
    losses_untagged = len(loss_pnl) - len(tagged)

    prob_bets = []
    for decision, st in counted:
        price = decision.get("price")
        est = decision.get("est_prob")
        if (
            isinstance(price, (int, float))
            and not isinstance(price, bool)
            and 0 < float(price) < 1
            and isinstance(est, (int, float))
            and not isinstance(est, bool)
        ):
            prob_bets.append((decision, st))

    result = {
        "decisions_total": len(decisions),
        "settled_total": len(counted),
        "pending": len(pending),
        "gate_saves": gate_saves,
        "ideas_tried": len(decisions) + gate_saves,
        "trials_by_category": result_trials,
        "quarantine": quarantine,
        "prob_bets": len(prob_bets),
        "total_pnl": round(sum(float(st["pnl_usd"]) for _, st in counted), 2),
        "loss_causes": result_loss_causes,
        "losses_total": len(loss_pnl),
        "losses_untagged": losses_untagged,
    }

    if prob_bets:
        wins = sum(1 for _, st in prob_bets if st["outcome"] == "win")
        win_rate = wins / len(prob_bets)
        mean_price = sum(float(d["price"]) for d, _ in prob_bets) / len(prob_bets)
        brier = sum(
            (float(d["est_prob"]) - (1.0 if st["outcome"] == "win" else 0.0)) ** 2
            for d, st in prob_bets
        ) / len(prob_bets)
        result.update(
            {
                "win_rate": win_rate,
                "mean_price": mean_price,
                "edge": win_rate - mean_price,
                "brier": brier,
            }
        )
        buckets = []
        for low, high in CALIBRATION_BANDS:
            members = [
                (d, st)
                for d, st in prob_bets
                if low <= float(d["est_prob"]) < high
            ]
            if not members:
                buckets.append({"band": (low, min(high, 1.0)), "n": 0, "stated": None, "actual": None})
                continue
            stated = sum(float(d["est_prob"]) for d, _ in members) / len(members)
            actual = sum(1 for _, st in members if st["outcome"] == "win") / len(members)
            buckets.append(
                {"band": (low, min(high, 1.0)), "n": len(members), "stated": stated, "actual": actual}
            )
        result["calibration"] = buckets
    else:
        result.update({"win_rate": None, "mean_price": None, "edge": None, "brier": None, "calibration": []})

    comparable = 0
    beat = 0
    for decision, st in counted:
        bench = decision.get("benchmark")
        if not isinstance(bench, dict):
            continue
        entry = bench.get("entry_price")
        exit_price = st.get("exit_price")
        bench_exit = st.get("benchmark_exit_price")
        if not all(
            isinstance(x, (int, float)) and not isinstance(x, bool) and float(x) > 0
            for x in (entry, exit_price, bench_exit)
        ):
            continue
        entry_price = decision.get("price")
        if not (isinstance(entry_price, (int, float)) and float(entry_price) > 0):
            continue
        own_return = float(exit_price) / float(entry_price) - 1
        bench_return = float(bench_exit) / float(entry) - 1
        comparable += 1
        if own_return > bench_return:
            beat += 1
    result["benchmark_comparable"] = comparable
    result["benchmark_beat"] = beat
    return result


def render_report(result, min_settled, journal_path):
    lines = []
    lines.append("WatermelonMowMoney Score Report")
    lines.append(f"Journal: {journal_path}")
    lines.append("")
    lines.append(f"Decisions recorded: {result['decisions_total']}")
    lines.append(
        f"Settled and counted: {result['settled_total']} "
        f"(probability bets: {result['prob_bets']}, other: {result['settled_total'] - result['prob_bets']})"
    )
    lines.append(f"Pending, not scored yet: {result['pending']}")
    lines.append(
        f"Gate saves (bets the gates blocked before placing, counted only here): "
        f"{result['gate_saves']}"
    )
    lines.append(
        f"Ideas tried (decisions placed plus bets blocked at the gate): "
        f"{result['ideas_tried']} - read any survivor's numbers against all of them, "
        "not just the trades that ran"
    )
    lines.append(
        f"Quarantined, not counted: {len(result['quarantine'])} "
        "(listed at the end, so nothing vanishes quietly)"
    )
    lines.append("")

    n = result["prob_bets"]
    if n < min_settled:
        lines.append(
            f"Verdict: NO VERDICT YET - {n} of {min_settled} required settled probability bets"
        )
    elif result["edge"] is not None and result["edge"] > 0:
        lines.append(f"Verdict: BEATING THE BOOK by {result['edge'] * 100:.1f} pts")
    else:
        lines.append("Verdict: NO MEASURED EDGE")
    lines.append("")

    if n:
        lines.append(
            f"Edge vs the book (probability bets): win rate {result['win_rate']:.3f}, "
            f"mean price paid {result['mean_price']:.3f}, edge {result['edge']:+.3f}"
        )
        lines.append(
            f"Brier score (probability bets): {result['brier']:.4f} "
            "(lower is better; 0.25 is a coin flip)"
        )
    else:
        lines.append("Edge vs the book: no settled probability bets yet.")
        lines.append("Brier score: no settled probability bets yet.")
    lines.append(f"Total P&L (all settled decisions): ${result['total_pnl']:+.2f}")
    lines.append("")

    lines.append("Calibration (stated probability vs what happened):")
    if result["calibration"]:
        for bucket in result["calibration"]:
            low, high = bucket["band"]
            if bucket["n"] == 0:
                lines.append(f"  band {low:.2f} to {high:.2f}: n=0")
            else:
                lines.append(
                    f"  band {low:.2f} to {high:.2f}: n={bucket['n']}, "
                    f"stated {bucket['stated']:.3f}, actual {bucket['actual']:.3f}"
                )
    else:
        lines.append("  no settled probability bets yet")
    lines.append("")

    lines.append("Benchmark (stock picks with a recorded benchmark):")
    if result["benchmark_comparable"]:
        lines.append(
            f"  Beat the benchmark in {result['benchmark_beat']} of "
            f"{result['benchmark_comparable']} comparable decisions."
        )
    else:
        lines.append("  no comparable decisions yet")
    lines.append("")

    lines.append("Trials by category (every attempt counts, not only the ones that ran):")
    if result["trials_by_category"]:
        for entry in result["trials_by_category"]:
            lines.append(
                f"  {entry['category']}: {entry['decisions']} decisions, "
                f"{entry['blocked']} blocked at the gate, {entry['settled']} settled"
            )
    else:
        lines.append("  no ideas tried yet")
    lines.append("")

    lines.append("Loss causes (one tag per settled loss, first cause in time):")
    if result["losses_total"] == 0:
        lines.append("  no settled losses yet")
    else:
        for entry in result["loss_causes"]:
            lines.append(
                f"  {entry['cause']}: n={entry['n']}, P&L ${entry['pnl']:+.2f}"
            )
        if result["losses_untagged"]:
            lines.append(
                f"  untagged losses: {result['losses_untagged']} "
                "(every settled loss owes the journal one cause tag)"
            )
    lines.append("")

    if result["quarantine"]:
        lines.append("Quarantine detail:")
        for item in result["quarantine"]:
            lines.append(f"  {item}")
    return "\n".join(lines) + "\n"


def _write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record) + "\n")


def _selftest():
    failures = []

    def check(label, condition):
        print(f"  {'ok' if condition else 'FAIL'}: {label}")
        if not condition:
            failures.append(label)

    with tempfile.TemporaryDirectory() as tmp:
        journal_path = Path(tmp) / "decisions.jsonl"
        records = []
        # Ten probability bets: price 0.40, stated 0.60, six wins, four losses.
        for i in range(10):
            did = f"d-test-{i}"
            records.append(
                {
                    "type": "decision",
                    "id": did,
                    "ts": "2026-12-01T10:00:00Z",
                    "market": "KXBTC15M",
                    "side": "yes",
                    "price": 0.40,
                    "est_prob": 0.60,
                    "size_usd": 4.0,
                    "rationale": "synthetic",
                    "category": "btc-15min",
                    "benchmark": None,
                }
            )
            won = i < 6
            records.append(
                {
                    "type": "settlement",
                    "decision_id": did,
                    "ts": "2026-12-01T10:15:00Z",
                    "outcome": "win" if won else "loss",
                    "pnl_usd": 6.0 if won else -4.0,
                    "source": "synthetic",
                    "exit_price": None,
                    "benchmark_exit_price": None,
                }
            )
        # One stock pick that beat its benchmark: +10% vs VOO +5%.
        records.append(
            {
                "type": "decision",
                "id": "d-test-stock",
                "ts": "2026-12-01T11:00:00Z",
                "market": "MSFT",
                "side": "long",
                "price": 100.0,
                "est_prob": None,
                "size_usd": 10.0,
                "rationale": "synthetic",
                "category": "fed-watch",
                "benchmark": {"symbol": "VOO", "entry_price": 500.0},
            }
        )
        records.append(
            {
                "type": "settlement",
                "decision_id": "d-test-stock",
                "ts": "2026-12-02T11:00:00Z",
                "outcome": "win",
                "pnl_usd": 1.0,
                "source": "synthetic",
                "exit_price": 110.0,
                "benchmark_exit_price": 525.0,
            }
        )
        # One backdated settlement: quarantined by the forward-only guard.
        records.append(
            {
                "type": "decision",
                "id": "d-test-backdated",
                "ts": "2026-12-02T10:00:00Z",
                "market": "KXBTC15M",
                "side": "yes",
                "price": 0.40,
                "est_prob": 0.60,
                "size_usd": 4.0,
                "rationale": "synthetic",
                "category": "btc-15min",
                "benchmark": None,
            }
        )
        records.append(
            {
                "type": "settlement",
                "decision_id": "d-test-backdated",
                "ts": "2026-12-02T09:00:00Z",
                "outcome": "win",
                "pnl_usd": 6.0,
                "source": "synthetic",
                "exit_price": None,
                "benchmark_exit_price": None,
            }
        )
        # One decision left pending.
        records.append(
            {
                "type": "decision",
                "id": "d-test-pending",
                "ts": "2026-12-03T10:00:00Z",
                "market": "KXBTC15M",
                "side": "no",
                "price": 0.30,
                "est_prob": 0.55,
                "size_usd": 4.0,
                "rationale": "synthetic",
                "category": "btc-15min",
                "benchmark": None,
            }
        )
        # One blocked record: a bet the gate refused. It must be counted
        # as a gate save and excluded from every scoring number.
        records.append(
            {
                "type": "blocked",
                "action": "blocked",
                "id": "b-test-1",
                "ts": "2026-12-03T11:00:00Z",
                "market": "KXBTC15M",
                "side": "yes",
                "price": 0.45,
                "est_prob": 0.60,
                "size_usd": 4.0,
                "rationale": "synthetic",
                "category": "btc-15min",
                "reasons": ["PRICE_IN_FORBIDDEN_BAND"],
                "benchmark": None,
            }
        )
        _write_jsonl(journal_path, records)

        result = score_journal(journal_path)
        check("13 decisions recorded", result["decisions_total"] == 13)
        check("11 settled and counted", result["settled_total"] == 11)
        check("10 probability bets counted", result["prob_bets"] == 10)
        check("2 pending (backdated and unsettled)", result["pending"] == 2)
        check("1 quarantined (the backdated settlement)", len(result["quarantine"]) == 1)
        check("win rate is 0.6", abs(result["win_rate"] - 0.6) < 1e-9)
        check("mean price is 0.4", abs(result["mean_price"] - 0.4) < 1e-9)
        check("edge is +0.2", abs(result["edge"] - 0.2) < 1e-9)
        check("Brier is 0.24", abs(result["brier"] - 0.24) < 1e-9)
        check("total P&L is 20 + 1 = 21", result["total_pnl"] == 21.0)
        check("benchmark beaten in 1 of 1", result["benchmark_beat"] == 1 and result["benchmark_comparable"] == 1)
        check(
            "blocked record counted as exactly one gate save",
            result["gate_saves"] == 1,
        )
        check(
            "blocked record excluded from decisions, pending, settled, edge, Brier and P&L",
            result["decisions_total"] == 13
            and result["pending"] == 2
            and result["settled_total"] == 11
            and result["prob_bets"] == 10
            and abs(result["edge"] - 0.2) < 1e-9
            and abs(result["brier"] - 0.24) < 1e-9
            and result["total_pnl"] == 21.0,
        )
        check(
            "report prints the gate saves line",
            "Gate saves (bets the gates blocked before placing, counted only here): 1"
            in render_report(result, 10, journal_path),
        )
        check("ideas tried is 13 decisions plus 1 blocked = 14", result["ideas_tried"] == 14)
        trials = {t["category"]: t for t in result["trials_by_category"]}
        check(
            "trials by category: btc-15min 12 decisions, 1 blocked, 10 settled",
            trials["btc-15min"]["decisions"] == 12
            and trials["btc-15min"]["blocked"] == 1
            and trials["btc-15min"]["settled"] == 10,
        )
        check(
            "trials by category: fed-watch 1 decision, 0 blocked, 1 settled",
            trials["fed-watch"]["decisions"] == 1
            and trials["fed-watch"]["blocked"] == 0
            and trials["fed-watch"]["settled"] == 1,
        )
        check(
            "report prints the ideas tried line with the full count",
            "Ideas tried (decisions placed plus bets blocked at the gate): 14"
            in render_report(result, 10, journal_path),
        )
        bucket = [b for b in result["calibration"] if b["n"] == 10]
        check(
            "calibration bucket holds all ten bets, stated 0.6 actual 0.6",
            len(bucket) == 1 and abs(bucket[0]["stated"] - 0.6) < 1e-9 and abs(bucket[0]["actual"] - 0.6) < 1e-9,
        )
        report = render_report(result, 10, journal_path)
        check("verdict at the gate reads BEATING THE BOOK", "BEATING THE BOOK by 20.0 pts" in report)

        # A thin journal must refuse a verdict.
        thin_path = Path(tmp) / "thin.jsonl"
        _write_jsonl(thin_path, records[:6])  # three settled probability bets
        thin = score_journal(thin_path)
        thin_report = render_report(thin, 10, thin_path)
        check("thin journal has 3 probability bets", thin["prob_bets"] == 3)
        check(
            "thin journal verdict is NO VERDICT YET with the count",
            "NO VERDICT YET - 3 of 10 required" in thin_report,
        )

        # An empty journal is a valid, empty report.
        empty_path = Path(tmp) / "empty.jsonl"
        empty_path.write_text("", encoding="utf-8")
        empty = score_journal(empty_path)
        check("empty journal scores zero", empty["decisions_total"] == 0 and empty["prob_bets"] == 0)
        check(
            "empty journal verdict is NO VERDICT YET",
            "NO VERDICT YET - 0 of 10 required" in render_report(empty, 10, empty_path),
        )

    if failures:
        print(f"SELFTEST FAIL: {len(failures)} check(s) failed")
        return 1
    print("SELFTEST PASS")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="WatermelonMowMoney scorekeeper")
    parser.add_argument("--journal", default=str(DEFAULT_JOURNAL), help="path to decisions.jsonl")
    parser.add_argument("--rules", default=str(DEFAULT_RULES), help="path to rules.json")
    parser.add_argument("--selftest", action="store_true", help="run known-answer self-tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    try:
        min_settled = load_min_settled(Path(args.rules))
        result = score_journal(Path(args.journal))
    except BadInput as exc:
        print(f"ERROR: {exc}")
        return 2
    print(render_report(result, min_settled, Path(args.journal)), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
