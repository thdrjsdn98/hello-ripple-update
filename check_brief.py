# Usage: python3 check_brief.py brief.json   Same limits as goodBrief in index.html; the app silently ignores a file that breaks them
import datetime as dt
import json
import re
import sys

KST = dt.timezone(dt.timedelta(hours=9))
wrong = []


def check(ok, message):
    if not ok:
        wrong.append(message)


def text(value, longest, name, shortest=1):
    check(isinstance(value, str) and shortest <= len(value) <= longest, f"{name}: text of {shortest} to {longest} characters expected")


brief = json.load(open(sys.argv[1], encoding="utf-8"))
now = dt.datetime.now(KST)
check(set(brief) == {"at", "sum", "dates", "parts"}, "keys must be at, sum, dates, parts")
# at format: 2026-12-27T13:00:00+09:00. A time in the future would block later updates
try:
    at = dt.datetime.strptime(brief["at"], "%Y-%m-%dT%H:%M:%S+09:00").replace(tzinfo=KST)
    check(dt.timedelta(0) <= now - at < dt.timedelta(hours=12), "at must be within the last 12 hours and not in the future")
except ValueError:
    wrong.append("at must look like 2026-12-27T13:00:00+09:00")
text(brief["sum"], 200, "sum")
coming = 0
check(len(brief["dates"]) <= 30, "at most 30 dates")
for row in brief["dates"]:
    # side: up = good outcome likelier, down = bad outcome likelier, even = neither. Pages before 27 ignore it
    check(len(row) in (4, 5), f"date row needs 4 or 5 values: {row}")
    if len(row) == 5:
        check(isinstance(row[4], list) and len(row[4]) == 3 and row[4][0] in ("up", "down", "even"), f"fifth value must be [up, down or even, words, reason]: {row}")
        text(row[4][1], 16, f"forecast of {row[0]}")
        text(row[4][2], 60, f"reason of the forecast of {row[0]}")
    day = dt.date.fromisoformat(row[0])
    coming += day >= now.date()
    check(re.fullmatch(r"([01]\d:[0-5]\d|2[0-3]:[0-5]\d)?", row[1]), f"time must be HH:MM or empty: {row}")
    text(row[2], 30, f"title of {row[0]}")
    text(row[3], 80, f"reason of {row[0]}", 0)
check(coming >= 3, "at least 3 dates must still be ahead")
check(1 <= len(brief["parts"]) <= 10, "1 to 10 parts")
for row in brief["parts"]:
    check(len(row) == 3, f"part needs 3 values: {row[0]}")
    text(row[0], 20, "part title")
    text(row[1], 400, f"text of {row[0]}")
    text(row[2], 100, f"sources of {row[0]}")
everything = json.dumps(brief, ensure_ascii=False)
check(not re.search(r"[<>]|https?://|\S+@\S+\.\S+", everything), "no tags, links or email addresses")
if wrong:
    sys.exit("stopped:\n" + "\n".join(wrong))
print(f"ok: {brief['at']}, {coming} dates ahead, {len(brief['parts'])} parts")
