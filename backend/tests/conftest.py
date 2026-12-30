import os
from collections.abc import Hashable, Mapping

import pytest
from hypothesis import settings

# ADR-427: wall-clock is pytest-timeout's job (pytest.ini); a per-example deadline only made
# numerical properties fail under load. Loaded here so every @settings(...) inherits it.
settings.register_profile("quantforge", deadline=None)
settings.load_profile("quantforge")


def long_first[T: Hashable](
    items: list[T], units: Mapping[tuple[T, ...], float], workers: int
) -> list[T]:
    """Deal the long units out to the front of the shares that pytest-xdist gives its workers.

    Otherwise a long test can start last, and every other worker waits for it.
    """
    if workers < 2:
        return items
    ranked = sorted(units, key=lambda unit: -units[unit])
    dealt = [[item for unit in ranked[w::workers] for item in unit] for w in range(workers)]
    moved = {item for front in dealt for item in front}
    others = iter([item for item in items if item not in moved])
    order: list[T] = []
    for worker, front in enumerate(dealt):
        size = (len(items) - len(order)) // (workers - worker)
        if len(front) > size:
            return items
        order += front + [next(others) for _ in range(size - len(front))]
    return order


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    units: dict[Hashable, tuple[float, list[pytest.Item]]] = {}
    for item in items:
        mark = item.get_closest_marker("long")
        if mark is not None:
            key = mark.kwargs.get("shared", item.nodeid)
            units.setdefault(key, (float(mark.args[0]), []))[1].append(item)
    workers = int(os.environ.get("PYTEST_XDIST_WORKER_COUNT", "0"))
    items[:] = long_first(items, {tuple(own): seconds for seconds, own in units.values()}, workers)
