# Robinhood prediction market fees

These are verified fee facts from four secondary sources consistently quoting Robinhood's official help center, schedule effective June 1, 2026. They are labeled exactly that way because that is what they are: consistent secondary reporting of the official schedule, not the help center page itself. Verify in the app before relying on them.

## The commission

Robinhood charges a commission on prediction market trades. The formula is:

    commission per contract = k x P x (1 - P)

P is the contract price. k is 0.10 on the standard schedule, or 0.05 with Robinhood Gold. The commission is rounded up to the cent per order, and it is capped at $0.01 per contract. The cap does most of the work: at the standard k, the raw formula passes one cent everywhere between a price of about 0.11 and about 0.89, so across most of the book the commission is simply one cent a contract. With Gold the formula is half as steep and the cap binds only between about 0.28 and about 0.72.

## The exchange fee

On top of the commission, an exchange fee of up to $0.01 per contract applies. The toolkit prices it at the worst case, $0.01, unless told otherwise.

## When fees are charged

Fees are charged on both opening and closing trades. A contract held to settlement has no closing trade, so it pays no closing commission and no closing exchange fee. Worst case, all in, at mid prices: $0.02 per contract per side, $0.04 for a round trip, $0.02 for a contract bought and held to settlement.

## The table

Per-contract commission, standard schedule (k = 0.10), before the exchange fee:

| Price | Formula before the cap | Commission after the cap | Worst case all in, per side |
|-------|------------------------|--------------------------|-----------------------------|
| 0.10  | $0.0090                | $0.0090                  | $0.0190                     |
| 0.25  | $0.0188                | $0.0100                  | $0.0200                     |
| 0.50  | $0.0250                | $0.0100                  | $0.0200                     |
| 0.75  | $0.0188                | $0.0100                  | $0.0200                     |
| 0.90  | $0.0090                | $0.0090                  | $0.0190                     |

Robinhood's own worked example checks the formula: 100 contracts at 0.90 cost $0.90 of commission before the exchange fee, because 0.10 x 0.90 x 0.10 is $0.009 a contract.

## What it means at our size

A $4 bet near 50 cents buys about 8 contracts. Worst case, the entry fees on that bet are about $0.16: eight contracts at $0.02 all in. Held to settlement, that is the whole fee cost. Sold before settlement, the exit costs about the same again. Fees at this size are real but small. They are not the reason a bet loses. They are a reason the EV worksheet counts them on every bet, at the worst case, before the bet is allowed through the door.

One simplification to know about: the real schedule rounds the commission up to the cent per order. scripts/fees.py works per contract and does not model that rounding, so on a tiny order it can understate the commission by under a cent. The worst case exchange fee assumption covers the difference.
