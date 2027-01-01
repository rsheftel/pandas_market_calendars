import pandas as pd

import pandas_market_calendars as mcal


def test_date_range_excludes_weekend_and_morning_pause() -> None:
    cal = mcal.get_calendar("SHFE_CU")
    schedule = cal.schedule("2026-11-23", "2026-11-23", tz=cal.tz)
    day = schedule.iloc[0]
    expected = pd.date_range(day.market_open, day.night_close, freq="5min", inclusive="right")
    for start, end in (
        (day.day_open, day.pause_start),
        (day.pause_end, day.break_start),
        (day.break_end, day.market_close),
    ):
        expected = expected.append(pd.date_range(start, end, freq="5min", inclusive="right"))

    assert len(expected) == 93
    assert mcal.date_range(schedule, "5min").equals(expected)
    assert mcal.date_range(schedule, "5min", session="pre_break").equals(expected[:75])
    assert mcal.date_range(schedule, "5min", session="post_break").equals(expected[75:])


def test_mark_session_futures_pauses() -> None:
    cal = mcal.get_calendar("SHFE_CU")
    schedule = cal.schedule("2026-11-23", "2026-11-23", tz=cal.tz)
    day = schedule.iloc[0]
    boundaries = pd.DatetimeIndex(day.iloc[1:-1])

    assert mcal.mark_session(schedule, boundaries).tolist() == ["rth", "closed", "rth", "break", "rth", "break"]
    assert mcal.mark_session(schedule, boundaries, closed="left").tolist() == [
        "closed",
        "rth",
        "break",
        "rth",
        "break",
        "rth",
    ]


def test_taifex_after_hours_before_holiday() -> None:
    cal = mcal.get_calendar("TAIFEX")
    schedule = cal.schedule("2026-02-23", "2026-02-23", tz=cal.tz)
    holiday = pd.Timestamp("2026-02-12 10:00", tz=cal.tz)

    assert not cal.open_at_time(schedule, holiday)
    assert len(mcal.date_range(schedule, "1h")) == 19
    assert mcal.mark_session(schedule, pd.DatetimeIndex([holiday])).tolist() == ["closed"]


def test_day_only_futures_session() -> None:
    cal = mcal.get_calendar("SHFE_CU")
    schedule = cal.schedule("2026-10-08", "2026-10-08", tz=cal.tz)
    day = schedule.iloc[0]
    assert day.market_open == day.night_close == day.day_open
    bars = mcal.date_range(schedule, "5min")
    assert len(bars) == 45
    assert mcal.mark_session(schedule, bars).eq("rth").all()
