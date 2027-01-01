from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from pandas_market_calendars import calendar_registry


@pytest.mark.parametrize(
    ("name", "date", "next_day", "first_hour", "utc_hour"),
    [
        ("Africa/Cairo", "2024-04-26", "2024-04-29", 1, 22),
        ("Asia/Amman", "2021-10-29", "2021-11-01", 0, 22),
    ],
)
@pytest.mark.parametrize("aware", [False, True])
def test_valid_days_across_midnight_transition(name, date, next_day, first_hour, utc_hour, aware):
    calendar = calendar_registry.get_calendar("SSE")
    tz = ZoneInfo(name) if aware else name
    start = pd.Timestamp(f"{date} 10:00", tz=tz) if aware else date
    end = pd.Timestamp(f"{next_day} 10:00", tz=tz) if aware else next_day

    days = calendar.valid_days(start, end, tz=tz)

    assert list(days.strftime("%Y-%m-%d")) == [date, next_day]
    assert list(days.hour) == [first_hour, 0]
    assert days[0].tz_convert("UTC").hour == utc_hour
    assert calendar.valid_days(end, start, tz=tz).empty


def test_valid_days_keep_sessions_after_a_skipped_weekend_midnight():
    calendar = calendar_registry.get_calendar("BMF")
    days = calendar.valid_days("2018-11-04", "2018-11-05", tz="America/Sao_Paulo")
    assert list(days.strftime("%Y-%m-%d")) == ["2018-11-05"]


def test_valid_days_handle_aware_extra_session_at_midnight_transition(monkeypatch):
    calendar = calendar_registry.get_calendar("BMF")
    tz = "America/Sao_Paulo"
    extra = pd.Timestamp("2018-11-04 12:00", tz=tz)
    monkeypatch.setattr(type(calendar), "adhoc_sessions", property(lambda self: [extra]))

    days = calendar.valid_days("2018-11-02", "2018-11-04", tz=tz)

    assert days[-1] == pd.Timestamp("2018-11-04 01:00", tz=tz)
    assert not calendar.valid_days("2018-11-05", "2018-11-04", tz=tz).size


def test_valid_days_preserve_frequency_and_reject_conflicting_time_zones():
    calendar = calendar_registry.get_calendar("SSE")
    assert calendar.valid_days("2024-04-25", "2024-04-29").freq == calendar.holidays()
    start = pd.Timestamp("2024-04-26 10:00", tz="Africa/Cairo")
    end = pd.Timestamp("2024-04-29 10:00", tz="UTC")
    with pytest.raises(ValueError):
        calendar.valid_days(pd.NaT, "2024-04-29", tz="Africa/Cairo")
    with pytest.raises(TypeError):
        calendar.valid_days(start, end, tz="Africa/Cairo")


def test_valid_days_do_not_roll_a_skipped_date_into_saturday():
    calendar = calendar_registry.get_calendar("SSE")
    with pytest.raises(ValueError, match="does not exist"):
        calendar.valid_days("2011-12-29", "2012-01-03", tz="Pacific/Apia")


def test_valid_days_do_not_move_an_extra_session_to_another_date(monkeypatch):
    calendar = calendar_registry.get_calendar("SSE")
    extra = pd.Timestamp("1993-08-21")
    monkeypatch.setattr(type(calendar), "adhoc_sessions", property(lambda self: [extra]))
    with pytest.raises(ValueError, match="does not exist"):
        calendar.valid_days(extra, extra, tz="Pacific/Kwajalein")
