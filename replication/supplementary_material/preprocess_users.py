"""Stream Users.xml to id,creation_date for real accounts only.

Reputation, last access, display name, and profile text are not written.
Ids at or below zero are collective or system accounts and are dropped.
"""
import re
from pathlib import Path

SRC = Path(__file__).with_name("Users.xml")
DST = Path(__file__).with_name("users_creation.csv")
SUMMARY = Path(__file__).with_name("users_creation_summary.txt")
ROW = re.compile(
    r'\s*<row Id="(-?\d+)" Reputation="[^"]*" CreationDate="([^"]+)"'
)

kept = 0
skipped_nonpositive = 0
skipped_bad = 0
min_date = None
max_date = None
by_year = {}

with SRC.open("r", encoding="utf-8", errors="replace", newline="") as src, DST.open(
    "w", encoding="utf-8", newline=""
) as dst:
    dst.write("user_id,creation_date\n")
    for line in src:
        match = ROW.match(line)
        if not match:
            if line.lstrip().startswith("<row "):
                skipped_bad += 1
            continue
        user_id = int(match.group(1))
        if user_id <= 0:
            skipped_nonpositive += 1
            continue
        created = match.group(2)
        dst.write(f"{user_id},{created}\n")
        kept += 1
        if min_date is None or created < min_date:
            min_date = created
        if max_date is None or created > max_date:
            max_date = created
        year = created[:4]
        by_year[year] = by_year.get(year, 0) + 1
        if kept % 2000000 == 0:
            print(f"kept {kept}", flush=True)

lines = [
    f"kept {kept}",
    f"skipped_nonpositive {skipped_nonpositive}",
    f"skipped_bad_row {skipped_bad}",
    f"min_creation {min_date}",
    f"max_creation {max_date}",
]
for year in sorted(by_year):
    lines.append(f"year {year} {by_year[year]}")
SUMMARY.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
print("wrote", DST)
