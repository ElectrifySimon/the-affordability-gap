# The affordability gap

![The affordability gap](assets/preview.png)

A four page data story about what a subsidised electricity tariff does to the household it is meant to protect.

## Pages

- `/` The argument. Egypt's taper, Nigeria's unpaid gap, Pakistan's surcharge, India's cash transfer.
- `/insights/` The three moves that separate affordability from cost recovery.
- `/dashboard/` Four countries, four KPIs, one table with a source per cell.
- `/references/` Every figure, its publisher, its document and its date.

## Data

`data/ledger.csv` carries one row per figure: publisher, document, date, URL, whether the value was quoted or computed, and the arithmetic where it was computed. The build refuses a figure that is not in the ledger.

Two rows are computed from the published Egyptian tariff schedule: the subsidy a household receives is consumption multiplied by one minus the share it pays, and the 5.5 ratio is the quotient of the 50 kWh and 500 kWh cases. Both are marked `computed` and the formula is in the note column.

## Run it

```
python3 build.py
python3 -m http.server 8123
```

`build.py` clones the shell from the data story template, fills four pages from the ledger and draws the figures as inline SVG. No runtime dependencies, no external fonts, no CDN.

## Checks

The build is gated by `mission.py`, which signs nine phases in order and refuses a phase whose gates fail or whose artifact changed after sign-off:

```
python3 ~/.hermes/skills/productivity/datastory/scripts/mission.py status
python3 ~/.hermes/skills/productivity/datastory/scripts/mission.py guard --base http://127.0.0.1:8123
```

Argument, storyline, ledger, shell, charts, prose, design and fit each have an exit code. `mission.json` records what passed and when.

## Limits

The 5.5 ratio is arithmetic on a published schedule, not a household survey. Egypt publishes the share of cost paid by band; it does not publish the number of households in each band, so the aggregate cost of the taper per band cannot be computed from public data. Nigeria, Pakistan and India are cited at the national aggregate only.

## Licence

The code in this repository is MIT licensed; see LICENSE. Third-party data republished here remains subject to the terms of its original publisher, and those terms, not the MIT licence, govern its reuse.
