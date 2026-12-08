#!/usr/bin/env python3
"""Fee models for WatermelonMowMoney prediction contracts.

Two models live here, and every caller must say which one it used.

  robinhood  The schedule reported for Robinhood prediction markets.
             Commission per contract is k * P * (1 - P), with k = 0.10
             standard or k = 0.05 with Robinhood Gold, capped at $0.01
             per contract. An exchange fee of up to $0.01 per contract
             applies on top; the parameter defaults to that worst case.
             Fees are charged on opening and closing trades. A contract
             held to settlement has no closing trade, so its close fee
             is zero. These figures come from four secondary sources
             consistently quoting Robinhood's official help center,
             schedule effective June 1, 2026. See FEES.md. Verify in
             the app before relying on them.

  generic    The older quadratic model: fee per contract is
             rate * P * (1 - P) for a caller-supplied rate. No cap, no
             exchange fee. Kept so worksheets can be run against any
             assumed schedule.

Documented simplification: Robinhood rounds the commission up to the
cent per order. This module works per contract and does not model that
rounding, so at very small order sizes it can understate the real
commission by under a cent per order. At our size that is noise, and
the worst-case exchange fee assumption covers it.

This module advises. It places nothing and writes nothing. Fail
closed: malformed input raises BadInput.

Usage:
    python3 fees.py --price 0.50
    python3 fees.py --price 0.90 --contracts 100
    python3 fees.py --price 0.30 --gold --held-to-settlement
    python3 fees.py --selftest
"""

import argparse
import json
import math
import sys

CAP_PER_CONTRACT_USD = 0.01
K_STANDARD = 0.10
K_GOLD = 0.05
EXCHANGE_FEE_MAX_USD = 0.01
DEFAULT_EXCHANGE_FEE_USD = 0.01


class BadInput(Exception):
    """Raised for any malformed input. Callers must fail closed."""


def _number(name, raw):
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        raise BadInput(f"{name} must be a number, got {raw!r}")
    value = float(raw)
    if not math.isfinite(value):
        raise BadInput(f"{name} must be finite, got {raw!r}")
    return value


def _price(name, raw):
    value = _number(name, raw)
    if not (0 < value < 1):
        raise BadInput(f"{name} must be in (0, 1), got {value}")
    return value


def _exchange_fee(raw):
    value = _number("exchange fee per contract", raw)
    if not (0 <= value <= EXCHANGE_FEE_MAX_USD):
        raise BadInput(
            "exchange fee per contract must be in "
            f"[0, {EXCHANGE_FEE_MAX_USD}], got {value}"
        )
    return value


def robinhood_commission(price, gold=False):
    """Commission per contract under the Robinhood schedule, before the
    exchange fee: min(k * P * (1 - P), cap)."""
    price = _price("contract price", price)
    k = K_GOLD if gold else K_STANDARD
    return min(k * price * (1 - price), CAP_PER_CONTRACT_USD)


def robinhood_fees(
    price,
    gold=False,
    exchange_fee=DEFAULT_EXCHANGE_FEE_USD,
    exit_price=None,
    held_to_settlement=False,
):
    """Open and close fees per contract under the Robinhood schedule.

    The close fee is computed the same way at the exit price. When no
    exit price is given, the entry price is used; callers who want the
    worst case pass exit_price=0.5, where P * (1 - P) is largest. A
    contract held to settlement has no closing trade, so the close fee
    is zero, exchange fee included.
    """
    price = _price("contract price", price)
    exchange_fee = _exchange_fee(exchange_fee)
    k = K_GOLD if gold else K_STANDARD

    commission_open = robinhood_commission(price, gold=gold)
    open_total = commission_open + exchange_fee
    if held_to_settlement:
        commission_close = 0.0
        close_total = 0.0
        exit_used = None
    else:
        exit_used = price if exit_price is None else _price("exit price", exit_price)
        commission_close = robinhood_commission(exit_used, gold=gold)
        close_total = commission_close + exchange_fee

    return {
        "mode": "robinhood",
        "k": k,
        "gold": bool(gold),
        "cap_per_contract_usd": CAP_PER_CONTRACT_USD,
        "exchange_fee_per_contract": exchange_fee,
        "held_to_settlement": bool(held_to_settlement),
        "exit_price_used_for_close": exit_used,
        "commission_open_per_contract": round(commission_open, 6),
        "commission_close_per_contract": round(commission_close, 6),
        "open_per_contract": round(open_total, 6),
        "close_per_contract": round(close_total, 6),
        "total_per_contract": round(open_total + close_total, 6),
    }


