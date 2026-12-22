"""Invented annual-June account composition only; target3cef02d86, no study/calibration."""

import importlib.util
import json

from app.data.total_returns import Step
from app.research.cross_sectional import adr480_runner as runner
from app.research.cross_sectional.adr480_inputs import (
    carried_shares,
    total_return_panel,
)

spec = importlib.util.spec_from_file_location(
    "synthetic480", "backend/tests/unit/test_adr480_runner.py"
)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
i = m._inputs(years=5, alpha=0.0, n=10)
first, last = 2011 * 12 + 5, 2016 * 12 + 5
steps = {}
for n in range(10):
    s = f"S{n:02d}"
    path = []
    for k in range(first, last):
        a, b = m._month(k), m._month(k + 1)
        if s == "S09" and a == "2013-06":
            path.append(
                Step(s, a, b, 1, None, 1.0, 0.0, 0.0, True, ("ending unpriced",))
            )
            break
        r = 0.1 if s == "S08" and b == "2013-07" else 0.0
        path.append(Step(s, a, b, 1, r, 1.0, 0.0, 0.0, False, ()))
    steps[s] = path
i.panel = total_return_panel(steps, i.calendar.sessions)
fs = runner.formation_dates_for(i.calendar)
for f in fs:
    if f.year > 2013:
        i.members_by_formation[f] = [
            x for x in i.members_by_formation[f] if x.symbol != "S09"
        ]
book, bench, held, _ = runner._schedules(i, fs)
b = runner._leg(i, book, fs[-1], 0.001)
e = runner._leg(i, bench, fs[-1], 0.001)
june = next(t for t in b.index if t.strftime("%Y-%m") == "2013-06")
july = next(t for t in b.index if t.strftime("%Y-%m") == "2013-07")
assert dict(book)[june] == ["S08"]
assert abs(b[june] + 0.001) < 1e-14
assert abs(b[july] - 0.1) < 1e-14
assert abs(e[june] + 0.0002) < 1e-14
assert abs(e[july] - 0.1 / 9) < 1e-14
assert all(x == 0.0 for x in carried_shares(i.panel, book).values())
assert all(x == 0.0 for x in carried_shares(i.panel, bench).values())
out = {
    "scope": "invented annual June schedule/account composition; no calibration or study",
    "current_revision": "3cef02d86",
    "book_prior_formation": dict(book)[next(f for f in fs if f.year == 2012)],
    "book_June2013_target": dict(book)[june],
    "book_June2013_net": float(b[june]),
    "book_July2013_net": float(b[july]),
    "benchmark_June2013_net": float(e[june]),
    "benchmark_July2013_net": float(e[july]),
    "book_carried": carried_shares(i.panel, book),
    "benchmark_carried": carried_shares(i.panel, bench),
}
print(json.dumps(out, indent=2))
