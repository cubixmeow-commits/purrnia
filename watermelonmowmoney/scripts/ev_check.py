#!/usr/bin/env python3
"""Fee-aware expected-value worksheet for one prediction bet.

Modeled on AstroTick's decide_trade_fee_aware(): a pure function that runs
a bet through a gauntlet and returns PASS or BLOCK with machine-readable
reasons. The gauntlet, in order:

  1. The contract price must not sit inside the forbidden band from
     rules.json. Fees peak in the middle of the book and the spread eats
     the edge there.
  2. The stated edge (your estimated probability minus the price) must
     clear the minimum edge from rules.json.
  3. Net expected value per contract, after worst-case fees, must be
     positive.
  4. If the seconds left in the window are supplied, the bet must not
     fall inside the no-bet final window from rules.json.

Fee model: the fee per contract is rate * P * (1 - P), the quadratic
shape. The open fee is charged at the entry price. The close fee is
charged at P = 0.5, the price that maximizes the fee, because a contract
held to settlement may pay no close fee at all. That deliberately
overstates the cost. Unknown costs are priced as costs, never as free.

The fee rate is a required input. Robinhood's own fee schedule for these
contracts is unverified, so this script never assumes one silently. The
output always states which fee rate was assumed.

This script advises. It places nothing and writes nothing. Fail closed:
missing or malformed input blocks the bet.

Usage:
    python3 ev_check.py --est-prob 0.62 --price 0.30 --fee-rate 0.07
    python3 ev_check.py --est-prob 0.62 --price 0.30 --fee-rate 0.07 \
        --seconds-to-close 300
    python3 ev_check.py --selftest
"""

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES = ROOT / "rules.json"


class BadInput(Exception):
    """Raised for any input or rules problem. Always means BLOCK."""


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
    try:
        block = raw["prediction_bets"]["value"]
        band = block["forbidden_band"]
        rules = {
            "min_edge_cents": _number("min_edge_cents", block["min_edge_cents"]),
            "band_low": _number("forbidden_band[0]", band[0]),
            "band_high": _number("forbidden_band[1]", band[1]),
            "no_bet_final_seconds": _number(
                "no_bet_final_seconds", block["no_bet_final_seconds"]
            ),
        }
    except (KeyError, TypeError, IndexError):
        raise BadInput("rules file is missing a usable 'prediction_bets' rule")
    if not (0 < rules["band_low"] < rules["band_high"] < 1):
        raise BadInput("forbidden_band must satisfy 0 < low < high < 1")
    if rules["min_edge_cents"] < 0 or rules["no_bet_final_seconds"] < 0:
        raise BadInput("prediction bet rules must not be negative")
    return rules


