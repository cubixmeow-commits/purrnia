#!/usr/bin/env python3
"""Append-only decision journal for WatermelonMowMoney.

The journal lives at journal/decisions.jsonl, one JSON object per line.
Two record types exist:

  decision    Written before the outcome is knowable. Carries the market
              or symbol, side, price paid, estimated probability, size,
              rationale, and category. A prediction is frozen here,
              before the world answers.
  settlement  Written later, keyed to a decision id. Carries the outcome
              (win or loss), the realized P&L, and the source of the
              outcome. A settlement never edits the decision it settles.
  blocked     Written by the session gate when a bet is refused before
              it is placed. Carries the same fields as a decision plus
              action "blocked" and the list of block reasons. A blocked
              record is not a decision: it was never placed, it can
              never be settled, and the scorekeeper counts it only as
              a gate save.

The file is append-only. This script opens it in append mode and adds
exactly one line per call. Existing lines are never read back for
rewriting, never modified, never deleted. A settlement for a decision id
that does not exist is refused, so the record cannot collect orphans.

Outcomes should come from the authoritative source (the broker's own
order and settlement history), and the settlement record names that
source. A bet that never executed gets no settlement and is never
scored. A bet still open simply has no settlement yet.

Usage:
    python3 journal.py add --market KXBTC15M --side yes --price 0.30 \
        --est-prob 0.50 --size 4 --category btc-15min \
        --rationale "momentum still rising with two minutes left"
    python3 journal.py add --market MSFT --side long --price 473.48 \
        --size 10 --category fed-watch --rationale "clean growth name" \
        --benchmark-symbol VOO --benchmark-price 665.83
    python3 journal.py settle --decision-id d-20261208T101500Z-ab12cd \
        --outcome win --pnl 6.00 --source "robinhood settlement"
    python3 journal.py blocked --market KXBTC15M --side yes \
        --price 0.45 --est-prob 0.60 --size 4 --category btc-15min \
        --rationale "wanted the momentum" --reason PRICE_IN_FORBIDDEN_BAND
    python3 journal.py --selftest
"""

import argparse
import json
import math
import os
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JOURNAL = ROOT / "journal" / "decisions.jsonl"


class BadInput(Exception):
    """Raised for any malformed input. Nothing is appended."""


def _number(name, raw):
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        raise BadInput(f"{name} must be a number, got {raw!r}")
    value = float(raw)
    if not math.isfinite(value):
        raise BadInput(f"{name} must be finite, got {raw!r}")
    return value


def _cli_number(name, raw):
    if raw is None:
        raise BadInput(f"missing required input: --{name}")
    try:
        return float(raw)
    except (TypeError, ValueError):
        raise BadInput(f"--{name} is not a number: {raw!r}")


