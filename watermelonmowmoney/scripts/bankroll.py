#!/usr/bin/env python3
"""Bankroll gate for WatermelonMowMoney.

Reads the constitution in rules.json and answers four questions about the
account right now:

  1. How large a bet is allowed (max_bet_fraction of the current value).
  2. Whether the floor halt is active (value at or below floor_usd).
  3. Whether the daily loss cap is hit (today's realized P&L at or below
     negative daily_loss_cap_usd; the boundary counts, as a halt).
  4. Whether the sweep condition is met (value at or above the sweep
     stake plus the subscription target; only when the target is set).

It also reports total P&L measured against net deposits, the FriesTrader
base: what the human actually put in, never a flattering base.

This script advises. It places nothing, previews nothing, and writes
nothing. Fail closed: missing or malformed input produces a HALT verdict
with the reason printed, never a guess.

Usage:
    python3 bankroll.py --value 38.50 --today-pnl -1.25 --net-deposits 40
    python3 bankroll.py --selftest
"""

import argparse
import json
import math
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES = ROOT / "rules.json"


class BadInput(Exception):
    """Raised for any input or rules problem. Always means HALT."""


def _number(name, raw):
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        raise BadInput(f"{name} must be a number, got {raw!r}")
    value = float(raw)
    if not math.isfinite(value):
        raise BadInput(f"{name} must be finite, got {raw!r}")
    return value


