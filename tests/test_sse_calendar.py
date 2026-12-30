import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from pandas_market_calendars.calendars.sse import SSEExchangeCalendar
from pandas_market_calendars.holidays.cn import all_holidays


all_holidays = pd.DatetimeIndex(all_holidays)


def test_time_zone():
    assert SSEExchangeCalendar().tz == ZoneInfo("Asia/Shanghai")
    assert SSEExchangeCalendar().name == "SSE"


def test_all_holidays():
    sse_calendar = SSEExchangeCalendar()

    trading_days = sse_calendar.valid_days(all_holidays.min(), all_holidays.max())
    assert not all_holidays.tz_localize("UTC").isin(trading_days).any()

    holidays = [
        "2019-05-03",
        "2020-01-31",
        "2021-02-15",
        "2022-05-04",
    ]
    for date in holidays:
        assert pd.Timestamp(date, tz="UTC") not in trading_days


def test_2027_trading_days() -> None:
    # State Council notice: weekday closures only; weekend make-up workdays stay closed.
    holidays = pd.DatetimeIndex(
        [
            "2027-01-01",  # New Year
            "2027-02-05",  # Spring Festival
            "2027-02-08",
            "2027-02-09",
            "2027-02-10",
            "2027-02-11",
            "2027-02-12",
            "2027-04-05",  # Tomb-sweeping Day
            "2027-05-03",  # Labor Day
            "2027-05-04",
            "2027-05-05",
            "2027-06-09",  # Dragon Boat Festival
            "2027-09-15",  # Mid-autumn Festival
            "2027-10-01",  # National Day
            "2027-10-04",
            "2027-10-05",
            "2027-10-06",
            "2027-10-07",
        ],
        tz="UTC",
    )
    expected = pd.bdate_range("2027-01-01", "2027-12-31", tz="UTC").difference(holidays)

    trading_days = SSEExchangeCalendar().valid_days("2027-01-01", "2027-12-31")

    pd.testing.assert_index_equal(trading_days, expected)


def test_2028_uses_fallback_holidays() -> None:
    trading_days = SSEExchangeCalendar().valid_days("2028-01-24", "2028-02-03")

    assert pd.Timestamp("2028-01-24", tz="UTC") in trading_days
    assert pd.Timestamp("2028-01-26", tz="UTC") not in trading_days
    assert pd.Timestamp("2028-02-03", tz="UTC") in trading_days


# Qingming spans Sydney's DST change in 2031. The lookup tables end in 2099.
@pytest.mark.parametrize(("year", "tz"), [(2031, "Australia/Sydney"), (2099, "Asia/Shanghai")])
def test_regular_holidays_preserve_timezone(year: int, tz: str) -> None:
    calendar = SSEExchangeCalendar()
    start, end = pd.Timestamp(year, 1, 1), pd.Timestamp(year, 12, 31)
    expected = calendar.regular_holidays.holidays(start, end).tz_localize(tz)

    holidays = calendar.regular_holidays.holidays(start.tz_localize(tz), end.tz_localize(tz))

    pd.testing.assert_index_equal(holidays, expected)


def test_sse_closes_at_lunch():
    sse_calendar = SSEExchangeCalendar()
    sse_schedule = sse_calendar.schedule(
        start_date=datetime.datetime(2015, 1, 14, tzinfo=ZoneInfo("Asia/Shanghai")),
        end_date=datetime.datetime(2015, 1, 16, tzinfo=ZoneInfo("Asia/Shanghai")),
    )

    assert sse_calendar.open_at_time(
        schedule=sse_schedule,
        timestamp=datetime.datetime(2015, 1, 14, 11, 0, tzinfo=ZoneInfo("Asia/Shanghai")),
    )

    assert not sse_calendar.open_at_time(
        schedule=sse_schedule,
        timestamp=datetime.datetime(2015, 1, 14, 12, 0, tzinfo=ZoneInfo("Asia/Shanghai")),
    )
