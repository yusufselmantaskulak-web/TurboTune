"""Oturumlardan oyun süresi ve önce/sonra istatistikleri."""

from datetime import datetime, timedelta

WEEK = 7 * 86400


def _day(ts):
    return datetime.fromtimestamp(ts).date()


def _length(s):
    return max(0.0, (s["end"] or s["start"]) - s["start"])


def summary(sessions, now):
    today = _day(now)
    per_day = {}
    games = {}
    for s in sessions:
        length = _length(s)
        per_day[_day(s["start"])] = per_day.get(_day(s["start"]), 0) + length
        g = games.setdefault(s["game_id"], {"game_id": s["game_id"], "name": s["name"], "seconds": 0, "sessions": 0, "last": 0})
        g["seconds"] += length
        g["sessions"] += 1
        g["last"] = max(g["last"], s["end"] or s["start"])

    streak = 0
    day = today if per_day.get(today) else today - timedelta(days=1)
    while per_day.get(day):
        streak += 1
        day -= timedelta(days=1)

    daily = []
    for back in range(6, -1, -1):
        d = today - timedelta(days=back)
        daily.append({"date": d.isoformat(), "seconds": int(per_day.get(d, 0))})

    return {
        "today_sec": int(per_day.get(today, 0)),
        "week_sec": int(sum(_length(s) for s in sessions if s["start"] >= now - WEEK)),
        "total_sec": int(sum(_length(s) for s in sessions)),
        "streak_days": streak,
        "per_game": sorted(games.values(), key=lambda g: -g["seconds"]),
        "daily": daily,
    }


def _group(rows):
    if not rows:
        return None
    return {
        "avg": round(sum(r["avg_fps"] for r in rows) / len(rows), 1),
        "low1": round(sum(r["low1_fps"] or 0 for r in rows) / len(rows), 1),
        "n": len(rows),
    }


def before_after(sessions):
    by_game = {}
    for s in sessions:
        if s.get("avg_fps"):
            by_game.setdefault(s["game_id"], []).append(s)
    out = []
    for game_id, rows in by_game.items():
        before = _group([r for r in rows if not r["tuned"]])
        after = _group([r for r in rows if r["tuned"]])
        gain = None
        if before and after and before["avg"]:
            gain = round((after["avg"] - before["avg"]) / before["avg"] * 100, 1)
        out.append({"game_id": game_id, "name": rows[-1]["name"], "before": before, "after": after, "gain_pct": gain})
    return out
