#!/usr/bin/env python3
"""The one-door pre-bet session for WatermelonMowMoney.

Every prediction bet enters through this door, or it does not enter
at all. The flow:

  1. The bankroll gate (bankroll.py) runs on the account value, from
     --value, or read live from the agent account through bridge.py
     when --live is passed.
  2. The size is checked against the gate's maximum bet.
  3. The EV worksheet (ev_check.py) runs on the estimated probability
     and the contract price, in the chosen fee mode.

If everything passes, the decision is appended to the journal through
journal.py and the decision id is printed. The human then places the
bet himself, in the app. This script never places anything.

If either gate blocks, every block reason is printed, and a blocked
record is appended to the journal with the reasons. The gate's saves
are on the record too: the scorekeeper counts them as gate saves and
never scores them as bets.

Malformed input (bad numbers, a missing fee rate in generic mode, no
account value source) is a usage error: exit 2, and nothing is
journaled, because a record built on broken input cannot be trusted.
A live read that fails is likewise a halt with exit 2 and no journal
record: the gates never evaluated the bet.

Exit codes: 0 recorded, 1 blocked, 2 halt or bad input.

Usage:
    python3 session.py --market KXBTC15M --est-prob 0.62 --price 0.30 \
        --size 4 --value 40 --fee-mode robinhood \
        --rationale "momentum still rising"
    python3 session.py --market KXBTC15M --est-prob 0.62 --price 0.30 \
        --size 4 --live --fee-rate 0.07 --seconds-to-close 300
    python3 session.py --selftest
"""

import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES = ROOT / "rules.json"
DEFAULT_JOURNAL = ROOT / "journal" / "decisions.jsonl"

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bankroll
import bridge
import ev_check
import fees as fees_module
import journal


class SessionError(Exception):
    """Malformed input or a failed read. Exit 2, nothing journaled."""


def _number(name, raw):
    try:
        return bankroll._number(name, raw)
    except bankroll.BadInput as exc:
        raise SessionError(str(exc))


def run_session(inp, bankroll_rules, ev_rules, journal_path):
    """Run both gates for one proposed bet and journal the outcome.

    inp carries: value, today_pnl (or None), net_deposits (or None),
    est_prob, price, size, seconds_to_close (or None), fee_mode,
    fee_rate (or None), gold, held_to_settlement, exchange_fee, and
    the journal fields market, side, rationale, category.

    Returns (exit_code, output_dict). Raises SessionError on malformed
    input, before anything is journaled.
    """
    value = _number("account value", inp["value"])
    if value < 0:
        raise SessionError("account value must not be negative")
    today_pnl = inp.get("today_pnl")
    if today_pnl is not None:
        today_pnl = _number("today pnl", today_pnl)
    net_deposits = inp.get("net_deposits")
    if net_deposits is not None:
        net_deposits = _number("net deposits", net_deposits)
    size = _number("size", inp["size"])
    if size <= 0:
        raise SessionError("size must be positive")

    try:
        br = bankroll.verdict(
            value,
            today_pnl if today_pnl is not None else 0.0,
            net_deposits if net_deposits is not None else value,
            bankroll_rules,
        )
    except bankroll.BadInput as exc:
        raise SessionError(str(exc))
    if net_deposits is None:
        br["net_deposits_usd"] = None
        br["total_pnl_vs_net_deposits_usd"] = None

    try:
        ev = ev_check.check(
            inp["est_prob"],
            inp["price"],
            inp.get("fee_rate"),
            ev_rules,
            seconds_to_close=inp.get("seconds_to_close"),
            fee_mode=inp.get("fee_mode", "generic"),
            gold=inp.get("gold", False),
            held_to_settlement=inp.get("held_to_settlement", False),
            exchange_fee=inp.get("exchange_fee", fees_module.DEFAULT_EXCHANGE_FEE_USD),
        )
    except ev_check.BadInput as exc:
        raise SessionError(str(exc))

    blocks = []
    for reason in br["reasons"]:
        code, _, detail = reason.partition(": ")
        blocks.append({"code": code, "detail": detail or reason, "gate": "bankroll"})
    if size > br["max_bet_usd"]:
        blocks.append(
            {
                "code": "SIZE_EXCEEDS_MAX_BET",
                "detail": (
                    f"size {size:.2f} exceeds the maximum bet "
                    f"{br['max_bet_usd']:.2f} at this account value"
                ),
                "gate": "bankroll",
            }
        )
    for reason in ev["reasons"]:
        blocks.append(
            {"code": reason["code"], "detail": reason["detail"], "gate": "ev_check"}
        )

    fields = {
        "market": inp["market"],
        "side": inp["side"],
        "price": inp["price"],
        "est_prob": inp["est_prob"],
        "size": size,
        "rationale": inp["rationale"],
        "category": inp["category"],
    }
    try:
        if blocks:
            record = journal.add_blocked(
                journal_path,
                dict(fields, reasons=[b["code"] for b in blocks]),
            )
            output = {
                "outcome": "BLOCKED",
                "blocked_id": record["id"],
                "block_reasons": blocks,
                "bankroll": br,
                "ev_check": ev,
            }
            return 1, output
        record = journal.add_decision(
            journal_path,
            dict(fields, benchmark_symbol=None, benchmark_price=None),
        )
    except journal.BadInput as exc:
        raise SessionError(str(exc))
    output = {
        "outcome": "RECORDED",
        "decision_id": record["id"],
        "block_reasons": [],
        "bankroll": br,
        "ev_check": ev,
    }
    return 0, output


