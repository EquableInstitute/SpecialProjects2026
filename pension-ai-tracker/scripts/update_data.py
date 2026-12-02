"""Refresh data.json (the page's saved snapshot) from the published Google Sheet.

The page reads the published sheet directly each time it opens, so this script
is only needed to refresh the backup copy the page falls back to if the sheet
can't be reached. Run from the pension-ai-tracker folder:

    python3 scripts/update_data.py

Requires Python 3.9+ and no extra packages.
"""
import csv
import datetime
import io
import json
import pathlib
import urllib.request
from zoneinfo import ZoneInfo

# "Publish to web" link of the Google Sheet "AI Basket Selloff Tracker (live, internal)"
SHEET_PUB = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vR3eEB2QA5Ez-KCm-RBN-dHGjO4LGt3o2Xuk-D7bDe6hn1aEzZI0uYyCWxsNc2BeiPDSLcQyMtyYCET/pub"
)
# Tab IDs (gid) in the sheet
GID = {"values": 0, "settings": 1, "prices": 2, "holdings": 3, "history": 10, "spread": 12}
OUT = pathlib.Path(__file__).resolve().parent.parent / "data.json"


def get_csv(gid):
    url = f"{SHEET_PUB}?gid={gid}&single=true&output=csv"
    with urllib.request.urlopen(url, timeout=60) as r:
        text = r.read().decode("utf-8")
    if text.lstrip().startswith("<"):
        raise RuntimeError(f"Tab {gid} did not return CSV; is the sheet still published?")
    return list(csv.reader(io.StringIO(text)))


def cell(row, i):
    return row[i] if i < len(row) else ""


def is_date(s):
    try:
        datetime.datetime.strptime(s.strip(), "%m/%d/%Y")
        return True
    except ValueError:
        return False


def main():
    fv, st, pr, ho, hi, sp = (get_csv(GID[k]) for k in ("values", "settings", "prices", "holdings", "history", "spread"))
    prices = pr[4:56]
    holdings = ho[4:28]
    values = fv[4:28]
    history = [r for r in hi[4:] if r and is_date(cell(r, 0))]
    if len(prices) != 52 or len(holdings) != 24 or len(history) < 100:
        raise RuntimeError("Unexpected sheet layout; data.json was not changed.")

    now = datetime.datetime.now(ZoneInfo("America/New_York"))
    hour = now.strftime("%I:%M").lstrip("0") + (" a.m." if now.hour < 12 else " p.m.")
    label = f"{now.strftime('%B')} {now.day}, {now.year}, {hour} ET"

    data = {
        "updated": label,
        "snapshot": label,
        "thresholds": [cell(st[4], 1), cell(st[5], 1), cell(st[6], 1)],
        "prices": [[cell(r, i) for i in (0, 1, 2, 3, 4, 5, 7, 12)] for r in prices],
        "funds": [
            [cell(r, 0), cell(r, 1), cell(r, 2), cell(values[i], 10), [cell(r, j) for j in range(4, 56)],
             [cell(values[i], 13), cell(values[i], 14), cell(values[i], 15)]]
            for i, r in enumerate(holdings)
        ],
        "history": {"dates": [r[0] for r in history], "values": [[cell(r, j) for j in range(1, 25)] for r in history]},
        "spread": [[cell(r, j) for j in range(8)] for r in sp[4:] if cell(r, 0).strip()[:4].isdigit()],
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")))
    print(f"Wrote {OUT} ({label}, {len(history)} trading days)")


if __name__ == "__main__":
    main()
