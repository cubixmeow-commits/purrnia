# Earnings: the watch system

This folder is the working home of Test 5, earnings drift, and the stock betting lane generally: companies with earnings reports coming up that we might take a position on, the record of what they actually reported, and the decision each report produced. It exists so no earnings bet is ever placed from memory, a headline, or a feeling. If it is not on a card here, it does not get traded.

## The qualification rule (from the strategy test plan)

A report qualifies for an entry only when all three are true, from the company's own release:

1. Earnings per share beat the consensus estimate.
2. Revenue beat the consensus estimate.
3. Guidance was raised or reaffirmed. A cut, a withdrawal, or silence where guidance was expected disqualifies.

Trading the announcement itself is never part of the system: no entries before the print, no entries in the first reaction, and no options. The entry is the first regular-session price observable the next morning, a fixed $10 notional, and the exit is exactly 20 trading days later. No discretion at either end.

## The workflow

1. **Calendar.** Upcoming reports for watchlist names are listed in CALENDAR.md, soonest first, with the report date and whether it lands before the open or after the close.
2. **Card.** Each report gets one card file, named `YYYY-MM-DD-ticker.md`, copied from TEMPLATE.md, created before the print whenever practical.
3. **Expectations before the print.** The card records the consensus EPS and revenue estimates and the source they came from, before the numbers are out. An estimate recorded after the print is labeled as such; it never pretends to be a prior.
4. **The print check.** After the release, the card is filled with the actuals and the guidance language, quoted or closely paraphrased from the company's release, and the verdict is written: qualifies, or does not, and which leg decided it.
5. **Entry.** A qualifying report with the live sleeve free becomes a live position through the gated connector flow: bankroll check, journal record, order review, proposal, the author's tap, verified fill. Otherwise the entry is paper, at the same price and on the same card. The journal entry and the card cross-reference each other.
6. **Exit.** Exactly 20 trading days after entry, at the observed price, live or paper as the entry was. The card records the exit, the result, and the index's move over the same window, because beating the stock's own entry price is not the test; beating simply owning the index is.
7. **Review.** Completed cards stay in this folder as the track record. The paper record needs 20 completed trades before any statistical read, and the read is taken from these cards and the journal together.

## Statuses

Each card carries one status: `watching` (report ahead), `printed` (numbers in, verdict pending or written), `entered` (position on, live or paper), `closed` (exit recorded), `passed` (did not qualify, or qualified but not taken, with the reason). The reason for a pass is recorded with the same care as a trade; the passes are half the evidence that the rule has teeth.

## The watchlist

WATCHLIST.md holds the standing names: the Fed watch trio plus the major index heavyweights, large and liquid only. Names join or leave the watchlist by an author decision recorded there, never by drift.