def _base_input(**overrides):
    inp = {
        "value": 40.0,
        "today_pnl": 0.0,
        "net_deposits": 40.0,
        "est_prob": 0.62,
        "price": 0.30,
        "size": 4.0,
        "seconds_to_close": None,
        "fee_mode": "generic",
        "fee_rate": 0.07,
        "gold": False,
        "held_to_settlement": False,
        "exchange_fee": fees_module.DEFAULT_EXCHANGE_FEE_USD,
        "market": "KXBTC15M",
        "side": "yes",
        "rationale": "selftest bet",
        "category": "btc-15min",
    }
    inp.update(overrides)
    return inp


def _selftest():
    failures = []

    def check(label, condition):
        print(f"  {'ok' if condition else 'FAIL'}: {label}")
        if not condition:
            failures.append(label)

    bankroll_rules = {
        "max_bet_fraction": 0.10,
        "floor_usd": 10.0,
        "daily_loss_cap_usd": 4.0,
        "sweep_stake_usd": 40.0,
        "sweep_target_usd": None,
    }
    ev_rules = {
        "min_edge_cents": 10.0,
        "band_low": 0.35,
        "band_high": 0.56,
        "no_bet_final_seconds": 120.0,
    }

    import score as score_module

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "journal" / "decisions.jsonl"

        code, out = run_session(_base_input(), bankroll_rules, ev_rules, path)
        check("clean bet is recorded with exit 0", code == 0 and out["outcome"] == "RECORDED")
        decision_id = out["decision_id"]
        result = score_module.score_journal(path)
        check(
            "recorded decision is pending in the score, with no gate saves",
            result["decisions_total"] == 1 and result["pending"] == 1 and result["gate_saves"] == 0,
        )

        code, out = run_session(
            _base_input(price=0.45), bankroll_rules, ev_rules, path
        )
        check("band bet is blocked with exit 1", code == 1 and out["outcome"] == "BLOCKED")
        check(
            "band block reason is printed",
            any(b["code"] == "PRICE_IN_FORBIDDEN_BAND" for b in out["block_reasons"]),
        )
        result = score_module.score_journal(path)
        check(
            "blocked bet is a gate save, never pending or scored",
            result["gate_saves"] == 1
            and result["decisions_total"] == 1
            and result["pending"] == 1
            and result["settled_total"] == 0,
        )
        lines = path.read_text(encoding="utf-8").strip().split("\n")
        blocked_line = json.loads(lines[-1])
        check(
            "the blocked journal line carries action blocked and the reason",
            blocked_line["action"] == "blocked"
            and blocked_line["reasons"] == ["PRICE_IN_FORBIDDEN_BAND"],
        )
        check(
            "the recorded decision line is untouched by the blocked append",
            json.loads(lines[0])["id"] == decision_id,
        )

        code, out = run_session(
            _base_input(size=5.0), bankroll_rules, ev_rules, path
        )
        check(
            "oversize bet is blocked on size alone",
            code == 1
            and [b["code"] for b in out["block_reasons"]] == ["SIZE_EXCEEDS_MAX_BET"],
        )

        code, out = run_session(
            _base_input(value=9.0), bankroll_rules, ev_rules, path
        )
        check(
            "account at the floor is blocked with the floor reason",
            code == 1
            and any(b["code"] == "FLOOR_HALT" for b in out["block_reasons"]),
        )

        code, out = run_session(
            _base_input(fee_mode="robinhood", fee_rate=None),
            bankroll_rules,
            ev_rules,
            path,
        )
        check("robinhood fee mode passes the same clean bet", code == 0 and out["outcome"] == "RECORDED")
        check(
            "robinhood output states its fee mode",
            out["ev_check"]["inputs"]["fee_mode"] == "robinhood",
        )

        code, out = run_session(
            _base_input(seconds_to_close=30), bankroll_rules, ev_rules, path
        )
        check(
            "bet inside the final window is blocked",
            code == 1
            and any(b["code"] == "INSIDE_NO_BET_WINDOW" for b in out["block_reasons"]),
        )

        result = score_module.score_journal(path)
        check(
            "final tally: 2 recorded, 4 gate saves, nothing settled",
            result["decisions_total"] == 2
            and result["gate_saves"] == 4
            and result["settled_total"] == 0
            and result["total_pnl"] == 0.0,
        )

        try:
            run_session(_base_input(fee_rate=None), bankroll_rules, ev_rules, path)
            check("generic mode without a fee rate is a usage error", False)
        except SessionError:
            check("generic mode without a fee rate is a usage error", True)
        check(
            "the usage error journaled nothing",
            score_module.score_journal(path)["gate_saves"] == 4,
        )

    if failures:
        print(f"SELFTEST FAIL: {len(failures)} check(s) failed")
        return 1
    print("SELFTEST PASS")
    return 0


