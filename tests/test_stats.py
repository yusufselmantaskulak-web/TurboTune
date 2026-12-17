from datetime import datetime

from turbotune.stats import before_after, summary

NOW = datetime(2026, 12, 17, 20, 0).timestamp()
DAY = 86400


def s(game, start, minutes, tuned=0, fps=None, low=None):
    return {
        "game_id": game,
        "name": game.upper(),
        "start": start,
        "end": start + minutes * 60,
        "tuned": tuned,
        "avg_fps": fps,
        "low1_fps": low,
    }


def test_summary_today_week_streak():
    today = datetime(2026, 12, 17, 15, 0).timestamp()
    rows = [
        s("valorant", today, 60),
        s("valorant", today - DAY, 30),
        s("lol", today - 2 * DAY, 30),
        s("lol", today - 10 * DAY, 120),
    ]
    out = summary(rows, NOW)
    assert out["today_sec"] == 3600
    assert out["week_sec"] == 3600 + 1800 + 1800
    assert out["total_sec"] == 3600 + 1800 + 1800 + 7200
    assert out["streak_days"] == 3
    assert len(out["daily"]) == 7
    assert out["daily"][-1] == {"date": "2026-12-17", "seconds": 3600}


def test_summary_per_game_sorted():
    rows = [s("valorant", NOW - 5000, 10), s("lol", NOW - 9000, 60), s("valorant", NOW - 3000, 5)]
    games = summary(rows, NOW)["per_game"]
    assert [g["game_id"] for g in games] == ["lol", "valorant"]
    assert games[1]["sessions"] == 2 and games[1]["seconds"] == 900


def test_before_after_gain():
    rows = [
        s("valorant", 1, 10, tuned=0, fps=200, low=120),
        s("valorant", 2, 10, tuned=0, fps=220, low=140),
        s("valorant", 3, 10, tuned=1, fps=252, low=160),
        s("lol", 4, 10, tuned=1, fps=300, low=200),  # öncesi yok
        s("cs2", 5, 10, tuned=0, fps=None),  # FPS yok
    ]
    out = before_after(rows)
    val = next(r for r in out if r["game_id"] == "valorant")
    assert val["before"] == {"avg": 210.0, "low1": 130.0, "n": 2}
    assert val["after"] == {"avg": 252.0, "low1": 160.0, "n": 1}
    assert val["gain_pct"] == 20.0
    lol = next(r for r in out if r["game_id"] == "lol")
    assert lol["before"] is None and lol["gain_pct"] is None
    assert all(r["game_id"] != "cs2" for r in out)
