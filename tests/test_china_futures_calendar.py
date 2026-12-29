import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

import pandas_market_calendars as mcal
from pandas_market_calendars.calendars.china_futures import (
    CFFEXBondExchangeCalendar,
    CFFEXExchangeCalendar,
    CZCENightCalendar,
    DCENightCalendar,
    GFEXExchangeCalendar,
    INECrudeCalendar,
    SHFEBaseMetalsCalendar,
    SHFEExchangeCalendar,
    SHFEIndustrialsCalendar,
    SHFEPreciousMetalsCalendar,
)
from pandas_market_calendars.calendars.sse import SSEExchangeCalendar
from pandas_market_calendars.holidays.cn import all_holidays


SH = ZoneInfo("Asia/Shanghai")


def sh(ts):
    return pd.Timestamp(ts, tz=SH)


def times(schedule, columns):
    """Return the requested columns of a one-row schedule as 'Www mm-dd HH:MM' strings in Beijing time."""
    row = schedule.iloc[0]
    return [row[c].tz_convert(SH).strftime("%a %m-%d %H:%M") for c in columns]


def test_registry_and_aliases():
    for name, cls in [
        ("SHFE", SHFEExchangeCalendar),
        ("SHFE_CU", SHFEBaseMetalsCalendar),
        ("SHFE_AU", SHFEPreciousMetalsCalendar),
        ("SHFE_RB", SHFEIndustrialsCalendar),
        ("INE_SC", INECrudeCalendar),
        ("DCE_I", DCENightCalendar),
        ("CZCE_TA", CZCENightCalendar),
        ("ZCE", mcal.calendars.china_futures.CZCEExchangeCalendar),
        ("GFEX", GFEXExchangeCalendar),
        ("CFFEX_IF", CFFEXExchangeCalendar),
        ("CFFEX_T", CFFEXBondExchangeCalendar),
    ]:
        assert isinstance(mcal.get_calendar(name), cls)
    assert SHFEBaseMetalsCalendar().tz == ZoneInfo("Asia/Shanghai")
    assert SHFEBaseMetalsCalendar().name == "SHFE_BaseMetals"


def test_closures_follow_sse():
    cal = SHFEExchangeCalendar()
    holidays = pd.DatetimeIndex(all_holidays)
    trading_days = cal.valid_days(holidays.min(), holidays.max())
    assert not holidays.tz_localize("UTC").isin(trading_days).any()

    # National Day 2026 (1-7 Oct), the Sunday 27 Sep and Saturday 10 Oct make-up workdays are not trading days.
    days = cal.valid_days("2026-09-24", "2026-10-13", tz=None).strftime("%Y-%m-%d").tolist()
    assert days == [
        "2026-09-24",
        "2026-09-28",
        "2026-09-29",
        "2026-09-30",
        "2026-10-08",
        "2026-10-09",
        "2026-10-12",
        "2026-10-13",
    ]


@pytest.mark.parametrize("calendar_name", ["SHFE", "INE", "DCE", "CZCE", "GFEX", "CFFEX"])
def test_2027_closures_follow_sse(calendar_name: str) -> None:
    expected = SSEExchangeCalendar().valid_days("2027-01-01", "2027-12-31")

    trading_days = mcal.get_calendar(calendar_name).valid_days("2027-01-01", "2027-12-31")

    pd.testing.assert_index_equal(trading_days, expected)


def test_day_session():
    sched = SHFEExchangeCalendar().schedule("2026-10-27", "2026-10-27")
    assert list(sched.columns) == [
        "market_open",
        "pause_start",
        "pause_end",
        "break_start",
        "break_end",
        "market_close",
    ]
    assert times(sched, sched.columns) == [
        "Tue 10-27 09:00",
        "Tue 10-27 10:15",
        "Tue 10-27 10:30",
        "Tue 10-27 11:30",
        "Tue 10-27 13:30",
        "Tue 10-27 15:00",
    ]
    sched = SHFEExchangeCalendar().schedule("2026-10-05", "2026-10-30")
    assert SHFEExchangeCalendar().open_at_time(sched, sh("2026-10-27 10:20")) is False  # morning pause
    assert SHFEExchangeCalendar().open_at_time(sched, sh("2026-10-27 12:00")) is False  # lunch
    assert SHFEExchangeCalendar().open_at_time(sched, sh("2026-10-27 14:00")) is True
    assert (
        SHFEExchangeCalendar().open_at_time(sched, sh("2026-10-27 22:00")) is False
    )  # no night session on this calendar


