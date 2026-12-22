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
