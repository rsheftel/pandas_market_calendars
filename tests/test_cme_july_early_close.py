from datetime import time

import pandas as pd

import pandas_market_calendars as mcal
from pandas_market_calendars.holidays import cme


def test_equity_july_early_close_with_local_bounds() -> None:
    calendar = mcal.get_calendar("CME_Equity")
    closes = dict(calendar.special_closes)[time(12, 15)]
    start = pd.Timestamp("2023-07-01", tz=calendar.tz)
    end = pd.Timestamp("2023-07-03", tz=calendar.tz)

    pd.testing.assert_index_equal(closes.holidays(start, end), pd.DatetimeIndex([end]))


def test_july_early_close_weekdays_and_crypto_cutoff() -> None:
    start = pd.Timestamp("2018-07-03", tz="UTC")
    end = pd.Timestamp("2025-07-03", tz="UTC")
    expected = pd.DatetimeIndex(["2018-07-03", "2019-07-03", "2023-07-03", "2024-07-03", "2025-07-03"], tz="UTC")

    pd.testing.assert_index_equal(cme.USIndependenceDayBefore2022PreviousDay.dates(start, end), expected)
    pd.testing.assert_index_equal(cme.USIndependenceDayPreviousDayThrough2021.dates(start, end), expected[:2])


def test_july_early_close_observance_preserves_local_midnight() -> None:
    july_fourth = pd.Timestamp("2019-07-04", tz="America/Chicago")

    observed = cme.previous_workday_if_july_4th_is_tue_to_fri(july_fourth)

    assert observed == pd.Timestamp("2019-07-03", tz="America/Chicago")
