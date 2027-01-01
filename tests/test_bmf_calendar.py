import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from pandas_market_calendars.calendars.bmf import BMFExchangeCalendar


def test_time_zone():
    assert BMFExchangeCalendar().tz == ZoneInfo("America/Sao_Paulo")


def test_2020_holidays_skip():
    # 2020-07-09 - skipped due to covid
    # 2020-11-20 - skipped due to covid

    holidays = BMFExchangeCalendar().holidays().holidays
    for date in ["2019-07-09", "2019-11-20", "2021-07-09", "2021-11-20"]:
        assert pd.Timestamp(date, tz="UTC").to_datetime64() in holidays
    for date in ["2020-07-09", "2020-11-20"]:
        assert pd.Timestamp(date, tz="UTC").to_datetime64() not in holidays


def test_post_2022_regulation_change():
    # Regional holidays no longer observed: January 25th, July 9th, November 20th
    # November 20th was reinstated as a national holiday starting in 2024

    holidays = BMFExchangeCalendar().holidays().holidays

    for year in [2017, 2018, 2019, 2021]:  # skip 2020 due to test above
        for month, day in [(1, 25), (7, 9), (11, 20)]:
            assert pd.Timestamp(datetime.date(year, month, day), tz="UTC").to_datetime64() in holidays
    for year in range(2022, 2040):
        for month, day in [(1, 25), (7, 9)]:
            assert pd.Timestamp(datetime.date(year, month, day), tz="UTC").to_datetime64() not in holidays
    for year in range(2022, 2024):
        for month, day in [(11, 20)]:
            assert pd.Timestamp(datetime.date(year, month, day), tz="UTC").to_datetime64() not in holidays


def test_sunday_new_years_eve():
    # All instances of December 29th on a Friday should be holidays

    holidays = BMFExchangeCalendar().holidays().holidays

    for year in range(1994, 2040):
        date = pd.Timestamp(datetime.date(year, 12, 29), tz="UTC")
        if date.day_of_week == 4:
            # December 29th on a Friday

            assert date.to_datetime64() in holidays


def test_post_2022_nov20():
    # November 20th national holiday should be present from 2024

    holidays = BMFExchangeCalendar().holidays().holidays

    for year in range(2024, 2040):
        assert pd.Timestamp(datetime.date(year, 11, 20), tz="UTC").to_datetime64() in holidays


def test_2014_world_cup_opening_day():
    # 2014-06-12 was a Sao Paulo municipal holiday and BM&FBovespa did not trade

    cal = BMFExchangeCalendar()
    assert pd.Timestamp("2014-06-12", tz="UTC").to_datetime64() in cal.holidays().holidays

    sessions = cal.valid_days("2014-06-10", "2014-06-13")
    assert [d.strftime("%Y-%m-%d") for d in sessions] == ["2014-06-10", "2014-06-11", "2014-06-13"]


def test_ash_wednesday_opens_at_1300():
    schedule = BMFExchangeCalendar().schedule("2025-02-28", "2025-03-06", tz="America/Sao_Paulo")
    assert {day.strftime("%Y-%m-%d"): open_.strftime("%H:%M") for day, open_ in schedule["market_open"].items()} == {
        "2025-02-28": "10:00",
        "2025-03-05": "13:00",
        "2025-03-06": "10:00",
    }

    for date in ["2009-02-25", "2026-02-18"]:
        schedule = BMFExchangeCalendar().schedule(date, date, tz="America/Sao_Paulo")
        assert schedule["market_open"].iloc[0] == pd.Timestamp(date + " 13:00", tz="America/Sao_Paulo")


def test_close_follows_new_york_daylight_saving_time():
    # last day with the old hours and first day with the new ones, each time
    schedule = BMFExchangeCalendar().schedule("2019-10-01", "2026-12-22", tz="America/Sao_Paulo")
    closes = schedule["market_close"].dt.strftime("%H:%M")
    changes = closes[closes != closes.shift()]

    assert {day.strftime("%Y-%m-%d"): close for day, close in changes.items()} == {
        "2019-10-01": "17:00",
        "2019-11-04": "18:00",
        "2020-03-09": "17:00",
        "2020-11-03": "18:00",
        "2021-03-15": "17:00",
        "2021-11-08": "18:00",
        "2022-03-14": "17:00",
        "2022-11-07": "18:00",
        "2023-03-13": "17:00",
        "2023-11-06": "18:00",
        "2024-03-11": "17:00",
        "2024-11-04": "18:00",
        "2025-03-10": "17:00",
        "2025-11-03": "18:00",
        "2026-03-09": "17:00",
        "2026-11-03": "18:00",
    }

    # a later close is not an early close
    assert BMFExchangeCalendar().early_closes(schedule).empty
