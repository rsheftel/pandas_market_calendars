import pandas as pd
import pytest

import pandas_market_calendars as mcal
from pandas_market_calendars.calendars.lme import LMEExchangeCalendar


# Weekday closures marked "LME closed" in the LME trading calendar 2025-2035.
CLOSED = {
    2026: ["01-01", "04-03", "04-06", "05-04", "05-25", "08-31", "12-25", "12-28"],
    2027: ["01-01", "03-26", "03-29", "05-03", "05-31", "08-30", "12-27", "12-28"],
}


@pytest.mark.parametrize("name", ["LME", "XLME"])
def test_names(name):
    calendar = mcal.get_calendar(name)
    assert isinstance(calendar, LMEExchangeCalendar)
    assert calendar.name == "LME"
    assert calendar.full_name == "London Metal Exchange"
    assert str(calendar.tz) == "Europe/London"


@pytest.mark.parametrize("year", CLOSED)
def test_closures_match_the_official_calendar(year):
    days = mcal.get_calendar("LME").valid_days(f"{year}-01-01", f"{year}-12-31", tz=None)
    closed = pd.bdate_range(f"{year}-01-01", f"{year}-12-31").difference(days)
    assert [day.strftime("%m-%d") for day in closed] == CLOSED[year]


def test_us_holidays_are_trading_days():
    # Thanksgiving and Independence Day are not USD prompt dates, but the market trades.
    days = mcal.get_calendar("LME").valid_days("2025-01-01", "2025-12-31", tz=None)
    assert pd.Timestamp("2025-07-04") in days
    assert pd.Timestamp("2025-11-27") in days


def test_session_follows_london_time():
    schedule = mcal.get_calendar("LME").schedule("2027-03-25", "2027-03-30", tz="Europe/London")
    assert [str(value) for value in schedule.index.date] == ["2027-03-25", "2027-03-30"]
    assert [value.strftime("%H:%M") for value in schedule.iloc[0]] == ["01:00", "19:00"]
    # Clocks change on 28 March 2027: the local session is the same, one hour earlier in UTC.
    utc = mcal.get_calendar("LME").schedule("2027-03-25", "2027-03-30")
    assert list(utc["market_open"].dt.hour) == [1, 0]


def test_no_early_close_before_christmas_and_new_year():
    schedule = mcal.get_calendar("LME").schedule("2026-12-24", "2026-12-31", tz="Europe/London")
    assert set(schedule["market_close"].dt.strftime("%H:%M")) == {"19:00"}
    assert "2026-12-28" not in [str(value) for value in schedule.index.date]
