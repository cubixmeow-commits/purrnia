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

Fee models (both live in fees.py, and the output always states which
one ran and with what parameters):

  generic    fee per contract is fee_rate * P * (1 - P). The open fee is
             charged at the entry price. The close fee is charged at
             P = 0.5, the price that maximizes the fee, because a
             contract held to settlement may pay no close fee at all.
             That deliberately overstates the cost. The fee rate is a
             required input: this script never assumes one silently.

  robinhood  The schedule reported for Robinhood prediction markets
             (see FEES.md): commission per contract is
             min(k * P * (1 - P), $0.01) with k = 0.10 standard or
             k = 0.05 with --gold, plus an exchange fee per contract
             (default the worst case $0.01). The close fee uses the
             actual schedule at P = 0.5 as the worst case, unless
             --held-to-settlement is passed, in which case there is no
             closing trade and no close fee. The schedule comes from
             secondary sources quoting Robinhood's official help
             center, effective June 1, 2026. Verify in the app.

In both modes, --held-to-settlement zeroes the close fee. Unknown costs
are priced as costs, never as free.

This script advises. It places nothing and writes nothing. Fail closed:
missing or malformed input blocks the bet.

Usage:
    python3 ev_check.py --est-prob 0.62 --price 0.30 --fee-rate 0.07
    python3 ev_check.py --est-prob 0.62 --price 0.30 --fee-mode robinhood
    python3 ev_check.py --est-prob 0.62 --price 0.30 \
        --fee-mode robinhood --gold --held-to-settlement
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fees as fees_module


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