def check(est_prob, price, fee_rate, rules, seconds_to_close=None):
    """Run the gauntlet. Raises BadInput on malformed input."""
    est_prob = _number("estimated probability", est_prob)
    price = _number("contract price", price)
    fee_rate = _number("fee rate", fee_rate)
    if not (0 < price < 1):
        raise BadInput(f"contract price must be in (0, 1), got {price}")
    if not (0 <= est_prob <= 1):
        raise BadInput(f"estimated probability must be in [0, 1], got {est_prob}")
    if not (0 <= fee_rate < 1):
        raise BadInput(f"fee rate must be in [0, 1), got {fee_rate}")
    if seconds_to_close is not None:
        seconds_to_close = _number("seconds to close", seconds_to_close)
        if seconds_to_close < 0:
            raise BadInput("seconds to close must not be negative")

    edge = est_prob - price
    fee_open = fee_rate * price * (1 - price)
    fee_close_worst = fee_rate * 0.25  # fee at P = 0.5, the maximum of P(1-P)
    fee_total = fee_open + fee_close_worst
    net_ev = edge - fee_total

    reasons = []
    if rules["band_low"] <= price <= rules["band_high"]:
        reasons.append(
            {
                "code": "PRICE_IN_FORBIDDEN_BAND",
                "detail": (
                    f"price {price:.2f} sits in the forbidden band "
                    f"[{rules['band_low']:.2f}, {rules['band_high']:.2f}]"
                ),
            }
        )
    if edge * 100 < rules["min_edge_cents"] - 1e-9:
        reasons.append(
            {
                "code": "EDGE_BELOW_MINIMUM",
                "detail": (
                    f"stated edge {edge * 100:.1f} cents is under the minimum "
                    f"{rules['min_edge_cents']:.0f} cents"
                ),
            }
        )
    if net_ev <= 0:
        reasons.append(
            {
                "code": "NET_EV_NOT_POSITIVE",
                "detail": (
                    f"net EV per contract after worst-case fees is "
                    f"{net_ev:.4f}, which is not positive"
                ),
            }
        )
    if (
        seconds_to_close is not None
        and seconds_to_close < rules["no_bet_final_seconds"]
    ):
        reasons.append(
            {
                "code": "INSIDE_NO_BET_WINDOW",
                "detail": (
                    f"{seconds_to_close:.0f} seconds left is inside the "
                    f"no-bet final {rules['no_bet_final_seconds']:.0f} seconds"
                ),
            }
        )

    return {
        "verdict": "PASS" if not reasons else "BLOCK",
        "reasons": reasons,
        "inputs": {
            "est_prob": est_prob,
            "price": price,
            "fee_rate_assumed": fee_rate,
            "seconds_to_close": seconds_to_close,
        },
        "edge_per_contract": round(edge, 6),
        "edge_cents": round(edge * 100, 2),
        "fee_open_per_contract": round(fee_open, 6),
        "fee_close_worst_case_per_contract": round(fee_close_worst, 6),
        "fee_total_worst_case_per_contract": round(fee_total, 6),
        "net_ev_per_contract": round(net_ev, 6),
        "fee_model": (
            "fee per contract = fee_rate * P * (1 - P). Open fee at the entry "
            "price. Close fee at P = 0.5, the worst case. A contract held to "
            "settlement may pay no close fee, so this overstates cost on "
            "purpose. The fee rate is an input, never an assumption: "
            "Robinhood's own schedule is unverified."
        ),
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

    def check_case(label, condition):
        print(f"  {'ok' if condition else 'FAIL'}: {label}")
        if not condition:
            failures.append(label)

    def codes(result):
        return [r["code"] for r in result["reasons"]]

    def expect_bad(label, fn):
        try:
            fn()
        except BadInput:
            check_case(label, True)
        else:
            check_case(label, False)

    rules = {
        "min_edge_cents": 10.0,
        "band_low": 0.35,
        "band_high": 0.56,
        "no_bet_final_seconds": 120.0,
    }

    r = check(0.50, 0.30, 0.07, rules)
    check_case("clean bet passes", r["verdict"] == "PASS" and r["reasons"] == [])
    check_case("edge is 20 cents", abs(r["edge_cents"] - 20.0) < 1e-9)
    check_case(
        "open fee is 0.07 * 0.3 * 0.7 = 0.0147",
        abs(r["fee_open_per_contract"] - 0.0147) < 1e-9,
    )
    check_case(
        "worst-case close fee is 0.07 * 0.25 = 0.0175",
        abs(r["fee_close_worst_case_per_contract"] - 0.0175) < 1e-9,
    )
    check_case(
        "net EV is 0.20 - 0.0322 = 0.1678",
        abs(r["net_ev_per_contract"] - 0.1678) < 1e-9,
    )
    check_case("output states the assumed fee rate", r["inputs"]["fee_rate_assumed"] == 0.07)

    r = check(0.60, 0.45, 0.07, rules)
    check_case("mid-book price blocked by the band", "PRICE_IN_FORBIDDEN_BAND" in codes(r))
    check_case("band block verdict is BLOCK", r["verdict"] == "BLOCK")

    r = check(0.35, 0.30, 0.07, rules)
    check_case("five-cent edge blocked as too small", "EDGE_BELOW_MINIMUM" in codes(r))

    r = check(0.315, 0.20, 0.50, rules)
    check_case(
        "edge above minimum but fees eat it: net EV block",
        "NET_EV_NOT_POSITIVE" in codes(r) and "EDGE_BELOW_MINIMUM" not in codes(r),
    )

    r = check(0.50, 0.30, 0.07, rules, seconds_to_close=60)
    check_case("bet inside the final window blocked", "INSIDE_NO_BET_WINDOW" in codes(r))
    r = check(0.50, 0.30, 0.07, rules, seconds_to_close=300)
    check_case("bet outside the final window not blocked for time", "INSIDE_NO_BET_WINDOW" not in codes(r))

    expect_bad("price of 1 rejected", lambda: check(0.5, 1.0, 0.07, rules))
    expect_bad("price of 0 rejected", lambda: check(0.5, 0.0, 0.07, rules))
    expect_bad("probability above 1 rejected", lambda: check(1.5, 0.3, 0.07, rules))
    expect_bad("negative fee rate rejected", lambda: check(0.5, 0.3, -0.1, rules))
    expect_bad("NaN price rejected", lambda: check(0.5, float("nan"), 0.07, rules))
    expect_bad("missing rules file rejected", lambda: load_rules(Path("/nonexistent/rules.json")))

    if failures:
        print(f"SELFTEST FAIL: {len(failures)} check(s) failed")
        return 1
    print("SELFTEST PASS")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="WatermelonMowMoney fee-aware EV worksheet for one prediction bet"
    )
    parser.add_argument("--est-prob", help="your estimated probability, 0 to 1")
    parser.add_argument("--price", help="contract price, strictly between 0 and 1")
    parser.add_argument(
        "--fee-rate",
        required=False,
        help="fee rate for the quadratic fee model. Required. Never assumed.",
    )
    parser.add_argument(
        "--seconds-to-close",
        help="optional: seconds left in the window, checked against the no-bet rule",
    )
    parser.add_argument("--rules", default=str(DEFAULT_RULES), help="path to rules.json")
    parser.add_argument("--selftest", action="store_true", help="run known-answer self-tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    try:
        rules = load_rules(Path(args.rules))
        result = check(
            _cli_number("est-prob", args.est_prob),
            _cli_number("price", args.price),
            _cli_number("fee-rate", args.fee_rate),
            rules,
            seconds_to_close=(
                None
                if args.seconds_to_close is None
                else _cli_number("seconds-to-close", args.seconds_to_close)
            ),
        )
    except BadInput as exc:
        print(json.dumps({"verdict": "BLOCK", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
