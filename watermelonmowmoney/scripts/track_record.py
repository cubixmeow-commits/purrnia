#!/usr/bin/env python3
"""Regenerate TRACK_RECORD.md from the journal.

The track record page is a report, not a notebook. This script reads
the journal through score.py's own scoring functions (score is
imported as a module, so the numbers here can never drift from the
score report), counts any sweep events the journal carries, and
rewrites TRACK_RECORD.md whole. The season dates are left blank for
the human, on purpose: the page is generated from the journal and its
numbers are never hand-edited, but when a season starts is a human
fact, not a computed one.

Months banked counts sweep records in the journal (type "sweep").
Each sweep banks one month of subscription. A journal with no sweep
records banks zero months, and the page says so.

Fail closed: a missing or unreadable journal or rules file is an
error, never a blank page written over a good one.

Usage:
    python3 track_record.py
    python3 track_record.py --journal path/to/decisions.jsonl \
        --output path/to/TRACK_RECORD.md
    python3 track_record.py --selftest
"""

import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JOURNAL = ROOT / "journal" / "decisions.jsonl"
DEFAULT_RULES = ROOT / "rules.json"
DEFAULT_OUTPUT = ROOT / "TRACK_RECORD.md"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as score_module


class BadInput(Exception):
    """Raised when the journal or rules cannot be read at all."""


