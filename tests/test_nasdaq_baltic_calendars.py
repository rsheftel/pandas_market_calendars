"""
This tests the Nasdaq Baltic calendars from the exchange_calendars package that are brought in via the mirror
"""

import pandas as pd
from pandas.testing import assert_index_equal

import pandas_market_calendars as mcal


# trading holidays listed by the exchange:
# https://nasdaqbaltic.com/statistics/en/calendar?filter=1&category=3&from=2006-01-01&to=2026-12-31


def test_christmas_day_closed():
    for name in ["XLIT", "XRIS", "XTAL"]:
        cal = mcal.get_calendar(name)

        actual = cal.valid_days("2026-12-21", "2026-12-31", tz=None)
        expected = pd.DatetimeIndex(
            ["2026-12-21", "2026-12-22", "2026-12-23", "2026-12-28", "2026-12-29", "2026-12-30"]
        )
        assert_index_equal(actual, expected)

        valid_days = cal.valid_days("2006-01-01", "2026-12-31", tz=None)
        assert not ((valid_days.month == 12) & (valid_days.day == 25)).any()


def test_riga_other_holidays_closed():
    cal = mcal.get_calendar("XRIS")
    holidays = [
        "2006-11-28",
        "2006-11-29",
        "2007-04-30",
        "2008-05-02",
        "2008-11-17",
        "2009-01-02",
        "2009-06-22",
        "2010-05-03",
        "2010-06-25",
        "2010-11-19",
        "2012-04-30",
        "2013-12-23",
        "2013-12-30",
        "2014-05-02",
        "2014-11-17",
        "2015-01-02",
        "2015-06-22",
        "2017-05-05",
        "2018-04-30",
        "2018-07-09",
        "2018-09-24",
        "2020-06-22",
        "2021-05-03",
        "2021-06-25",
        "2021-11-19",
        "2026-01-02",
        "2026-06-22",
    ]
    assert not cal.valid_days("2006-01-01", "2026-12-31", tz=None).isin(pd.DatetimeIndex(holidays)).any()

    # the days next to a long weekend stay open
    actual = cal.valid_days("2025-12-30", "2026-01-06", tz=None)
    assert_index_equal(actual, pd.DatetimeIndex(["2025-12-30", "2026-01-05", "2026-01-06"]))


def test_vilnius_other_holidays_closed():
    cal = mcal.get_calendar("XLIT")
    holidays = [
        "2006-01-02",
        "2006-02-17",
        "2006-03-13",
        "2006-04-18",
        "2006-05-08",
        "2006-06-26",
        "2006-07-07",
        "2006-08-14",
        "2007-03-12",
        "2007-04-10",
        "2007-04-30",
        "2007-05-07",
        "2007-06-25",
        "2008-02-18",
        "2008-03-10",
        "2008-03-25",
        "2008-05-02",
        "2008-05-05",
        "2008-06-23",
        "2008-07-07",
        "2008-11-03",
        "2009-01-02",
        "2010-02-15",
        "2010-03-12",
        "2010-06-25",
        "2010-07-05",
        "2011-10-31",
    ]
    assert not cal.valid_days("2006-01-01", "2026-12-31", tz=None).isin(pd.DatetimeIndex(holidays)).any()

    # the days next to the Easter closure stay open
    actual = cal.valid_days("2008-03-20", "2008-03-26", tz=None)
    assert_index_equal(actual, pd.DatetimeIndex(["2008-03-20", "2008-03-26"]))
