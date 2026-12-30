import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from pandas_market_calendars.calendars.hkex import HKEXExchangeCalendar


def test_time_zone():
    assert HKEXExchangeCalendar().tz == ZoneInfo("Asia/Hong_Kong")


def test_no_mainland_daylight_saving_time():
    # Mainland China (Asia/Shanghai) was on daylight saving time in the summers of 1986 to 1991, Hong Kong was not
    schedule = HKEXExchangeCalendar().schedule("1990-01-02", "1990-07-03")
    for day in ("1990-01-03", "1990-07-03"):
        assert schedule.loc[day, "market_open"] == pd.Timestamp(f"{day} 02:00", tz="UTC")
        assert schedule.loc[day, "market_close"] == pd.Timestamp(f"{day} 08:00", tz="UTC")


def test_hong_kong_summer_time():
    # Hong Kong itself was on summer time (UTC+9) until 1979, mainland China was not
    schedule = HKEXExchangeCalendar().schedule("1976-01-05", "1976-07-06")
    assert schedule.loc["1976-01-05", "market_open"] == pd.Timestamp("1976-01-05 02:00", tz="UTC")
    assert schedule.loc["1976-07-05", "market_open"] == pd.Timestamp("1976-07-05 01:00", tz="UTC")
    assert HKEXExchangeCalendar().name == "HKEX"


def test_2018_holidays():
    hkex = HKEXExchangeCalendar()
    trading_days = hkex.valid_days("2018-01-01", "2018-12-31")
    holidays = [
        "2018-01-01",
        "2018-02-16",
        "2018-02-17",
        "2018-02-18",
        "2018-02-19",
        "2018-03-30",
        "2018-04-02",
        "2018-04-05",
        "2018-05-01",
        "2018-05-22",
        "2018-06-18",
        "2018-07-02",
        "2018-09-25",
        "2018-10-01",
        "2018-10-17",
        "2018-12-25",
        "2018-12-26",
    ]
    for date in holidays:
        assert pd.Timestamp(date, tz="UTC") not in trading_days
    for date in ["2018-05-02"]:
        assert pd.Timestamp(date, tz="UTC") in trading_days


def test_2026_easter_ching_ming_overlap():
    # Ching Ming 2026 falls on Sunday Apr 5; its substitute (Mon Apr 6)
    # coincides with Easter Monday, so Tue Apr 7 is an additional general
    # holiday and HKEX is closed.
    hkex = HKEXExchangeCalendar()
    trading_days = hkex.valid_days("2026-04-01", "2026-04-10")
    for date in ["2026-04-03", "2026-04-06", "2026-04-07"]:
        assert pd.Timestamp(date, tz="UTC") not in trading_days
    for date in ["2026-04-01", "2026-04-02", "2026-04-08"]:
        assert pd.Timestamp(date, tz="UTC") in trading_days


def test_2021_easter_ching_ming_overlap():
    # Ching Ming 2021 falls on Sunday Apr 4; its substitute takes Mon Apr 5,
    # so Easter Monday is observed on Tue Apr 6 and HKEX is closed.
    hkex = HKEXExchangeCalendar()
    trading_days = hkex.valid_days("2021-03-31", "2021-04-09")
    for date in ["2021-04-02", "2021-04-05", "2021-04-06"]:
        assert pd.Timestamp(date, tz="UTC") not in trading_days
    for date in ["2021-03-31", "2021-04-01", "2021-04-07"]:
        assert pd.Timestamp(date, tz="UTC") in trading_days


def test_typhoon_closures():
    # Whole-day closures under typhoon signal no. 8:
    # Nangka (2020-10-13), Kompasu (2021-10-13), Yagi (2024-09-06).
    # The day after Kompasu, 2021-10-14, was the Chung Yeung holiday.
    hkex = HKEXExchangeCalendar()
    trading_days = hkex.valid_days("2020-10-01", "2024-09-30")
    for date in ["2020-10-13", "2021-10-13", "2024-09-06"]:
        assert pd.Timestamp(date, tz="UTC") not in trading_days
    for date in ["2020-10-12", "2020-10-14", "2021-10-12", "2021-10-15", "2024-09-05", "2024-09-09"]:
        assert pd.Timestamp(date, tz="UTC") in trading_days


