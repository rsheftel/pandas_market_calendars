"""
This tests the Korea Exchange calendar from the exchange_calendars package that is brought in via the mirror
"""

import pandas as pd
import pytest
from pandas.testing import assert_index_equal

import pandas_market_calendars as mcal


# XKRX had a lunch break until 2000
with pytest.warns(UserWarning, match="are discontinued"):
    xkrx_cal = mcal.get_calendar("XKRX")


def test_constitution_day_closed_from_2026():
    # the 2026, 2027 and 2028 closures are listed by KRX:
    # https://global.krx.co.kr/contents/GLB/05/0501/0501110000/GLB0501110000.jsp
    actual = xkrx_cal.valid_days("2026-07-16", "2026-07-21", tz=None)
    assert_index_equal(actual, pd.DatetimeIndex(["2026-07-16", "2026-07-20", "2026-07-21"]))

    actual = xkrx_cal.valid_days("2028-07-14", "2028-07-19", tz=None)
    assert_index_equal(actual, pd.DatetimeIndex(["2028-07-14", "2028-07-18", "2028-07-19"]))

    # July 17 is a Saturday in 2027, the Monday is a substitute holiday
    actual = xkrx_cal.valid_days("2027-07-15", "2027-07-20", tz=None)
    assert_index_equal(actual, pd.DatetimeIndex(["2027-07-15", "2027-07-16", "2027-07-20"]))

    # July 17 is a Sunday in 2033
    actual = xkrx_cal.valid_days("2033-07-14", "2033-07-19", tz=None)
    assert_index_equal(actual, pd.DatetimeIndex(["2033-07-14", "2033-07-15", "2033-07-19"]))


def test_constitution_day_before_2026():
    valid_days = xkrx_cal.valid_days("2000-01-01", "2025-12-31", tz=None)

    # closed until 2007, open on every weekday July 17 from 2008 to 2025
    actual = valid_days[(valid_days.month == 7) & (valid_days.day == 17)].year.tolist()
    assert actual == [2008, 2009, 2012, 2013, 2014, 2015, 2017, 2018, 2019, 2020, 2023, 2024, 2025]


def test_late_sessions():
    # one hour late on the first trading day of the year, with the regular close
    schedule = xkrx_cal.schedule("2025-12-29", "2026-01-05", tz=xkrx_cal.tz)
    assert schedule["market_open"].dt.strftime("%Y-%m-%d %H:%M").tolist() == [
        "2025-12-29 09:00",
        "2025-12-30 09:00",
        "2026-01-02 10:00",
        "2026-01-05 09:00",
    ]
    assert (schedule["market_close"].dt.strftime("%H:%M") == "15:30").all()

    # one hour late from open to close on the day of the college entrance exam
    schedule = xkrx_cal.schedule("2026-11-18", "2026-11-20", tz=xkrx_cal.tz)
    assert schedule["market_open"].dt.strftime("%H:%M").tolist() == ["09:00", "10:00", "09:00"]
    assert schedule["market_close"].dt.strftime("%H:%M").tolist() == ["15:30", "16:30", "15:30"]

    # the regular close was 15:00 until 2016-07-29
    schedule = xkrx_cal.schedule("2015-11-12", "2015-11-12", tz=xkrx_cal.tz)
    assert schedule["market_open"].dt.strftime("%H:%M").tolist() == ["10:00"]
    assert schedule["market_close"].dt.strftime("%H:%M").tolist() == ["16:00"]