def test_cffex_sessions():
    equity = CFFEXExchangeCalendar().schedule("2026-10-27", "2026-10-27")
    assert times(equity, ["market_open", "break_start", "break_end", "market_close"]) == [
        "Tue 10-27 09:30",
        "Tue 10-27 11:30",
        "Tue 10-27 13:00",
        "Tue 10-27 15:00",
    ]
    bond = CFFEXBondExchangeCalendar().schedule("2026-10-27", "2026-10-27")
    assert times(bond, ["market_close"]) == ["Tue 10-27 15:15"]
    assert "night_close" not in GFEXExchangeCalendar().market_times


def test_cffex_equity_hours_changed_in_2016() -> None:
    equity = CFFEXExchangeCalendar().schedule("2015-12-31", "2016-01-05")

    assert equity.loc["2015-12-31", "market_open"] == sh("2015-12-31 09:15")
    assert equity.loc["2015-12-31", "market_close"] == sh("2015-12-31 15:15")
    assert equity.loc["2016-01-05", "market_open"] == sh("2016-01-05 09:30")
    assert equity.loc["2016-01-05", "market_close"] == sh("2016-01-05 15:00")


def test_cffex_bond_open_changed_in_july_2020() -> None:
    bond = CFFEXBondExchangeCalendar().schedule("2020-07-17", "2020-07-20")

    assert bond.loc["2020-07-17", "market_open"] == sh("2020-07-17 09:15")
    assert bond.loc["2020-07-20", "market_open"] == sh("2020-07-20 09:30")
    assert bond.loc["2020-07-17", "market_close"] == sh("2020-07-17 15:15")
    assert bond.loc["2020-07-20", "market_close"] == sh("2020-07-20 15:15")


@pytest.mark.parametrize(
    "cls, night_close",
    [
        (SHFEBaseMetalsCalendar, "Tue 10-27 01:00"),
        (SHFEPreciousMetalsCalendar, "Tue 10-27 02:30"),
        (SHFEIndustrialsCalendar, "Mon 10-26 23:00"),
        (INECrudeCalendar, "Tue 10-27 02:30"),
        (DCENightCalendar, "Mon 10-26 23:00"),
        (CZCENightCalendar, "Mon 10-26 23:00"),
    ],
)
def test_night_session_belongs_to_next_trading_day(cls, night_close):
    sched = cls().schedule("2026-10-27", "2026-10-27")
    assert times(sched, ["market_open", "night_close", "day_open", "market_close"]) == [
        "Mon 10-26 21:00",
        night_close,
        "Tue 10-27 09:00",
        "Tue 10-27 15:00",
    ]


@pytest.mark.parametrize(
    "cls, night_close",
    [
        (SHFEBaseMetalsCalendar, "Sat 10-24 01:00"),
        (SHFEPreciousMetalsCalendar, "Sat 10-24 02:30"),
        (SHFEIndustrialsCalendar, "Fri 10-23 23:00"),
    ],
)
def test_monday_trading_day_starts_friday_evening(cls, night_close):
    sched = cls().schedule("2026-10-26", "2026-10-26")
    assert times(sched, ["market_open", "night_close", "day_open"]) == [
        "Fri 10-23 21:00",
        night_close,
        "Mon 10-26 09:00",
    ]


@pytest.mark.parametrize(
    "first_day_after_closure",
    [
        "2026-01-05",  # Monday after the New Year closure (1-2 Jan)
        "2026-02-24",  # Spring Festival
        "2026-04-07",  # Tuesday after Qingming Monday
        "2026-05-06",  # Labour Day
        "2026-06-22",  # Monday after Dragon Boat Friday
        "2026-09-28",  # Monday after Mid-Autumn Friday
        "2026-10-08",  # National Day
    ],
)
def test_no_night_session_after_holiday(first_day_after_closure):
    cal = SHFEBaseMetalsCalendar()
    sched = cal.schedule(first_day_after_closure, first_day_after_closure)
    opens = times(sched, ["market_open", "night_close", "day_open"])
    assert opens[0] == opens[1] == opens[2]
    assert opens[0].endswith(f"{first_day_after_closure[5:]} 09:00")


@pytest.mark.parametrize(
    "first_day_after_closure",
    [
        "2027-01-04",  # New Year
        "2027-02-15",  # Spring Festival
        "2027-04-06",  # Tomb-sweeping Day
        "2027-05-06",  # Labor Day
        "2027-06-10",  # Dragon Boat Festival
        "2027-09-16",  # Mid-autumn Festival
        "2027-10-08",  # National Day
    ],
)
def test_2027_night_session_resumes_after_holiday(first_day_after_closure: str) -> None:
    cal = SHFEBaseMetalsCalendar()
    first_day = pd.Timestamp(first_day_after_closure)
    next_day = first_day + pd.offsets.BDay(1)

    schedule = cal.schedule(first_day, next_day, tz=SH)

    # The first trading day has only a day session; night trading resumes that evening.
    first_open = pd.Timestamp(first_day_after_closure, tz=SH) + pd.Timedelta(hours=9)
    for column in ["market_open", "night_close", "day_open"]:
        assert schedule.loc[first_day, column] == first_open
    assert schedule.loc[next_day, "market_open"] == first_open + pd.Timedelta(hours=12)