def count_sweeps(journal_path):
    """Count sweep events in the journal. Lenient per line on purpose:
    a line that cannot be parsed is score.py's quarantine problem, not
    a reason to refuse the count of the lines that can."""
    if not journal_path.exists():
        raise BadInput(f"journal not found: {journal_path}")
    count = 0
    with open(journal_path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(record, dict) and record.get("type") == "sweep":
                count += 1
    return count


def load_season_info(rules_path):
    try:
        with open(rules_path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
        stake = raw["stake_usd"]["value"]
        season_days = raw["season_days"]["value"]
        target = raw["sweep"]["value"]["subscription_target_usd"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise BadInput(f"cannot read season info from {rules_path}: {exc}")
    for name, value in (("stake_usd", stake), ("season_days", season_days)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise BadInput(f"rules value {name} is not a number")
    if target is not None and (
        isinstance(target, bool) or not isinstance(target, (int, float))
    ):
        raise BadInput("rules sweep subscription_target_usd is not a number or null")
    return {
        "stake_usd": float(stake),
        "season_days": int(season_days),
        "subscription_target_usd": None if target is None else float(target),
    }


def verdict_line(result, min_settled):
    """The verdict, computed exactly the way score.render_report does."""
    n = result["prob_bets"]
    if n < min_settled:
        return (
            f"NO VERDICT YET - {n} of {min_settled} required settled "
            "probability bets"
        )
    if result["edge"] is not None and result["edge"] > 0:
        return f"BEATING THE BOOK by {result['edge'] * 100:.1f} pts"
    return "NO MEASURED EDGE"


def build_markdown(result, min_settled, season, months_banked):
    lines = []
    lines.append("# WatermelonMowMoney Track Record")
    lines.append("")
    lines.append(
        "This page is generated from journal/decisions.jsonl by "
        "scripts/track_record.py, using the same scoring code as "
        "scripts/score.py. Never hand edit the numbers on this page. "
        "If a number here ever disagrees with the journal, the journal "
        "is right and this page is stale. The season dates are left "
        "blank for the human to fill in by hand."
    )
    lines.append("")
    lines.append(f"Season: ____ to ____ ({season['season_days']} days)")
    lines.append(f"Stake: ${season['stake_usd']:.0f}")
    target = season["subscription_target_usd"]
    lines.append(
        "Subscription target: "
        + (f"${target:.2f}" if target is not None else "____")
    )
    lines.append("")
    lines.append("## Verdict")
    lines.append("")
    lines.append(verdict_line(result, min_settled))
    lines.append("")
    lines.append("## Edge vs the book")
    lines.append("")
    if result["prob_bets"]:
        lines.append(
            f"Win rate {result['win_rate']:.3f}, mean price paid "
            f"{result['mean_price']:.3f}, edge {result['edge']:+.3f} "
            f"over {result['prob_bets']} settled probability bets."
        )
    else:
        lines.append("No settled probability bets yet.")
    lines.append("")
    lines.append("## Brier score")
    lines.append("")
    if result["prob_bets"]:
        lines.append(
            f"{result['brier']:.4f} (lower is better; 0.25 is a coin flip)"
        )
    else:
        lines.append("No settled probability bets yet.")
    lines.append("")
    lines.append("## Calibration")
    lines.append("")
    if result["calibration"]:
        for bucket in result["calibration"]:
            low, high = bucket["band"]
            if bucket["n"] == 0:
                lines.append(f"Band {low:.2f} to {high:.2f}: n=0")
            else:
                lines.append(
                    f"Band {low:.2f} to {high:.2f}: n={bucket['n']}, "
                    f"stated {bucket['stated']:.3f}, actual {bucket['actual']:.3f}"
                )
    else:
        lines.append("No settled probability bets yet.")
    lines.append("")
    lines.append("## Gate saves")
    lines.append("")
    lines.append(
        f"{result['gate_saves']} bet(s) the gates blocked before they "
        "were placed. Gate saves are counted here and never scored."
    )
    lines.append("")
    lines.append("## P&L and months banked")
    lines.append("")
    lines.append(f"Total P&L (all settled decisions): ${result['total_pnl']:+.2f}")
    lines.append("")
    lines.append(
        f"Months of subscription swept and banked this season: {months_banked}"
    )
    lines.append("")
    return "\n".join(lines)


def regenerate(journal_path, rules_path, output_path):
    min_settled = score_module.load_min_settled(rules_path)
    result = score_module.score_journal(journal_path)
    season = load_season_info(rules_path)
    months = count_sweeps(journal_path)
    text = build_markdown(result, min_settled, season, months)
    output_path.write_text(text, encoding="utf-8")
    return text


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
        rules_path = Path(tmp) / "rules.json"
        output_path = Path(tmp) / "TRACK_RECORD.md"
        rules_path.write_text(
            json.dumps(
                {
                    "stake_usd": {"value": 40},
                    "season_days": {"value": 30},
                    "edge_claim_min_settled": {"value": 10},
                    "sweep": {
                        "value": {"stake_usd": 40, "subscription_target_usd": None}
                    },
                }
            ),
            encoding="utf-8",
        )
        records = []
        for i in range(3):
            did = f"d-tr-{i}"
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
            won = i < 2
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
        records.append(
            {
                "type": "blocked",
                "action": "blocked",
                "id": "b-tr-1",
                "ts": "2026-12-01T11:00:00Z",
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
        records.append(
            {
                "type": "sweep",
                "ts": "2026-12-20T10:00:00Z",
                "amount_usd": 25.0,
                "note": "synthetic sweep",
            }
        )
        _write_jsonl(journal_path, records)

        check("one sweep event counts as one month banked", count_sweeps(journal_path) == 1)
        text = regenerate(journal_path, rules_path, output_path)
        check("the page is written to disk", output_path.read_text(encoding="utf-8") == text)
        check("header rule is on the page", "Never hand edit the numbers on this page" in text)
        check("season dates are left blank for the human", "Season: ____ to ____ (30 days)" in text)
        check(
            "verdict is gated: NO VERDICT YET at 3 of 10",
            "NO VERDICT YET - 3 of 10 required settled probability bets" in text,
        )
        check("edge line carries the numbers", "Win rate 0.667" in text and "edge +0.267" in text)
        check("Brier line is filled", "## Brier score" in text and "0.2267" in text)
        check("calibration section is filled", "Band 0.50 to 0.65: n=3" in text)
        check(
            "gate saves section counts the blocked record",
            "1 bet(s) the gates blocked" in text,
        )
        check("total P&L is 6 + 6 - 4 = 8", "Total P&L (all settled decisions): $+8.00" in text)
        check(
            "months banked reads the sweep event",
            "Months of subscription swept and banked this season: 1" in text,
        )

        empty_path = Path(tmp) / "empty.jsonl"
        empty_path.write_text("", encoding="utf-8")
        check("an empty journal banks zero months", count_sweeps(empty_path) == 0)
        empty_text = regenerate(empty_path, rules_path, output_path)
        check(
            "an empty journal still generates an honest page",
            "NO VERDICT YET - 0 of 10" in empty_text
            and "Months of subscription swept and banked this season: 0" in empty_text,
        )

        try:
            regenerate(Path(tmp) / "missing.jsonl", rules_path, output_path)
            check("a missing journal is an error, not a blank page", False)
        except (BadInput, score_module.BadInput):
            check("a missing journal is an error, not a blank page", True)

    if failures:
        print(f"SELFTEST FAIL: {len(failures)} check(s) failed")
        return 1
    print("SELFTEST PASS")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="WatermelonMowMoney track record regenerator"
    )
    parser.add_argument("--journal", default=str(DEFAULT_JOURNAL), help="path to decisions.jsonl")
    parser.add_argument("--rules", default=str(DEFAULT_RULES), help="path to rules.json")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="path of the page to write")
    parser.add_argument("--selftest", action="store_true", help="run known-answer self-tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    try:
        regenerate(Path(args.journal), Path(args.rules), Path(args.output))
    except (BadInput, score_module.BadInput) as exc:
        print(f"ERROR: {exc}")
        return 2
    print(f"Regenerated {args.output} from {args.journal}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