def _cli_number(name, raw):
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        raise SessionError(f"--{name} is not a number: {raw!r}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="WatermelonMowMoney one-door pre-bet session"
    )
    parser.add_argument("--market", help="market or symbol, e.g. KXBTC15M")
    parser.add_argument("--side", default="yes", help="side taken, e.g. yes, no (default yes)")
    parser.add_argument("--est-prob", help="your estimated probability, 0 to 1")
    parser.add_argument("--price", help="contract price, strictly between 0 and 1")
    parser.add_argument("--size", help="bet size in USD")
    parser.add_argument("--rationale", default="pre-bet session gate", help="one line: why this bet")
    parser.add_argument("--category", default="btc-15min", help="category (default btc-15min)")
    parser.add_argument("--seconds-to-close", help="optional: seconds left in the window")
    parser.add_argument("--value", help="current account value in USD (or use --live)")
    parser.add_argument(
        "--live",
        action="store_true",
        help="read the account value from the agent account through bridge.py",
    )
    parser.add_argument("--today-pnl", help="today's realized P&L in USD, if known")
    parser.add_argument("--net-deposits", help="total net deposits in USD, if known")
    parser.add_argument(
        "--fee-mode",
        choices=["generic", "robinhood"],
        default="generic",
        help="fee schedule for the EV check (default generic)",
    )
    parser.add_argument("--fee-rate", help="generic mode: the quadratic fee rate. Required there.")
    parser.add_argument("--gold", action="store_true", help="robinhood mode: Gold k of 0.05")
    parser.add_argument("--exchange-fee", help="robinhood mode: exchange fee per contract (default 0.01)")
    parser.add_argument("--held-to-settlement", action="store_true", help="no closing trade, no close fee")
    parser.add_argument("--rules", default=str(DEFAULT_RULES), help="path to rules.json")
    parser.add_argument("--journal", default=str(DEFAULT_JOURNAL), help="path to decisions.jsonl")
    parser.add_argument("--selftest", action="store_true", help="run known-answer self-tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    try:
        for name in ("market", "est_prob", "price", "size"):
            if getattr(args, name) is None:
                raise SessionError(f"missing required input: --{name.replace('_', '-')}")
        if args.live and args.value is not None:
            raise SessionError("pass either --value or --live, not both")
        if not args.live and args.value is None:
            raise SessionError("an account value source is required: --value or --live")
        rules_path = Path(args.rules)
        bankroll_rules = bankroll.load_rules(rules_path)
        ev_rules = ev_check.load_rules(rules_path)
        if args.live:
            try:
                _, value, _ = bridge.fetch_account(bridge.call_connector)
            except bridge.BridgeError as exc:
                print(json.dumps({"outcome": "HALT", "error": str(exc)}, indent=2))
                return 2
        else:
            value = _cli_number("value", args.value)
        inp = {
            "value": value,
            "today_pnl": _cli_number("today-pnl", args.today_pnl),
            "net_deposits": _cli_number("net-deposits", args.net_deposits),
            "est_prob": _cli_number("est-prob", args.est_prob),
            "price": _cli_number("price", args.price),
            "size": _cli_number("size", args.size),
            "seconds_to_close": _cli_number("seconds-to-close", args.seconds_to_close),
            "fee_mode": args.fee_mode,
            "fee_rate": _cli_number("fee-rate", args.fee_rate),
            "gold": args.gold,
            "held_to_settlement": args.held_to_settlement,
            "exchange_fee": (
                fees_module.DEFAULT_EXCHANGE_FEE_USD
                if args.exchange_fee is None
                else _cli_number("exchange-fee", args.exchange_fee)
            ),
            "market": args.market,
            "side": args.side,
            "rationale": args.rationale,
            "category": args.category,
        }
        code, output = run_session(inp, bankroll_rules, ev_rules, Path(args.journal))
    except (SessionError, bankroll.BadInput, ev_check.BadInput) as exc:
        print(json.dumps({"outcome": "HALT", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(output, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