def generic_fees(price, fee_rate, exit_price=0.5, held_to_settlement=False):
    """Open and close fees per contract under the generic quadratic
    model: fee_rate * P * (1 - P), no cap, no exchange fee. The close
    fee defaults to an exit price of 0.5, the worst case. A contract
    held to settlement is charged no close fee."""
    price = _price("contract price", price)
    fee_rate = _number("fee rate", fee_rate)
    if not (0 <= fee_rate < 1):
        raise BadInput(f"fee rate must be in [0, 1), got {fee_rate}")
    open_fee = fee_rate * price * (1 - price)
    if held_to_settlement:
        close_fee = 0.0
        exit_used = None
    else:
        exit_used = _price("exit price", exit_price)
        close_fee = fee_rate * exit_used * (1 - exit_used)
    return {
        "mode": "generic",
        "fee_rate": fee_rate,
        "held_to_settlement": bool(held_to_settlement),
        "exit_price_used_for_close": exit_used,
        "open_per_contract": round(open_fee, 6),
        "close_per_contract": round(close_fee, 6),
        "total_per_contract": round(open_fee + close_fee, 6),
    }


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

    # Robinhood's own published example: 100 contracts at 0.90, standard
    # k = 0.10. Commission per contract is 0.10 * 0.9 * 0.1 = 0.009, so
    # 100 contracts cost $0.90 of commission before the exchange fee.
    one = robinhood_fees(0.90, exchange_fee=0.0)
    check(
        "published example: commission per contract at 0.90 is 0.009",
        abs(one["commission_open_per_contract"] - 0.009) < 1e-9,
    )
    check(
        "published example: 100 contracts at 0.90 cost $0.90 commission",
        abs(100 * one["commission_open_per_contract"] - 0.90) < 1e-6,
    )

    mid = robinhood_fees(0.50)
    check(
        "cap binds at mid price: standard commission is the $0.01 cap",
        mid["commission_open_per_contract"] == CAP_PER_CONTRACT_USD,
    )
    check(
        "worst case all-in at mid prices is $0.02 per contract per side",
        mid["open_per_contract"] == 0.02 and mid["close_per_contract"] == 0.02,
    )
    check(
        "round trip at mid prices costs $0.04 per contract worst case",
        mid["total_per_contract"] == 0.04,
    )

    check(
        "below the cap the formula runs: at 0.10 commission is 0.009",
        abs(robinhood_commission(0.10) - 0.009) < 1e-9,
    )
    check(
        "at 0.25 the standard formula 0.01875 is capped to 0.01",
        robinhood_commission(0.25) == CAP_PER_CONTRACT_USD,
    )
    gold_mid = robinhood_fees(0.50, gold=True)
    check("gold k is 0.05", gold_mid["k"] == K_GOLD)
    check(
        "gold at 0.25 is under the cap: 0.05 * 0.25 * 0.75 = 0.009375",
        abs(robinhood_commission(0.25, gold=True) - 0.009375) < 1e-9,
    )
    check(
        "gold at 0.50 is capped too: 0.0125 becomes 0.01",
        robinhood_commission(0.50, gold=True) == CAP_PER_CONTRACT_USD,
    )

    held = robinhood_fees(0.30, held_to_settlement=True)
    check("held to settlement zeroes the close fee", held["close_per_contract"] == 0.0)
    check(
        "held to settlement still pays the open fee",
        held["open_per_contract"] == held["total_per_contract"] and held["open_per_contract"] > 0,
    )
    exited = robinhood_fees(0.30, exit_price=0.5)
    check(
        "close at exit 0.5 uses the capped commission plus exchange fee",
        exited["close_per_contract"] == 0.02,
    )
    no_exchange = robinhood_fees(0.50, exchange_fee=0.0)
    check(
        "exchange fee parameter is honored at zero",
        no_exchange["open_per_contract"] == CAP_PER_CONTRACT_USD,
    )

    gen = generic_fees(0.30, 0.07)
    check(
        "generic open fee matches the old model: 0.07 * 0.3 * 0.7 = 0.0147",
        abs(gen["open_per_contract"] - 0.0147) < 1e-9,
    )
    check(
        "generic close fee at 0.5 is 0.07 * 0.25 = 0.0175",
        abs(gen["close_per_contract"] - 0.0175) < 1e-9,
    )
    check(
        "generic held to settlement zeroes the close fee",
        generic_fees(0.30, 0.07, held_to_settlement=True)["close_per_contract"] == 0.0,
    )

    expect_bad("price of 1 rejected", lambda: robinhood_fees(1.0))
    expect_bad("price of 0 rejected", lambda: generic_fees(0.0, 0.07))
    expect_bad(
        "exchange fee above the published maximum rejected",
        lambda: robinhood_fees(0.5, exchange_fee=0.02),
    )
    expect_bad("negative exchange fee rejected", lambda: robinhood_fees(0.5, exchange_fee=-0.01))
    expect_bad("fee rate of 1 rejected in generic mode", lambda: generic_fees(0.5, 1.0))
    expect_bad("NaN price rejected", lambda: robinhood_fees(float("nan")))

    if failures:
        print(f"SELFTEST FAIL: {len(failures)} check(s) failed")
        return 1
    print("SELFTEST PASS")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="WatermelonMowMoney fee models")
    parser.add_argument("--price", help="contract price, strictly between 0 and 1")
    parser.add_argument("--mode", choices=["robinhood", "generic"], default="robinhood")
    parser.add_argument("--gold", action="store_true", help="Robinhood mode: use the Gold k of 0.05")
    parser.add_argument("--fee-rate", help="generic mode: the quadratic fee rate")
    parser.add_argument(
        "--exchange-fee",
        default=str(DEFAULT_EXCHANGE_FEE_USD),
        help="Robinhood mode: exchange fee per contract (default the worst case 0.01)",
    )
    parser.add_argument("--exit-price", help="price used for the close fee (default: entry price in Robinhood mode, 0.5 in generic mode)")
    parser.add_argument("--held-to-settlement", action="store_true", help="no closing trade, so no close fee")
    parser.add_argument("--contracts", help="optional: also report totals for this many contracts")
    parser.add_argument("--selftest", action="store_true", help="run known-answer self-tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    try:
        if args.price is None:
            raise BadInput("missing required input: --price")
        price = float(args.price)
        if args.mode == "robinhood":
            result = robinhood_fees(
                price,
                gold=args.gold,
                exchange_fee=float(args.exchange_fee),
                exit_price=None if args.exit_price is None else float(args.exit_price),
                held_to_settlement=args.held_to_settlement,
            )
        else:
            if args.fee_rate is None:
                raise BadInput("generic mode requires --fee-rate")
            result = generic_fees(
                price,
                float(args.fee_rate),
                exit_price=0.5 if args.exit_price is None else float(args.exit_price),
                held_to_settlement=args.held_to_settlement,
            )
        if args.contracts is not None:
            count = float(args.contracts)
            if not math.isfinite(count) or count <= 0:
                raise BadInput("--contracts must be a positive number")
            result["contracts"] = count
            result["open_total"] = round(result["open_per_contract"] * count, 4)
            result["close_total"] = round(result["close_per_contract"] * count, 4)
            result["total"] = round(result["total_per_contract"] * count, 4)
    except (BadInput, ValueError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