def check(
    est_prob,
    price,
    fee_rate,
    rules,
    seconds_to_close=None,
    fee_mode="generic",
    gold=False,
    held_to_settlement=False,
    exchange_fee=fees_module.DEFAULT_EXCHANGE_FEE_USD,
):
    """Run the gauntlet. Raises BadInput on malformed input.

    fee_mode "generic" uses fee_rate in the quadratic model and ignores
    the Robinhood parameters. fee_mode "robinhood" uses the schedule in
    fees.py (k from the gold flag) and ignores fee_rate.
    """
    est_prob = _number("estimated probability", est_prob)
    price = _number("contract price", price)
    if not (0 < price < 1):
        raise BadInput(f"contract price must be in (0, 1), got {price}")
    if not (0 <= est_prob <= 1):
        raise BadInput(f"estimated probability must be in [0, 1], got {est_prob}")
    if fee_mode not in ("generic", "robinhood"):
        raise BadInput(f"fee mode must be 'generic' or 'robinhood', got {fee_mode!r}")
    if seconds_to_close is not None:
        seconds_to_close = _number("seconds to close", seconds_to_close)
        if seconds_to_close < 0:
            raise BadInput("seconds to close must not be negative")

    edge = est_prob - price
    breakdown = None
    try:
        if fee_mode == "generic":
            if fee_rate is None:
                raise BadInput("generic fee mode requires a fee rate; it is never assumed")
            fee_rate = _number("fee rate", fee_rate)
            if not (0 <= fee_rate < 1):
                raise BadInput(f"fee rate must be in [0, 1), got {fee_rate}")
            fee = fees_module.generic_fees(
                price, fee_rate, exit_price=0.5, held_to_settlement=held_to_settlement
            )
            rate_used = fee_rate
            fee_model_text = (
                "generic model: fee per contract = fee_rate * P * (1 - P). "
                "Open fee at the entry price. Close fee at P = 0.5, the "
                "worst case, unless held to settlement. The fee rate is an "
                "input, never an assumption."
            )
        else:
            fee = fees_module.robinhood_fees(
                price,
                gold=gold,
                exchange_fee=exchange_fee,
                exit_price=0.5,
                held_to_settlement=held_to_settlement,
            )
            rate_used = fee["k"]
            breakdown = {
                "commission_open_per_contract": fee["commission_open_per_contract"],
                "commission_close_worst_case_per_contract": fee[
                    "commission_close_per_contract"
                ],
                "exchange_fee_per_contract": fee["exchange_fee_per_contract"],
                "cap_per_contract_usd": fee["cap_per_contract_usd"],
            }
            fee_model_text = (
                "robinhood schedule: commission per contract = "
                "min(k * P * (1 - P), $0.01), k = "
                f"{fee['k']}, plus an exchange fee of "
                f"${fee['exchange_fee_per_contract']} per contract. Close "
                "fee at P = 0.5, the worst case, unless held to settlement. "
                "Schedule as reported by secondary sources quoting "
                "Robinhood's official help center, effective June 1, 2026; "
                "see FEES.md and verify in the app."
            )
    except fees_module.BadInput as exc:
        raise BadInput(str(exc))
    fee_open = fee["open_per_contract"]
    fee_close_worst = fee["close_per_contract"]
    fee_total = fee["total_per_contract"]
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

    result = {
        "verdict": "PASS" if not reasons else "BLOCK",
        "reasons": reasons,
        "inputs": {
            "est_prob": est_prob,
            "price": price,
            "fee_mode": fee_mode,
            "fee_rate_assumed": rate_used,
            "gold": bool(gold) if fee_mode == "robinhood" else False,
            "exchange_fee_per_contract": (
                fee["exchange_fee_per_contract"] if fee_mode == "robinhood" else None
            ),
            "held_to_settlement": bool(held_to_settlement),
            "seconds_to_close": seconds_to_close,
        },
        "edge_per_contract": round(edge, 6),
        "edge_cents": round(edge * 100, 2),
        "fee_open_per_contract": round(fee_open, 6),
        "fee_close_worst_case_per_contract": round(fee_close_worst, 6),
        "fee_total_worst_case_per_contract": round(fee_total, 6),
        "net_ev_per_contract": round(net_ev, 6),
        "fee_model": fee_model_text,
    }
    if breakdown is not None:
        result["fee_breakdown"] = breakdown
    return result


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

    # Robinhood fee mode. At price 0.30, standard k = 0.10: the open
    # commission min(0.10 * 0.3 * 0.7, 0.01) = 0.01 hits the cap, plus
    # the worst-case exchange fee 0.01 gives 0.02 open. The close at
    # P = 0.5 is also capped: 0.01 + 0.01 = 0.02. Total worst case 0.04.
    r = check(0.62, 0.30, None, rules, fee_mode="robinhood")
    check_case("robinhood mode: clean bet passes", r["verdict"] == "PASS")
    check_case("robinhood mode: open fee is capped commission plus exchange = 0.02", abs(r["fee_open_per_contract"] - 0.02) < 1e-9)
    check_case("robinhood mode: worst-case close fee is 0.02", abs(r["fee_close_worst_case_per_contract"] - 0.02) < 1e-9)
    check_case("robinhood mode: net EV is 0.32 - 0.04 = 0.28", abs(r["net_ev_per_contract"] - 0.28) < 1e-9)
    check_case("robinhood mode: output states the mode", r["inputs"]["fee_mode"] == "robinhood")
    check_case("robinhood mode: output states k as the rate", r["inputs"]["fee_rate_assumed"] == 0.10)
    check_case(
        "robinhood mode: breakdown carries the capped commission",
        r["fee_breakdown"]["commission_open_per_contract"] == 0.01,
    )

    r = check(0.62, 0.30, None, rules, fee_mode="robinhood", held_to_settlement=True)
    check_case("robinhood mode held to settlement: close fee is zero", r["fee_close_worst_case_per_contract"] == 0.0)
    check_case("robinhood mode held to settlement: net EV is 0.32 - 0.02 = 0.30", abs(r["net_ev_per_contract"] - 0.30) < 1e-9)

    r = check(0.99, 0.90, None, rules, fee_mode="robinhood", gold=True)
    check_case("robinhood gold: k is 0.05 in the output", r["inputs"]["fee_rate_assumed"] == 0.05)
    check_case(
        "robinhood gold at 0.90: open fee is 0.0045 commission + 0.01 exchange = 0.0145",
        abs(r["fee_open_per_contract"] - 0.0145) < 1e-9,
    )

    r = check(0.60, 0.45, None, rules, fee_mode="robinhood")
    check_case("robinhood mode: the forbidden band still blocks", "PRICE_IN_FORBIDDEN_BAND" in codes(r))

    r = check(0.50, 0.30, 0.07, rules, held_to_settlement=True)
    check_case(
        "generic mode held to settlement: close fee is zero and net EV is 0.20 - 0.0147",
        r["fee_close_worst_case_per_contract"] == 0.0 and abs(r["net_ev_per_contract"] - 0.1853) < 1e-9,
    )

    expect_bad("generic mode without a fee rate rejected", lambda: check(0.5, 0.3, None, rules))
    expect_bad("unknown fee mode rejected", lambda: check(0.5, 0.3, 0.07, rules, fee_mode="kalshi"))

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
        "--fee-mode",
        choices=["generic", "robinhood"],
        default="generic",
        help="which fee schedule to use (default generic)",
    )
    parser.add_argument(
        "--fee-rate",
        required=False,
        help="generic mode: fee rate for the quadratic fee model. Required there. Never assumed.",
    )
    parser.add_argument(
        "--gold",
        action="store_true",
        help="robinhood mode: use the Gold commission k of 0.05 instead of 0.10",
    )
    parser.add_argument(
        "--exchange-fee",
        help="robinhood mode: exchange fee per contract (default the worst case 0.01)",
    )
    parser.add_argument(
        "--held-to-settlement",
        action="store_true",
        help="the contract will be held to settlement: no closing trade, no close fee",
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
            (
                None
                if args.fee_rate is None
                else _cli_number("fee-rate", args.fee_rate)
            ),
            rules,
            seconds_to_close=(
                None
                if args.seconds_to_close is None
                else _cli_number("seconds-to-close", args.seconds_to_close)
            ),
            fee_mode=args.fee_mode,
            gold=args.gold,
            held_to_settlement=args.held_to_settlement,
            exchange_fee=(
                fees_module.DEFAULT_EXCHANGE_FEE_USD
                if args.exchange_fee is None
                else _cli_number("exchange-fee", args.exchange_fee)
            ),
        )
    except BadInput as exc:
        print(json.dumps({"verdict": "BLOCK", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
