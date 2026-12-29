import pandas as pd
from pandas.testing import assert_index_equal, assert_series_equal

import pandas_market_calendars as mcal


def test_xtae_schedule():
    actual = mcal.get_calendar("XTAE").schedule("2012-07-01", "2012-07-10").index

    expected = pd.DatetimeIndex(
        [
            pd.Timestamp("2012-07-01"),
            pd.Timestamp("2012-07-02"),
            pd.Timestamp("2012-07-03"),
            pd.Timestamp("2012-07-04"),
            pd.Timestamp("2012-07-05"),
            pd.Timestamp("2012-07-08"),
            pd.Timestamp("2012-07-09"),
            pd.Timestamp("2012-07-10"),
        ]
    )

    assert_index_equal(actual, expected)


def test_xtae_trading_week_transition():
    actual = mcal.get_calendar("XTAE").schedule("2025-12-28", "2026-01-12").index

    expected = pd.DatetimeIndex(
        [
            pd.Timestamp("2025-12-28"),  # Last Sunday session
            pd.Timestamp("2025-12-29"),
            pd.Timestamp("2025-12-30"),
            pd.Timestamp("2025-12-31"),
            pd.Timestamp("2026-01-01"),  # Thu
            pd.Timestamp("2026-01-05"),  # Mon, first Monday-Friday week
            pd.Timestamp("2026-01-06"),
            pd.Timestamp("2026-01-07"),
            pd.Timestamp("2026-01-08"),
            pd.Timestamp("2026-01-09"),  # Fri, first Friday session
            pd.Timestamp("2026-01-12"),  # Mon (no Sunday session on Jan 11)
        ]
    )

    assert_index_equal(actual, expected)


def test_xtae_interim_days_have_one_close():
    xtae = mcal.get_calendar("XTAE")
    closes = {
        "2020-04-12": "14:15",  # Sunday in Passover
        "2020-04-13": "14:15",
        "2020-04-19": "15:40",  # Sunday after Passover
        "2020-10-04": "14:15",  # Sunday in Sukkot
        "2026-04-03": "13:50",  # Friday in Passover
        "2026-04-06": "14:15",
        "2026-04-10": "13:50",  # Friday after Passover
    }

    assert xtae.special_dates("market_close", "2020-01-01", "2026-12-20").index.is_unique

    schedule = xtae.schedule("2020-01-01", "2026-12-20", tz=xtae.tz)["market_close"]
    for day, close in closes.items():
        assert schedule[day].strftime("%H:%M") == close
        # the close must not depend on the requested range
        assert xtae.schedule(day, day, tz=xtae.tz)["market_close"].iloc[0].strftime("%H:%M") == close
        assert xtae.close_time_on(day).strftime("%H:%M") == close


def test_xtae_sunday_close():
    actual = mcal.get_calendar("XTAE").schedule("2012-07-01", "2012-07-10")

    expected = pd.Series(
        index=[
            pd.Timestamp("2012-07-01"),
            pd.Timestamp("2012-07-02"),
            pd.Timestamp("2012-07-03"),
            pd.Timestamp("2012-07-04"),
            pd.Timestamp("2012-07-05"),
            pd.Timestamp("2012-07-08"),
            pd.Timestamp("2012-07-09"),
            pd.Timestamp("2012-07-10"),
        ],
        data=[
            pd.Timestamp("2012-07-01 12:40:00+00:00"),
            pd.Timestamp("2012-07-02 14:15:00+00:00"),
            pd.Timestamp("2012-07-03 14:15:00+00:00"),
            pd.Timestamp("2012-07-04 14:15:00+00:00"),
            pd.Timestamp("2012-07-05 14:15:00+00:00"),
            pd.Timestamp("2012-07-08 12:40:00+00:00"),
            pd.Timestamp("2012-07-09 14:15:00+00:00"),
            pd.Timestamp("2012-07-10 14:15:00+00:00"),
        ],
        name="market_close",
    )

    assert_series_equal(actual["market_close"], expected)


def test_xtae_valid_days_accepts_tz_aware_dates():
    xtae = mcal.get_calendar("XTAE")

    # before, across and after the change to a Monday-Friday trading week on 2026-01-05
    for start, end in (("2025-12-01", "2025-12-12"), ("2025-12-28", "2026-01-12"), ("2026-02-01", "2026-02-13")):
        actual = xtae.valid_days(pd.Timestamp(start, tz=xtae.tz), pd.Timestamp(end, tz=xtae.tz), tz=xtae.tz)
        assert_index_equal(actual.tz_localize(None), xtae.valid_days(start, end, tz=None))
