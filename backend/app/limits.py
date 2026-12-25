"""Visitor chat limits. shortcut: counts live in one process and reset on restart;
move them to Valkey before running more than one copy of the app."""
from collections import Counter
from datetime import date

_day = date.min
_counts: Counter = Counter()


def allow(visitor: str, address: str) -> bool:
    global _day
    if date.today() != _day:
        _day = date.today()
        _counts.clear()
    if _counts["v", visitor] >= 5 or _counts["a", address] >= 20 or _counts["all"] >= 500:
        return False
    for key in (("v", visitor), ("a", address), "all"):
        _counts[key] += 1
    return True
