#!/usr/bin/env python3
"""Bridge from the Robinhood agent account to the bankroll gate.

Reads the agent (MCP) account through the existing read-only connector
client at ~/workspace/custom-connectors/custom.robinhood/bin/client.py,
takes the account's total value and cash, and runs the bankroll
verdict from bankroll.py on those numbers. This is the one place the
toolkit touches the broker, and it only reads: the connector client's
allowlist carries account and portfolio reads, and nothing here can
place, preview, or cancel an order.

Steps:
  1. Call get_accounts and select the one account whose
     agentic_allowed is true. Zero or several matches is a halt:
     the bridge never guesses which account is the agent account.
  2. Call get_portfolio for that account and extract total value
     and cash.
  3. Run bankroll.verdict on the total value.

Net deposits: pass --net-deposits when you know it. When it is absent,
the verdict is still computed, but the P&L-vs-deposits fields are
reported as null and marked unknown. The bridge never invents a
deposits figure. Today's P&L likewise comes from --today-pnl; when
absent it is taken as zero and the output says so.

Fail closed: any failure at any step (connector missing, connector
error, unparseable reply, no agent account, bad numbers) prints a
HALT verdict with the reason and exits 2.

The connector call is one function, call_connector, so the self-test
can stub it and run fully offline.

Usage:
    python3 bridge.py
    python3 bridge.py --net-deposits 40 --today-pnl -1.25
    python3 bridge.py --selftest
"""

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES = ROOT / "rules.json"
CLIENT = (
    Path.home()
    / "workspace"
    / "custom-connectors"
    / "custom.robinhood"
    / "bin"
    / "client.py"
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bankroll


class BridgeError(Exception):
    """Any failure in the bridge. Always means HALT."""


def call_connector(tool_name, arguments):
    """Call one read tool on the Robinhood connector client and return
    the parsed MCP result. Fixed argument list, no shell, and the
    arguments travel in a temp file, never on the command line. This
    is the only function in the toolkit that talks to the broker, and
    the self-test replaces it with canned responses."""
    if not CLIENT.exists():
        raise BridgeError(f"connector client not found: {CLIENT}")
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as handle:
            json.dump(arguments, handle)
            tmp = Path(handle.name)
        proc = subprocess.run(
            [
                sys.executable,
                str(CLIENT),
                "call-tool",
                "--name",
                tool_name,
                "--arguments-file",
                str(tmp),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        raise BridgeError(f"connector call {tool_name} timed out")
    except OSError as exc:
        raise BridgeError(f"connector call {tool_name} could not run: {exc}")
    finally:
        if tmp is not None:
            try:
                tmp.unlink()
            except OSError:
                pass
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise BridgeError(
            f"connector call {tool_name} failed (exit {proc.returncode}): {detail}"
        )
    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise BridgeError(f"connector call {tool_name} returned unparseable output")
    if not isinstance(result, dict):
        raise BridgeError(f"connector call {tool_name} returned a non-object result")
    if result.get("isError"):
        raise BridgeError(f"connector call {tool_name} returned an error result")
    return result


def _extract_data(result, tool_name):
    """Pull the data object out of an MCP tool result, from
    structuredContent when present, else from the text content."""
    structured = result.get("structuredContent")
    if isinstance(structured, dict) and isinstance(structured.get("data"), dict):
        return structured["data"]
    content = result.get("content")
    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                try:
                    parsed = json.loads(item.get("text", ""))
                except (json.JSONDecodeError, TypeError):
                    continue
                if isinstance(parsed, dict) and isinstance(parsed.get("data"), dict):
                    return parsed["data"]
    raise BridgeError(f"connector call {tool_name} carried no data object")


def _money(name, raw):
    if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
        raise BridgeError(f"{name} is not a number: {raw!r}")
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise BridgeError(f"{name} is not a number: {raw!r}")
    if not math.isfinite(value):
        raise BridgeError(f"{name} is not finite: {raw!r}")
    return value


def fetch_account(call):
    """Select the agent account and read its portfolio through the
    given connector call function. Returns (account, total_value,
    cash). Raises BridgeError on any problem."""
    data = _extract_data(call("get_accounts", {}), "get_accounts")
    accounts = data.get("accounts")
    if not isinstance(accounts, list) or not accounts:
        raise BridgeError("get_accounts returned no accounts")
    agent_accounts = [
        a for a in accounts if isinstance(a, dict) and a.get("agentic_allowed") is True
    ]
    if len(agent_accounts) != 1:
        raise BridgeError(
            f"expected exactly one agent account, found {len(agent_accounts)}"
        )
    account = agent_accounts[0]
    number = account.get("account_number")
    if not isinstance(number, str) or not number:
        raise BridgeError("the agent account carries no account number")
    portfolio = _extract_data(
        call("get_portfolio", {"account_number": number}), "get_portfolio"
    )
    total_value = _money("portfolio total value", portfolio.get("total_value"))
    cash = _money("portfolio cash", portfolio.get("cash"))
    return account, total_value, cash


def run(call, today_pnl, net_deposits, rules):
    """Full bridge run against a connector call function. Returns the
    output dict. Raises BridgeError on any failure."""
    account, total_value, cash = fetch_account(call)
    pnl_known = today_pnl is not None
    deposits_known = net_deposits is not None
    try:
        verdict = bankroll.verdict(
            total_value,
            today_pnl if pnl_known else 0.0,
            net_deposits if deposits_known else total_value,
            rules,
        )
    except bankroll.BadInput as exc:
        raise BridgeError(f"bankroll verdict failed: {exc}")
    if not deposits_known:
        verdict["net_deposits_usd"] = None
        verdict["total_pnl_vs_net_deposits_usd"] = None
    number = str(account.get("account_number", ""))
    return {
        "status": verdict["status"],
        "account": {
            "nickname": account.get("nickname"),
            "account_number_last4": number[-4:] if number else None,
        },
        "total_value_usd": round(total_value, 2),
        "cash_usd": round(cash, 2),
        "net_deposits_known": deposits_known,
        "today_pnl_known": pnl_known,
        "bankroll": verdict,
    }


def _canned_accounts():
    return {
        "structuredContent": {
            "data": {
                "accounts": [
                    {
                        "account_number": "111114035",
                        "nickname": None,
                        "agentic_allowed": False,
                        "type": "margin",
                    },
                    {
                        "account_number": "999992512",
                        "nickname": "MCP",
                        "agentic_allowed": True,
                        "type": "limited_margin",
                    },
                ]
            }
        }
    }


def _canned_portfolio():
    return {
        "structuredContent": {
            "data": {
                "total_value": "41.96",
                "cash": "41.96",
                "equity_value": "0",
                "buying_power": {"buying_power": "0.9600"},
            }
        }
    }


def _selftest():
    failures = []

    def check(label, condition):
        print(f"  {'ok' if condition else 'FAIL'}: {label}")
        if not condition:
            failures.append(label)

    def expect_halt(label, fn):
        try:
            fn()
        except BridgeError:
            check(label, True)
        else:
            check(label, False)

    rules = {
        "max_bet_fraction": 0.10,
        "floor_usd": 10.0,
        "daily_loss_cap_usd": 4.0,
        "sweep_stake_usd": 40.0,
        "sweep_target_usd": None,
    }

    def fake_call(name, arguments):
        if name == "get_accounts":
            return _canned_accounts()
        if name == "get_portfolio":
            if arguments.get("account_number") != "999992512":
                raise BridgeError("portfolio asked for the wrong account")
            return _canned_portfolio()
        raise BridgeError(f"unexpected tool {name}")

    out = run(fake_call, None, None, rules)
    check("bridge run succeeds on canned responses", out["status"] == "OK")
    check("the agent account is the one selected", out["account"]["nickname"] == "MCP")
    check("account number is masked to the last four", out["account"]["account_number_last4"] == "2512")
    check("total value extracted as 41.96", out["total_value_usd"] == 41.96)
    check("cash extracted as 41.96", out["cash_usd"] == 41.96)
    check("max bet on 41.96 is 4.19", out["bankroll"]["max_bet_usd"] == 4.19)
    check(
        "net deposits absent: P&L vs deposits marked unknown, not guessed",
        out["net_deposits_known"] is False
        and out["bankroll"]["net_deposits_usd"] is None
        and out["bankroll"]["total_pnl_vs_net_deposits_usd"] is None,
    )
    check("today P&L absent is flagged as unknown", out["today_pnl_known"] is False)

    out = run(fake_call, -1.25, 40.0, rules)
    check(
        "net deposits supplied: P&L vs deposits is 41.96 - 40 = 1.96",
        out["bankroll"]["total_pnl_vs_net_deposits_usd"] == 1.96,
    )
    check("today P&L supplied is flagged as known", out["today_pnl_known"] is True)

    def empty_portfolio_call(name, arguments):
        if name == "get_accounts":
            return _canned_accounts()
        return {"structuredContent": {"data": {"total_value": "0", "cash": "0"}}}

    out = run(empty_portfolio_call, 0.0, 40.0, rules)
    check(
        "an empty agent account halts at the floor",
        out["status"] == "HALT" and out["bankroll"]["floor_halt"] is True,
    )

    def no_agent_call(name, arguments):
        return {
            "structuredContent": {
                "data": {
                    "accounts": [
                        {"account_number": "111114035", "agentic_allowed": False}
                    ]
                }
            }
        }

    expect_halt("no agent account is a halt, never a guess", lambda: run(no_agent_call, 0.0, 40.0, rules))

    def two_agent_call(name, arguments):
        return {
            "structuredContent": {
                "data": {
                    "accounts": [
                        {"account_number": "999992512", "agentic_allowed": True},
                        {"account_number": "888882512", "agentic_allowed": True},
                    ]
                }
            }
        }

    expect_halt("two agent accounts is a halt, never a guess", lambda: run(two_agent_call, 0.0, 40.0, rules))

    def broken_call(name, arguments):
        raise BridgeError("connector is down")

    expect_halt("a connector failure is a halt", lambda: run(broken_call, 0.0, 40.0, rules))

    def shapeless_call(name, arguments):
        return {"content": []}

    expect_halt("a result with no data object is a halt", lambda: run(shapeless_call, 0.0, 40.0, rules))

    text_only = {
        "content": [
            {
                "type": "text",
                "text": json.dumps(
                    {"data": {"accounts": [{"account_number": "999992512", "agentic_allowed": True}]}}
                ),
            }
        ]
    }

    def text_call(name, arguments):
        if name == "get_accounts":
            return text_only
        return _canned_portfolio()

    out = run(text_call, 0.0, 40.0, rules)
    check("text-content results are parsed too", out["total_value_usd"] == 41.96)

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
        raise BridgeError(f"--{name} is not a number: {raw!r}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="WatermelonMowMoney bridge: read the agent account, run the bankroll gate"
    )
    parser.add_argument("--net-deposits", help="total net deposits in USD, if known")
    parser.add_argument("--today-pnl", help="today's realized P&L in USD, if known")
    parser.add_argument("--rules", default=str(DEFAULT_RULES), help="path to rules.json")
    parser.add_argument("--selftest", action="store_true", help="run offline known-answer self-tests")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    try:
        rules = bankroll.load_rules(Path(args.rules))
        result = run(
            call_connector,
            _cli_number("today-pnl", args.today_pnl),
            _cli_number("net-deposits", args.net_deposits),
            rules,
        )
    except (BridgeError, bankroll.BadInput) as exc:
        print(json.dumps({"status": "HALT", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
