# Pension fund AI stock holdings tracker

Daily view of what 24 of the 25 largest U.S. public pension funds hold in 52 publicly traded AI-related stocks, valued at Google Finance prices, with alerts for large one-day drops.

## How it updates

`index.html` reads the published Google Sheet "AI Basket Selloff Tracker (live, internal)" each time the page opens, so no uploads are needed for daily updates. Prices come from GOOGLEFINANCE in the sheet and may be delayed up to 20 minutes.

If the sheet can't be reached, the page shows `data.json`, a saved snapshot, and labels it "Saved snapshot." To refresh that snapshot, run `python3 scripts/update_data.py` from this folder and upload the new `data.json`.

## Files

| File | Purpose |
|---|---|
| `index.html` | The page |
| `data.json` | Saved snapshot used only if the sheet can't be reached |
| `equable.css` | Equable Design System tokens and table styles |
| `equable-logo-lightbg.svg` | Logo |
| `fonts/` | DIN Next LT Pro and IBM Plex Serif |
| `scripts/update_data.py` | Refreshes `data.json` from the published sheet |

## Data and methods

- **Holdings:** each fund's latest disclosure in the Equable Pension AI Exposure workbook (October 23, 2026), mostly as of June 30, 2026. Positions are held constant, so day-to-day changes reflect price moves only.
- **Alerts:** a single stock falling 3% or more since the prior close, or a fund's AI holdings falling 5% in a day or 10% over about five trading days. Thresholds are on the sheet's Alert Settings tab.
- Full methods and caveats are on the sheet's Notes tab.

## Changing the data

Holdings, thresholds and methods are edited in the Google Sheet, not here. The sheet must stay published (File → Share → Publish to web, with automatic republishing on) for the page to update.
