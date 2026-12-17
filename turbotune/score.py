"""Sistem Puanı: ayarlanabilir kontrollerden kaçı iyi durumda (0-100)."""

from .checks.base import Status


def system_score(results):
    good = sum(1 for r in results.values() if r.status == Status.GOOD)
    improve = sum(1 for r in results.values() if r.status == Status.IMPROVE)
    if good + improve == 0:
        return 100
    return round(100 * good / (good + improve))