def test_open_at_time_across_night_and_holiday():
    cal = SHFEBaseMetalsCalendar()
    sched = cal.schedule("2026-09-28", "2026-10-20")
    assert cal.open_at_time(sched, sh("2026-10-07 22:00")) is False  # evening before the first day back
    assert cal.open_at_time(sched, sh("2026-10-08 00:30")) is False
    assert cal.open_at_time(sched, sh("2026-10-08 09:00")) is True
    assert cal.open_at_time(sched, sh("2026-10-08 22:00")) is True  # night session of trading day 2026-10-09
    assert cal.open_at_time(sched, sh("2026-10-09 00:30")) is True
    assert cal.open_at_time(sched, sh("2026-10-09 01:30")) is False
    assert cal.open_at_time(sched, sh("2026-10-10 00:30")) is True  # Friday night runs into Saturday
    assert cal.open_at_time(sched, sh("2026-10-11 22:00")) is False  # no Sunday session
    assert cal.open_at_time(sched, sh("2026-10-12 00:30")) is False
    assert cal.open_at_time(sched, sh("2026-10-13 10:20")) is False
    industrials = SHFEIndustrialsCalendar()
    sched = industrials.schedule("2026-09-28", "2026-10-20")
    assert industrials.open_at_time(sched, sh("2026-10-13 00:30")) is False  # night closed at 23:00


def test_night_session_suspended_in_2020():
    cal = SHFEBaseMetalsCalendar()
    sched = cal.schedule("2020-01-23", "2020-05-08")
    assert times(sched.loc[["2020-01-23"]], ["market_open"]) == ["Wed 01-22 21:00"]
    for day in ["2020-02-03", "2020-02-10", "2020-05-06"]:
        assert times(sched.loc[[day]], ["market_open"])[0].endswith(f"{day[5:]} 09:00")
    assert times(sched.loc[["2020-05-07"]], ["market_open"]) == ["Wed 05-06 21:00"]


@pytest.mark.parametrize(
    "calendar_name, launch_date, first_trading_day",
    [
        ("SHFE_AU", "2013-07-05", "2013-07-08"),
        ("SHFE_CU", "2013-12-20", "2013-12-23"),
        ("SHFE_RB", "2014-12-26", "2014-12-29"),
        ("DCE_P", "2014-07-04", "2014-07-07"),
        ("CZCE_SR", "2014-12-12", "2014-12-15"),
        ("INE_SC", "2018-03-26", "2018-03-27"),
        ("INE_NR", "2019-08-12", "2019-08-13"),
        ("INE_BC", "2020-11-19", "2020-11-20"),
    ],
)
def test_first_night_session(calendar_name: str, launch_date: str, first_trading_day: str) -> None:
    sched = mcal.get_calendar(calendar_name).schedule(launch_date, first_trading_day)

    # The launch date itself has only the day session. That evening belongs to the next trading day.
    assert sched.loc[launch_date, "market_open"] == sh(f"{launch_date} 09:00")
    assert sched.loc[launch_date, "night_close"] == sh(f"{launch_date} 09:00")
    assert sched.loc[first_trading_day, "market_open"] == sh(f"{launch_date} 21:00")


@pytest.mark.parametrize(
    "calendar_name, trading_date, expected_close",
    [
        ("DCE_P", "2014-07-07", "2014-07-05 02:30"),  # Friday evening into Saturday
        ("DCE_P", "2015-05-04", "2015-05-04 09:00"),  # No night after Labour Day
        ("DCE_P", "2015-05-08", "2015-05-08 02:30"),
        ("DCE_P", "2015-05-11", "2015-05-08 23:30"),  # New hours start on Friday
        ("DCE_P", "2019-03-29", "2019-03-28 23:30"),
        ("DCE_P", "2019-04-01", "2019-03-29 23:00"),
        ("CZCE_SR", "2014-12-15", "2014-12-12 23:30"),
        ("CZCE_SR", "2019-12-11", "2019-12-10 23:30"),
        ("CZCE_SR", "2019-12-12", "2019-12-11 23:00"),
        ("CZCE_SR", "2019-12-16", "2019-12-13 23:00"),
    ],
)
def test_historical_night_close(calendar_name: str, trading_date: str, expected_close: str) -> None:
    sched = mcal.get_calendar(calendar_name).schedule(trading_date, trading_date)
    assert sched.loc[trading_date, "night_close"] == sh(expected_close)


