"""Independent rule-based XNYS session reconstruction (NYSE Rule 7.2 holiday rules + known
full-day exceptional closures), compared label by label to a supplied sessions.csv."""

import sys
from datetime import date, timedelta
from dateutil.easter import easter


def nth_weekday(y, m, wd, n):
    d = date(y, m, 1)
    d += timedelta(days=(wd - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def last_weekday(y, m, wd):
    d = date(y, m + 1, 1) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - wd) % 7)


def observed(d, saturday_back=True):
    if d.weekday() == 5:
        return d - timedelta(days=1) if saturday_back else None
    if d.weekday() == 6:
        return d + timedelta(days=1)
    return d


def holidays(y):
    h = {
        observed(date(y, 1, 1), saturday_back=False),
        nth_weekday(y, 1, 0, 3),
        nth_weekday(y, 2, 0, 3),
        easter(y) - timedelta(days=2),
        last_weekday(y, 5, 0),
        observed(date(y, 7, 4)),
        nth_weekday(y, 9, 0, 1),
        nth_weekday(y, 11, 3, 4),
        observed(date(y, 12, 25)),
    }
    if y >= 2022:
        h.add(observed(date(y, 6, 19)))
    h.discard(None)
    return h


SPECIAL = {date(2012, 10, 29), date(2012, 10, 30), date(2018, 12, 5), date(2025, 1, 9)}
start, end = date(2011, 6, 1), date(2026, 6, 30)
closed = set(SPECIAL)
for y in range(start.year, end.year + 1):
    closed |= holidays(y)
mine = []
d = start
while d <= end:
    if d.weekday() < 5 and d not in closed:
        mine.append(d.isoformat())
    d += timedelta(days=1)
lines = open(sys.argv[1]).read().split("\n")
assert lines[0] == "session_date" and lines[-1] == ""
theirs = lines[1:-1]
print("mine", len(mine), "theirs", len(theirs))
print("only mine:", sorted(set(mine) - set(theirs)))
print("only theirs:", sorted(set(theirs) - set(mine)))
print("identical order:", mine == theirs)
for y in (2011, 2012):
    print(
        y,
        "full-year count by rule:",
        sum(
            1
            for x in range(365 + (y % 4 == 0))
            if (date(y, 1, 1) + timedelta(days=x)).weekday() < 5
            and (date(y, 1, 1) + timedelta(days=x)) not in closed
        ),
    )
