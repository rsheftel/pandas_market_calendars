from datetime import time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from pandas_market_calendars.calendars.iex import IEXExchangeCalendar
from pandas_market_calendars.calendars.nyse import NYSEExchangeCalendar
from pandas_market_calendars.class_registry import ProtectedDict


iex = IEXExchangeCalendar()


def test_time_zone():
    assert iex.tz == ZoneInfo("America/New_York")
    assert iex.name == "IEX"


def test_open_close():
    assert iex.open_time == time(9, 30, tzinfo=ZoneInfo("America/New_York"))
    assert iex.close_time == time(16, tzinfo=ZoneInfo("America/New_York"))


def test_calendar_utility():
    assert len(iex.holidays().holidays) > 0
    assert isinstance(iex.regular_market_times, ProtectedDict)

    valid_days = iex.valid_days(start_date="2016-12-20", end_date="2017-01-10")
    assert isinstance(valid_days, pd.DatetimeIndex)
    assert not valid_days.empty

    schedule = iex.schedule(start_date="2015-07-01", end_date="2017-07-10", start="pre", end="post")
    assert isinstance(schedule, pd.DataFrame)
    assert not schedule.empty


def test_trading_days_before_operation():
    trading_days = iex.valid_days(start_date="2000-01-01", end_date="2022-02-23")
    assert np.array([~(trading_days <= "2013-08-25")]).any()

    trading_days = iex.date_range_htf("1D", "2000-01-01", "2022-02-23")
    assert np.array([~(trading_days <= "2013-08-25")]).any()

    trading_days = iex.date_range_htf("1D", "2000-01-01", "2010-02-23")
    assert len(trading_days) == 0


def test_holidays_and_early_closes():
    # https://www.iex.io/resources/trading/trading-hours-holidays
    valid_days = iex.valid_days(start_date="2025-01-01", end_date="2026-12-31")
    for holiday in ["2025-01-01", "2025-01-09", "2025-09-01", "2026-01-01", "2026-09-07"]:
        assert pd.Timestamp(holiday, tz="UTC") not in valid_days

    schedule = iex.schedule(start_date="2026-12-24", end_date="2026-12-24")
    assert schedule.loc["2026-12-24", "market_close"] == pd.Timestamp("2026-12-24 13:00", tz="America/New_York")


def test_schedule_matches_nyse():
    start, end = "2013-08-26", "2026-12-31"
    pd.testing.assert_frame_equal(iex.schedule(start, end), NYSEExchangeCalendar().schedule(start, end))


def test_valid_days_tz_aware_start():
    expected = iex.valid_days("2020-01-02", "2020-01-08")
    for tz in ("UTC", "America/New_York"):
        start = pd.Timestamp("2020-01-02", tz=tz)
        pd.testing.assert_index_equal(iex.valid_days(start, "2020-01-08"), expected)

    # still limited to the exchange's opening date
    trading_days = iex.valid_days(pd.Timestamp("2010-01-01", tz="UTC"), "2013-08-30")
    assert trading_days[0] == pd.Timestamp("2013-08-26", tz="UTC")


def test_date_range_htf_end_before_launch_returns_empty():
    empty = pd.DatetimeIndex([], dtype="datetime64[ns]")

    # end + periods before IEX opened should not shift end forward to launch
    pd.testing.assert_index_equal(iex.date_range_htf("1D", end="2012-12-31", periods=5), empty)
    pd.testing.assert_index_equal(iex.date_range_htf("1W", end="2012-12-31", periods=5), empty)
    pd.testing.assert_index_equal(iex.date_range_htf("1M", end="2012-12-31", periods=5), empty)

    # start + end both before IEX opened
    pd.testing.assert_index_equal(iex.date_range_htf("1D", "2012-01-01", "2012-12-31"), empty)

    # tz-aware end before launch compares cleanly
    for tz in ("UTC", "America/New_York"):
        end = pd.Timestamp("2012-12-31", tz=tz)
        pd.testing.assert_index_equal(iex.date_range_htf("1D", end=end, periods=5), empty)

    # end on launch Sunday (no IEX session on or before 2013-08-25)
    pd.testing.assert_index_equal(iex.date_range_htf("1D", end="2013-08-25", periods=5), empty)

    # input validation still applies before launch
    with pytest.raises(ValueError, match="Start-Date must be before the End-Date"):
        iex.date_range_htf("1D", "2012-12-31", "2012-01-01")
    with pytest.raises(ValueError, match="Frequency must be '1D' or Higher"):
        iex.date_range_htf("1h", end="2012-12-31", periods=5)


def test_date_range_htf_periods_from_end_floors_at_launch():
    # straddling launch with end + periods drops pre-launch NYSE sessions
    expected_2d = pd.DatetimeIndex(["2013-08-26", "2013-08-27"], dtype="datetime64[ns]")
    pd.testing.assert_index_equal(iex.date_range_htf("1D", end="2013-08-27", periods=5), expected_2d)

    # tz-aware end straddling launch
    for tz in ("UTC", "America/New_York"):
        end = pd.Timestamp("2013-08-27", tz=tz)
        pd.testing.assert_index_equal(iex.date_range_htf("1D", end=end, periods=5), expected_2d)

    # multi-day stride, weekly, and monthly straddling launch
    pd.testing.assert_index_equal(
        iex.date_range_htf("2D", end="2013-08-29", periods=5),
        pd.DatetimeIndex(["2013-08-27", "2013-08-29"], dtype="datetime64[ns]"),
    )
    pd.testing.assert_index_equal(
        iex.date_range_htf("1W", end="2013-09-06", periods=5),
        pd.DatetimeIndex(["2013-08-30", "2013-09-06"], dtype="datetime64[ns]"),
    )
    pd.testing.assert_index_equal(
        iex.date_range_htf("1W", end="2013-09-06", periods=5, closed="left"),
        pd.DatetimeIndex(["2013-08-26", "2013-09-03"], dtype="datetime64[ns]"),
    )
    pd.testing.assert_index_equal(
        iex.date_range_htf("1M", end="2013-09-30", periods=5),
        pd.DatetimeIndex(["2013-08-30", "2013-09-30"], dtype="datetime64[ns]"),
    )

    # start before launch with periods starts at first IEX session
    pd.testing.assert_index_equal(
        iex.date_range_htf("1D", start="2012-01-01", periods=3),
        pd.DatetimeIndex(["2013-08-26", "2013-08-27", "2013-08-28"], dtype="datetime64[ns]"),
    )

    # post-launch end + periods is unaffected (Labor Day 2013-09-02 is a holiday)
    pd.testing.assert_index_equal(
        iex.date_range_htf("1D", end="2013-09-04", periods=5),
        pd.DatetimeIndex(
            ["2013-08-28", "2013-08-29", "2013-08-30", "2013-09-03", "2013-09-04"],
            dtype="datetime64[ns]",
        ),
    )