def _now_iso():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _append_line(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def _read_records(path):
    records = []
    if not path.exists():
        return records
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return records


def add_decision(path, fields):
    market = fields.get("market")
    side = fields.get("side")
    rationale = fields.get("rationale")
    category = fields.get("category")
    for name, val in (
        ("market", market),
        ("side", side),
        ("rationale", rationale),
        ("category", category),
    ):
        if not isinstance(val, str) or not val.strip():
            raise BadInput(f"--{name} is required and must be non-empty text")
    price = _number("price", fields.get("price"))
    if price <= 0:
        raise BadInput("price must be positive")
    size = _number("size", fields.get("size"))
    if size <= 0:
        raise BadInput("size must be positive")
    est_prob = fields.get("est_prob")
    if est_prob is not None:
        est_prob = _number("est_prob", est_prob)
        if not (0 <= est_prob <= 1):
            raise BadInput("est_prob must be in [0, 1]")
    bench_symbol = fields.get("benchmark_symbol")
    bench_price = fields.get("benchmark_price")
    benchmark = None
    if (bench_symbol is None) != (bench_price is None):
        raise BadInput("benchmark symbol and benchmark price must come together")
    if bench_symbol is not None:
        bench_price = _number("benchmark_price", bench_price)
        if bench_price <= 0:
            raise BadInput("benchmark price must be positive")
        benchmark = {"symbol": bench_symbol, "entry_price": bench_price}

    stamp = _now_iso()
    record = {
        "type": "decision",
        "id": "d-" + stamp.replace(":", "").replace("-", "")[:15] + "-" + uuid.uuid4().hex[:6],
        "ts": stamp,
        "market": market,
        "side": side,
        "price": price,
        "est_prob": est_prob,
        "size_usd": size,
        "rationale": rationale,
        "category": category,
        "benchmark": benchmark,
    }
    _append_line(path, record)
    return record


def add_settlement(path, fields):
    decision_id = fields.get("decision_id")
    if not isinstance(decision_id, str) or not decision_id.strip():
        raise BadInput("--decision-id is required")
    outcome = fields.get("outcome")
    if outcome not in ("win", "loss"):
        raise BadInput("--outcome must be 'win' or 'loss'")
    pnl = _number("pnl", fields.get("pnl"))
    source = fields.get("source")
    if not isinstance(source, str) or not source.strip():
        raise BadInput("--source is required: name where the outcome came from")
    exit_price = fields.get("exit_price")
    if exit_price is not None:
        exit_price = _number("exit_price", exit_price)
        if exit_price <= 0:
            raise BadInput("exit price must be positive")
    bench_exit = fields.get("benchmark_exit_price")
    if bench_exit is not None:
        bench_exit = _number("benchmark_exit_price", bench_exit)
        if bench_exit <= 0:
            raise BadInput("benchmark exit price must be positive")

    known = {
        rec.get("id")
        for rec in _read_records(path)
        if rec.get("type") == "decision"
    }
    if decision_id not in known:
        raise BadInput(f"no decision with id {decision_id!r} exists in the journal")

    record = {
        "type": "settlement",
        "decision_id": decision_id,
        "ts": _now_iso(),
        "outcome": outcome,
        "pnl_usd": pnl,
        "source": source,
        "exit_price": exit_price,
        "benchmark_exit_price": bench_exit,
    }
    _append_line(path, record)
    return record


def add_blocked(path, fields):
    """Append one blocked record: a bet the gates refused before it was
    placed. It carries action "blocked" and the block reasons. It is not
    a decision, so it can never be settled or scored as one."""
    market = fields.get("market")
    side = fields.get("side")
    rationale = fields.get("rationale")
    category = fields.get("category")
    for name, val in (
        ("market", market),
        ("side", side),
        ("rationale", rationale),
        ("category", category),
    ):
        if not isinstance(val, str) or not val.strip():
            raise BadInput(f"--{name} is required and must be non-empty text")
    price = _number("price", fields.get("price"))
    if price <= 0:
        raise BadInput("price must be positive")
    size = _number("size", fields.get("size"))
    if size <= 0:
        raise BadInput("size must be positive")
    est_prob = fields.get("est_prob")
    if est_prob is not None:
        est_prob = _number("est_prob", est_prob)
        if not (0 <= est_prob <= 1):
            raise BadInput("est_prob must be in [0, 1]")
    reasons = fields.get("reasons")
    if (
        not isinstance(reasons, list)
        or not reasons
        or any(not isinstance(r, str) or not r.strip() for r in reasons)
    ):
        raise BadInput("a blocked record needs at least one non-empty block reason")

    stamp = _now_iso()
    record = {
        "type": "blocked",
        "action": "blocked",
        "id": "b-" + stamp.replace(":", "").replace("-", "")[:15] + "-" + uuid.uuid4().hex[:6],
        "ts": stamp,
        "market": market,
        "side": side,
        "price": price,
        "est_prob": est_prob,
        "size_usd": size,
        "rationale": rationale,
        "category": category,
        "reasons": list(reasons),
        "benchmark": None,
    }
    _append_line(path, record)
    return record


def _selftest():
    failures = []

    def check(label, condition):
        print(f"  {'ok' if condition else 'FAIL'}: {label}")
        if not condition:
            failures.append(label)

    def expect_bad(label, fn):
        try:
            fn()
        except BadInput:
            check(label, True)
        else:
            check(label, False)

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "journal" / "decisions.jsonl"
        d1 = add_decision(
            path,
            {
                "market": "KXBTC15M",
                "side": "yes",
                "price": 0.30,
                "est_prob": 0.50,
                "size": 4.0,
                "rationale": "test bet",
                "category": "btc-15min",
                "benchmark_symbol": None,
                "benchmark_price": None,
            },
        )
        d2 = add_decision(
            path,
            {
                "market": "MSFT",
                "side": "long",
                "price": 473.48,
                "est_prob": None,
                "size": 10.0,
                "rationale": "test stock",
                "category": "fed-watch",
                "benchmark_symbol": "VOO",
                "benchmark_price": 665.83,
            },
        )
        lines_after_adds = path.read_bytes()
        check("two decisions appended as two lines", lines_after_adds.count(b"\n") == 2)
        check("decision ids are distinct", d1["id"] != d2["id"])
        check(
            "benchmark recorded on the stock decision",
            d2["benchmark"] == {"symbol": "VOO", "entry_price": 665.83},
        )
        check("no benchmark on the prediction decision", d1["benchmark"] is None)

        add_settlement(
            path,
            {
                "decision_id": d1["id"],
                "outcome": "win",
                "pnl": 6.0,
                "source": "test settlement feed",
                "exit_price": None,
                "benchmark_exit_price": None,
            },
        )
        after = path.read_bytes()
        check("settlement appends exactly one line", after.count(b"\n") == 3)
        check(
            "existing lines are byte-identical after append (append-only)",
            after[: len(lines_after_adds)] == lines_after_adds,
        )
        records = _read_records(path)
        check(
            "settlement is keyed to the decision and keeps the decision untouched",
            records[2]["decision_id"] == d1["id"] and records[0].get("outcome") is None,
        )

        before_blocked = path.read_bytes()
        b1 = add_blocked(
            path,
            {
                "market": "KXBTC15M",
                "side": "yes",
                "price": 0.45,
                "est_prob": 0.60,
                "size": 4.0,
                "rationale": "wanted the momentum",
                "category": "btc-15min",
                "reasons": ["PRICE_IN_FORBIDDEN_BAND"],
            },
        )
        after_blocked = path.read_bytes()
        check("blocked record appends exactly one line", after_blocked.count(b"\n") == 4)
        check(
            "blocked append leaves existing lines byte-identical",
            after_blocked[: len(before_blocked)] == before_blocked,
        )
        check(
            "blocked record carries action blocked and its reasons",
            b1["type"] == "blocked"
            and b1["action"] == "blocked"
            and b1["reasons"] == ["PRICE_IN_FORBIDDEN_BAND"],
        )
        expect_bad(
            "settlement keyed to a blocked record refused (it is not a decision)",
            lambda: add_settlement(
                path,
                {
                    "decision_id": b1["id"],
                    "outcome": "win",
                    "pnl": 1.0,
                    "source": "test",
                    "exit_price": None,
                    "benchmark_exit_price": None,
                },
            ),
        )
        expect_bad(
            "blocked record without reasons refused",
            lambda: add_blocked(
                path,
                {
                    "market": "X",
                    "side": "yes",
                    "price": 0.30,
                    "est_prob": 0.5,
                    "size": 4.0,
                    "rationale": "bad",
                    "category": "test",
                    "reasons": [],
                },
            ),
        )

        expect_bad(
            "settlement for an unknown decision id refused",
            lambda: add_settlement(
                path,
                {
                    "decision_id": "d-does-not-exist",
                    "outcome": "win",
                    "pnl": 1.0,
                    "source": "test",
                    "exit_price": None,
                    "benchmark_exit_price": None,
                },
            ),
        )
        expect_bad(
            "negative size refused",
            lambda: add_decision(
                path,
                {
                    "market": "X",
                    "side": "yes",
                    "price": 0.30,
                    "est_prob": 0.5,
                    "size": -4.0,
                    "rationale": "bad",
                    "category": "test",
                    "benchmark_symbol": None,
                    "benchmark_price": None,
                },
            ),
        )
        expect_bad(
            "probability above 1 refused",
            lambda: add_decision(
                path,
                {
                    "market": "X",
                    "side": "yes",
                    "price": 0.30,
                    "est_prob": 1.4,
                    "size": 4.0,
                    "rationale": "bad",
                    "category": "test",
                    "benchmark_symbol": None,
                    "benchmark_price": None,
                },
            ),
        )
        expect_bad(
            "benchmark price without symbol refused",
            lambda: add_decision(
                path,
                {
                    "market": "X",
                    "side": "long",
                    "price": 10.0,
                    "est_prob": None,
                    "size": 4.0,
                    "rationale": "bad",
                    "category": "test",
                    "benchmark_symbol": None,
                    "benchmark_price": 100.0,
                },
            ),
        )
        check(
            "refused operations appended nothing",
            path.read_bytes().count(b"\n") == 4,
        )

    if failures:
        print(f"SELFTEST FAIL: {len(failures)} check(s) failed")
        return 1
    print("SELFTEST PASS")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="WatermelonMowMoney decision journal")
    parser.add_argument(
        "--journal",
        default=str(DEFAULT_JOURNAL),
        help="path to decisions.jsonl (created on first add)",
    )
    parser.add_argument("--selftest", action="store_true", help="run known-answer self-tests")
    sub = parser.add_subparsers(dest="command")

    p_add = sub.add_parser("add", help="append one decision record")
    p_add.add_argument("--market", required=True, help="market or symbol")
    p_add.add_argument("--side", required=True, help="side taken, e.g. yes, no, long")
    p_add.add_argument("--price", required=True, help="price paid")
    p_add.add_argument("--est-prob", help="your estimated probability, 0 to 1")
    p_add.add_argument("--size", required=True, help="size in USD")
    p_add.add_argument("--rationale", required=True, help="one line: why this bet")
    p_add.add_argument("--category", required=True, help="e.g. btc-15min, fed-watch")
    p_add.add_argument("--benchmark-symbol", help="e.g. VOO, for stock picks")
    p_add.add_argument("--benchmark-price", help="benchmark price at entry")

    p_settle = sub.add_parser("settle", help="append one settlement record")
    p_settle.add_argument("--decision-id", required=True)
    p_settle.add_argument("--outcome", required=True, choices=["win", "loss"])
    p_settle.add_argument("--pnl", required=True, help="realized P&L in USD (negative is a loss)")
    p_settle.add_argument("--source", required=True, help="where the outcome came from")
    p_settle.add_argument("--exit-price", help="exit price, for stock picks")
    p_settle.add_argument("--benchmark-exit-price", help="benchmark price at exit")

    p_blocked = sub.add_parser("blocked", help="append one blocked record (a bet the gates refused)")
    p_blocked.add_argument("--market", required=True, help="market or symbol")
    p_blocked.add_argument("--side", required=True, help="side that was refused, e.g. yes, no, long")
    p_blocked.add_argument("--price", required=True, help="price that was refused")
    p_blocked.add_argument("--est-prob", help="your estimated probability, 0 to 1")
    p_blocked.add_argument("--size", required=True, help="size in USD that was refused")
    p_blocked.add_argument("--rationale", required=True, help="one line: why the bet was wanted")
    p_blocked.add_argument("--category", required=True, help="e.g. btc-15min, fed-watch")
    p_blocked.add_argument(
        "--reason",
        action="append",
        required=True,
        help="one block reason code; repeat for several reasons",
    )

    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()
    if args.command is None:
        parser.print_help()
        return 2

    path = Path(args.journal)
    try:
        if args.command == "add":
            record = add_decision(
                path,
                {
                    "market": args.market,
                    "side": args.side,
                    "price": _cli_number("price", args.price),
                    "est_prob": (
                        None
                        if args.est_prob is None
                        else _cli_number("est-prob", args.est_prob)
                    ),
                    "size": _cli_number("size", args.size),
                    "rationale": args.rationale,
                    "category": args.category,
                    "benchmark_symbol": args.benchmark_symbol,
                    "benchmark_price": (
                        None
                        if args.benchmark_price is None
                        else _cli_number("benchmark-price", args.benchmark_price)
                    ),
                },
            )
        elif args.command == "blocked":
            record = add_blocked(
                path,
                {
                    "market": args.market,
                    "side": args.side,
                    "price": _cli_number("price", args.price),
                    "est_prob": (
                        None
                        if args.est_prob is None
                        else _cli_number("est-prob", args.est_prob)
                    ),
                    "size": _cli_number("size", args.size),
                    "rationale": args.rationale,
                    "category": args.category,
                    "reasons": args.reason,
                },
            )
        else:
            record = add_settlement(
                path,
                {
                    "decision_id": args.decision_id,
                    "outcome": args.outcome,
                    "pnl": _cli_number("pnl", args.pnl),
                    "source": args.source,
                    "exit_price": (
                        None
                        if args.exit_price is None
                        else _cli_number("exit-price", args.exit_price)
                    ),
                    "benchmark_exit_price": (
                        None
                        if args.benchmark_exit_price is None
                        else _cli_number(
                            "benchmark-exit-price", args.benchmark_exit_price
                        )
                    ),
                },
            )
    except BadInput as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(record))
    return 0


if __name__ == "__main__":
    sys.exit(main())