@pytest.mark.parametrize(
    "date, expected",
    [
        ("2019-07-31", ("09:30", "12:00", "13:00", "13:55")),
        ("2020-08-19", ("13:30", "13:30", "13:30", "16:00")),
        ("2021-06-28", ("13:30", "13:30", "13:30", "16:00")),
        ("2022-08-25", ("13:00", "13:00", "13:00", "16:00")),
        ("2022-11-02", ("09:30", "12:00", "13:00", "13:55")),
        ("2023-10-09", ("14:00", "14:00", "14:00", "16:00")),
        ("2023-10-10", ("09:30", "12:00", "13:00", "16:00")),
    ],
)
def test_severe_weather_hours(date, expected):
    schedule = HKEXExchangeCalendar().schedule(date, date, tz="Asia/Hong_Kong")
    # On afternoon-only days both ends of the lunch break move to the open.
    times = schedule.loc[date, ["market_open", "break_start", "break_end", "market_close"]]
    assert tuple(times.dt.strftime("%H:%M")) == expected


def test_hkex_closes_at_lunch():
    hkex = HKEXExchangeCalendar()
    schedule = hkex.schedule(
        start_date=datetime.datetime(2015, 1, 14, tzinfo=ZoneInfo("Asia/Shanghai")),
        end_date=datetime.datetime(2015, 1, 16, tzinfo=ZoneInfo("Asia/Shanghai")),
    )

    assert hkex.open_at_time(
        schedule=schedule,
        timestamp=datetime.datetime(2015, 1, 14, 11, 0, tzinfo=ZoneInfo("Asia/Shanghai")),
    )

    assert not hkex.open_at_time(
        schedule=schedule,
        timestamp=datetime.datetime(2015, 1, 14, 12, 10, tzinfo=ZoneInfo("Asia/Shanghai")),
    )


def test_half_days_close_at_noon():
    hkex = HKEXExchangeCalendar()
    schedule = hkex.schedule("2026-02-13", "2026-12-31", tz="Asia/Hong_Kong")
    closes = schedule["market_close"].dt.strftime("%H:%M")

    # eves of Lunar New Year, Christmas and New Year
    for date in ["2026-02-16", "2026-12-24", "2026-12-31"]:
        assert closes[date] == "12:00"
    # regular days around them
    for date in ["2026-02-13", "2026-12-23", "2026-12-30"]:
        assert closes[date] == "16:00"


def test_half_days_close_at_1230_before_march_2011():
    # HKEX news releases: https://www.hkex.com.hk/News/News-Release/2009/0912232news
    # and https://www.hkex.com.hk/News/News-Release/2011/1101243news
    hkex = HKEXExchangeCalendar()
    schedule = hkex.schedule("2009-12-01", "2011-03-04", tz="Asia/Hong_Kong")

    early = hkex.early_closes(schedule)
    assert early.index.strftime("%Y-%m-%d").tolist() == [
        "2009-12-24",
        "2009-12-31",
        "2010-12-24",
        "2010-12-31",
        "2011-02-02",
    ]
    assert (early["market_close"].dt.strftime("%H:%M") == "12:30").all()
    # there is no afternoon session after the close
    assert (early["break_end"] <= early["market_close"]).all()


def test_pre_2012_trading_hours():
    # HKEX news release, 3 Mar 2011: https://www.hkex.com.hk/News/News-Release/2011/110303news
    # until 2011-03-04: 10:00-12:30, 14:30-16:00
    # from 2011-03-07: 09:30-12:00, 13:30-16:00
    # from 2012-03-05: 09:30-12:00, 13:00-16:00
    hkex = HKEXExchangeCalendar()
    schedule = hkex.schedule("2010-06-01", "2012-06-01", tz="Asia/Hong_Kong")
    times = schedule.apply(lambda col: col.dt.strftime("%H:%M"))

    expected = {
        "2010-06-01": ("10:00", "12:30", "14:30", "16:00"),
        "2011-03-04": ("10:00", "12:30", "14:30", "16:00"),
        "2011-03-07": ("09:30", "12:00", "13:30", "16:00"),
        "2011-06-01": ("09:30", "12:00", "13:30", "16:00"),
        "2012-03-02": ("09:30", "12:00", "13:30", "16:00"),
        "2012-03-05": ("09:30", "12:00", "13:00", "16:00"),
        "2012-06-01": ("09:30", "12:00", "13:00", "16:00"),
    }
    for date, (market_open, break_start, break_end, market_close) in expected.items():
        assert times.loc[date].to_dict() == {
            "market_open": market_open,
            "break_start": break_start,
            "break_end": break_end,
            "market_close": market_close,
        }