def load_rules(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise BadInput(f"cannot read rules file {path}: {exc}")

    def rule_value(key):
        try:
            return raw[key]["value"]
        except (KeyError, TypeError):
            raise BadInput(f"rules file is missing a usable '{key}' rule")

    rules = {
        "max_bet_fraction": _number("max_bet_fraction", rule_value("max_bet_fraction")),
        "floor_usd": _number("floor_usd", rule_value("floor_usd")),
        "daily_loss_cap_usd": _number(
            "daily_loss_cap_usd", rule_value("daily_loss_cap_usd")
        ),
    }
    sweep = rule_value("sweep")
    if (
        not isinstance(sweep, dict)
        or "stake_usd" not in sweep
        or "subscription_target_usd" not in sweep
    ):
        raise BadInput(
            "rules sweep rule must carry stake_usd and subscription_target_usd"
        )
    rules["sweep_stake_usd"] = _number("sweep.stake_usd", sweep["stake_usd"])
    target = sweep["subscription_target_usd"]
    rules["sweep_target_usd"] = (
        None if target is None else _number("sweep.subscription_target_usd", target)
    )
    if not (0 < rules["max_bet_fraction"] <= 1):
        raise BadInput("max_bet_fraction must be in (0, 1]")
    if rules["floor_usd"] < 0 or rules["daily_loss_cap_usd"] < 0:
        raise BadInput("floor_usd and daily_loss_cap_usd must not be negative")
    if rules["sweep_target_usd"] is not None and rules["sweep_target_usd"] < 0:
        raise BadInput("sweep subscription target must not be negative")
    return rules


def verdict(value, today_pnl, net_deposits, rules):
    """Compute the bankroll verdict. Raises BadInput on malformed input."""
    value = _number("account value", value)
    today_pnl = _number("today pnl", today_pnl)
    net_deposits = _number("net deposits", net_deposits)
    if value < 0:
        raise BadInput("account value must not be negative")
    if net_deposits < 0:
        raise BadInput("net deposits must not be negative")

    reasons = []
    floor_halt = value <= rules["floor_usd"]
    if floor_halt:
        reasons.append(
            "FLOOR_HALT: account value "
            f"{value:.2f} is at or below the floor {rules['floor_usd']:.2f}. "
            "Stop and review before any new bet."
        )
    daily_cap_hit = today_pnl <= -rules["daily_loss_cap_usd"]
    if daily_cap_hit:
        reasons.append(
            "DAILY_LOSS_CAP: today's realized P&L "
            f"{today_pnl:.2f} reached the daily loss cap "
            f"{rules['daily_loss_cap_usd']:.2f}. No new entries today."
        )
    halted = floor_halt or daily_cap_hit

    cap = math.floor(value * rules["max_bet_fraction"] * 100) / 100
    target = rules["sweep_target_usd"]
    if target is None:
        sweep = {"target_set": False, "threshold_usd": None, "met": False}
    else:
        threshold = rules["sweep_stake_usd"] + target
        sweep = {
            "target_set": True,
            "threshold_usd": round(threshold, 2),
            "met": value >= threshold,
        }

    return {
        "status": "HALT" if halted else "OK",
        "account_value_usd": round(value, 2),
        "net_deposits_usd": round(net_deposits, 2),
        "total_pnl_vs_net_deposits_usd": round(value - net_deposits, 2),
        "max_bet_usd": round(cap, 2),
        "allowed_bet_usd": 0.0 if halted else round(cap, 2),
        "floor_halt": floor_halt,
        "daily_loss_cap_hit": daily_cap_hit,
        "sweep": sweep,
        "reasons": reasons,
    }


def _cli_number(name, raw):
    if raw is None:
        raise BadInput(f"missing required input: --{name}")
    try:
        return float(raw)
    except (TypeError, ValueError):
        raise BadInput(f"--{name} is not a number: {raw!r}")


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

    base_rules = {
        "max_bet_fraction": 0.10,
        "floor_usd": 10.0,
        "daily_loss_cap_usd": 4.0,
        "sweep_stake_usd": 40.0,
        "sweep_target_usd": None,
    }
    with tempfile.TemporaryDirectory() as tmp:
        rules_path = Path(tmp) / "rules.json"
        rules_path.write_text(
            json.dumps(
                {
                    "max_bet_fraction": {"value": 0.10},
                    "floor_usd": {"value": 10},
                    "daily_loss_cap_usd": {"value": 4},
                    "sweep": {
                        "value": {"stake_usd": 40, "subscription_target_usd": 25}
                    },
                }
            ),
            encoding="utf-8",
        )
        loaded = load_rules(rules_path)
        check("rules file loads and sweep target parses", loaded["sweep_target_usd"] == 25.0)
        swept = verdict(65.0, 0.0, 40.0, loaded)
        check("sweep met at stake plus target (65 >= 40 + 25)", swept["sweep"]["met"] is True)
        check("sweep threshold reported as 65", swept["sweep"]["threshold_usd"] == 65.0)
        check(
            "sweep not met one cent below threshold",
            verdict(64.99, 0.0, 40.0, loaded)["sweep"]["met"] is False,
        )

    v = verdict(40.0, 0.0, 40.0, base_rules)
    check("base case status OK", v["status"] == "OK")
    check("max bet at $40 stake is $4.00", v["max_bet_usd"] == 4.0)
    check("allowed bet equals max bet when not halted", v["allowed_bet_usd"] == 4.0)
    check("no floor halt at $40", v["floor_halt"] is False)
    check("no daily cap hit at zero P&L", v["daily_loss_cap_hit"] is False)
    check("sweep unset while target is null", v["sweep"]["target_set"] is False)
    check("sweep never met while target is null", v["sweep"]["met"] is False)
    check("P&L vs net deposits is zero at stake", v["total_pnl_vs_net_deposits_usd"] == 0.0)

    check("max bet rounds down to the cent", verdict(38.55, 0.0, 40.0, base_rules)["max_bet_usd"] == 3.85)
    check("floor halt at exactly the floor", verdict(10.0, 0.0, 40.0, base_rules)["floor_halt"] is True)
    check("no floor halt one cent above the floor", verdict(10.01, 0.0, 40.0, base_rules)["floor_halt"] is False)
    check("halted verdict zeroes the allowed bet", verdict(10.0, 0.0, 40.0, base_rules)["allowed_bet_usd"] == 0.0)
    check("daily cap hit at exactly the cap", verdict(40.0, -4.0, 40.0, base_rules)["daily_loss_cap_hit"] is True)
    check("daily cap not hit one cent above it", verdict(40.0, -3.99, 40.0, base_rules)["daily_loss_cap_hit"] is False)
    check(
        "P&L vs net deposits tracks a loss",
        verdict(36.0, -4.0, 40.0, base_rules)["total_pnl_vs_net_deposits_usd"] == -4.0,
    )

    expect_bad("negative account value rejected", lambda: verdict(-1.0, 0.0, 40.0, base_rules))
    expect_bad("negative net deposits rejected", lambda: verdict(40.0, 0.0, -5.0, base_rules))
    expect_bad("NaN account value rejected", lambda: verdict(float("nan"), 0.0, 40.0, base_rules))
    expect_bad("text account value rejected", lambda: verdict("forty", 0.0, 40.0, base_rules))
    expect_bad("missing rules file rejected", lambda: load_rules(Path("/nonexistent/rules.json")))

    if failures:
        print(f"SELFTEST FAIL: {len(failures)} check(s) failed")
        return 1
    print("SELFTEST PASS")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="WatermelonMowMoney bankroll gate")
    parser.add_argument("--value", help="current account value in USD")
    parser.add_argument("--today-pnl", help="today's realized P&L in USD (negative is a loss)")
    parser.add_argument("--net-deposits", help="total net deposits in USD")
    parser.add_argument("--rules", default=str(DEFAULT_RULES), help="path to rules.json")
    parser.add_argument("--selftest", action="store_true", help="run known-answer self-tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    try:
        rules = load_rules(Path(args.rules))
        result = verdict(
            _cli_number("value", args.value),
            _cli_number("today-pnl", args.today_pnl),
            _cli_number("net-deposits", args.net_deposits),
            rules,
        )
    except BadInput as exc:
        print(json.dumps({"status": "HALT", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