def test_dce_is_open_after_midnight_before_the_2015_change() -> None:
    cal = DCENightCalendar()
    sched = cal.schedule("2015-05-08", "2015-05-12")
    assert cal.open_at_time(sched, sh("2015-05-08 02:29"))
    assert not cal.open_at_time(sched, sh("2015-05-08 02:30"))
    assert cal.open_at_time(sched, sh("2015-05-08 23:29"))
    assert not cal.open_at_time(sched, sh("2015-05-08 23:30"))


def test_monday_uses_the_night_close_offset_in_effect() -> None:
    cal = DCENightCalendar()
    # A custom close after midnight can omit the default day offset (zero).
    cal.change_time("night_close", ((None, datetime.time(22), -1), ("2019-04-01", datetime.time(1))))
    sched = cal.schedule("2019-03-25", "2019-04-01")
    assert sched.loc["2019-03-25", "night_close"] == sh("2019-03-22 22:00")
    assert sched.loc["2019-04-01", "night_close"] == sh("2019-03-30 01:00")


def test_first_base_metals_night_closes_on_saturday() -> None:
    sched = SHFEBaseMetalsCalendar().schedule("2013-12-23", "2013-12-23")
    assert sched.loc["2013-12-23", "night_close"] == sh("2013-12-21 01:00")


def test_schedule_tz_argument():
    sched = SHFEBaseMetalsCalendar().schedule("2026-10-27", "2026-10-27", tz="Asia/Shanghai")
    assert sched.iloc[0]["market_open"] == datetime.datetime(2026, 10, 26, 21, tzinfo=SH)


@pytest.mark.parametrize(
    "calendar_name, trading_date",
    [
        ("SHFE_CU", "2024-01-02"),  # Tuesday after New Year's Day (offset=0)
        ("SHFE_AU", "2024-01-02"),  # Tuesday after New Year's Day (offset=0, 02:30 close)
        ("SHFE_RB", "2024-01-02"),  # Tuesday after New Year's Day (offset=-1)
        ("DCE_I", "2024-01-02"),  # Tuesday after New Year's Day (offset=-1)
        ("SHFE_CU", "2026-01-05"),  # Monday after New Year closure (offset=0)
        ("SHFE_RB", "2026-01-05"),  # Monday after New Year closure (offset=-1)
        ("DCE_P", "2015-05-04"),  # Monday after Labour Day during historical offset=0 era
        ("SHFE_CU", "2020-02-03"),  # 2020 night-session suspension start (Monday, offset=0)
        ("SHFE_RB", "2020-05-06"),  # 2020 night-session suspension end (Wednesday, offset=-1)
    ],
)
def test_day_only_night_close_conforms_without_forcing(calendar_name: str, trading_date: str) -> None:
    cal = mcal.get_calendar(calendar_name)
    expected_dt = sh(f"{trading_date} 09:00")

    unforced = cal.schedule(trading_date, trading_date, tz=SH, market_times="all", force_special_times=False)
    without_open = cal.schedule(trading_date, trading_date, tz=SH, start="night_close")
    close_on = cal.get_time_on("night_close", trading_date)

    assert close_on == datetime.time(9, 0, tzinfo=SH)
    assert unforced.loc[trading_date, "market_open"] == expected_dt
    assert unforced.loc[trading_date, "night_close"] == expected_dt
    assert unforced.loc[trading_date, "day_open"] == expected_dt
    assert without_open.loc[trading_date, "night_close"] == expected_dt


@pytest.mark.parametrize(
    "calendar_name, trading_date, expected_time, expected_dt",
    [
        ("SHFE_CU", "2024-01-03", datetime.time(1, 0, tzinfo=SH), "2024-01-03 01:00"),
        ("SHFE_RB", "2024-01-03", datetime.time(23, 0, tzinfo=SH), "2024-01-02 23:00"),
        ("SHFE_CU", "2024-01-08", datetime.time(1, 0, tzinfo=SH), "2024-01-06 01:00"),
        ("SHFE_RB", "2024-01-08", datetime.time(23, 0, tzinfo=SH), "2024-01-05 23:00"),
        ("SHFE_CU", "2020-05-07", datetime.time(1, 0, tzinfo=SH), "2020-05-07 01:00"),
        ("SHFE_RB", "2020-05-07", datetime.time(23, 0, tzinfo=SH), "2020-05-06 23:00"),
    ],
)
def test_regular_and_monday_night_close_preserved_without_forcing(
    calendar_name: str,
    trading_date: str,
    expected_time: datetime.time,
    expected_dt: str,
) -> None:
    cal = mcal.get_calendar(calendar_name)

    unforced = cal.schedule(trading_date, trading_date, tz=SH, market_times="all", force_special_times=False)
    close_on = cal.get_time_on("night_close", trading_date)

    assert close_on == expected_time
    assert unforced.loc[trading_date, "night_close"] == sh(expected_dt)
