"""ADR-480 §2.4 estimand scope: count roster and class decisions that rest on later fund reports.

Reads committed membership, class links and ADR-474 June marks only. Usage, from backend/:
uv run python ../docs/evidence/ADR-480/later_corroboration.py ..
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path


def main(repo: Path) -> None:
    sys.path.insert(0, str(repo / "backend"))
    from app.research.cross_sectional import adr480_once as once
    from app.research.cross_sectional.adr454_classes import class_keys, load_class_links
    from app.research.cross_sectional.adr480_tables import (
        read_june_families,
        read_membership,
    )

    membership = read_membership(repo / once.MEMBERSHIP)
    keys = class_keys(membership, load_class_links(repo / once.CLASS_LINKS))
    families = read_june_families([repo / p for p in once.MARKS])
    print(
        "June marks by family count:", dict(sorted(Counter(families.values()).items()))
    )
    total: Counter[str] = Counter()
    for year in sorted(y for y in membership if 2011 <= y <= 2025):
        june = f"{year}-06"
        by_issuer: dict[str, list[str]] = defaultdict(list)
        for ticker, cik in membership[year]:
            by_issuer[cik or ticker].append(keys.key(year, ticker) if cik else ticker)
        counts: Counter[str] = Counter(issuers=len(by_issuer))
        for classes in by_issuer.values():
            marks = [families.get((k, june)) for k in classes]
            admitted = [m for m in marks if m is not None]
            if not admitted:
                counts["excluded_no_mark"] += 1
                print("  excluded", year, classes)
                continue
            if len(classes) > 1:
                if len(admitted) < len(classes):
                    counts["sibling_only_one_admitted"] += 1
                    print(
                        "  one admitted", year, list(zip(classes, marks, strict=True))
                    )
                elif len(set(admitted)) > 1:
                    counts["count_picks_class"] += 1
                    chosen = classes[admitted.index(max(admitted))]
                    agree = (
                        "same as alphabetical" if chosen == min(classes) else "DIFFERS"
                    )
                    print(
                        "  count picks",
                        year,
                        list(zip(classes, admitted, strict=True)),
                        agree,
                    )
                else:
                    counts["tie_alphabetical"] += 1
            if max(admitted) == 2:
                counts["kept_class_has_two_families"] += 1
        total.update(counts)
        print(year, dict(sorted(counts.items())))
    print("total", dict(sorted(total.items())))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
