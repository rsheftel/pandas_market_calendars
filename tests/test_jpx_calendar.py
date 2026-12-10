import datetime
import os

import pandas as pd
from pandas.testing import assert_index_equal
from zoneinfo import ZoneInfo

from pandas_market_calendars.calendars.jpx import (
    JPXExchangeCalendar,
    OSEIndexFuturesCalendar,
    OSEJGBFuturesCalendar,
    OSEPreciousMetalsFuturesCalendar,
)


def _sched(cal, date):
    return cal.schedule(date, date)


def _is_holiday(cal, date):
    return _sched(cal, date).empty


def _is_trading(cal, date):
    return not _sched(cal, date).empty


def _close(cal, date):
    return _sched(cal, date)["market_close"].iloc[0]


def _open(cal, date):
    return _sched(cal, date)["market_open"].iloc[0]


def test_time_zone():
    assert JPXExchangeCalendar().tz == ZoneInfo("Asia/Tokyo")
    assert JPXExchangeCalendar().name == "JPX"


def test_2017_jpx_holidays():
    jpx_calendar = JPXExchangeCalendar()

    # holidays we expect
    holidays_2017 = [
        pd.Timestamp("2017-01-01", tz="UTC"),
        pd.Timestamp("2017-01-02", tz="UTC"),
        pd.Timestamp("2017-01-03", tz="UTC"),
        pd.Timestamp("2017-01-09", tz="UTC"),
        pd.Timestamp("2017-02-11", tz="UTC"),
        pd.Timestamp("2017-03-20", tz="UTC"),
        pd.Timestamp("2017-04-29", tz="UTC"),
        pd.Timestamp("2017-05-03", tz="UTC"),
        pd.Timestamp("2017-05-04", tz="UTC"),
        pd.Timestamp("2017-05-05", tz="UTC"),
        pd.Timestamp("2017-07-17", tz="UTC"),
        pd.Timestamp("2017-08-11", tz="UTC"),
        pd.Timestamp("2017-09-23", tz="UTC"),
        pd.Timestamp("2017-10-09", tz="UTC"),
        pd.Timestamp("2017-11-03", tz="UTC"),
        pd.Timestamp("2017-11-23", tz="UTC"),
        pd.Timestamp("2017-12-23", tz="UTC"),
        pd.Timestamp("2017-12-31", tz="UTC"),
    ]

    valid_days = jpx_calendar.valid_days(pd.Timestamp("2017-01-01"), pd.Timestamp("2017-12-31"))
    for session_label in holidays_2017:
        assert session_label not in valid_days


def test_2018_jpx_holidays():
    jpx_calendar = JPXExchangeCalendar()

    # holidays we expect
    holidays_2018 = [
        pd.Timestamp("2018-01-01", tz="UTC"),
        pd.Timestamp("2018-01-02", tz="UTC"),
        pd.Timestamp("2018-01-03", tz="UTC"),
        pd.Timestamp("2018-01-08", tz="UTC"),
        pd.Timestamp("2018-02-12", tz="UTC"),
        pd.Timestamp("2018-03-21", tz="UTC"),
        pd.Timestamp("2018-04-30", tz="UTC"),
        pd.Timestamp("2018-05-03", tz="UTC"),
        pd.Timestamp("2018-05-04", tz="UTC"),
        pd.Timestamp("2018-05-05", tz="UTC"),
        pd.Timestamp("2018-07-16", tz="UTC"),
        pd.Timestamp("2018-08-11", tz="UTC"),
        pd.Timestamp("2018-09-17", tz="UTC"),
        pd.Timestamp("2018-09-24", tz="UTC"),
        pd.Timestamp("2018-10-08", tz="UTC"),
        pd.Timestamp("2018-11-03", tz="UTC"),
        pd.Timestamp("2018-11-23", tz="UTC"),
        pd.Timestamp("2018-12-24", tz="UTC"),
        pd.Timestamp("2018-12-31", tz="UTC"),
    ]

    valid_days = jpx_calendar.valid_days(pd.Timestamp("2018-01-01"), pd.Timestamp("2018-12-31"))
    for session_label in holidays_2018:
        assert session_label not in valid_days


def test_jpx_2019_holidays():
    jpx_calendar = JPXExchangeCalendar()

    # holidays we expect in 2019 (calendar changes for new Emperor)
    holidays_2019 = [
        pd.Timestamp("2019-01-01", tz="UTC"),
        pd.Timestamp("2019-01-02", tz="UTC"),
        pd.Timestamp("2019-01-03", tz="UTC"),
        pd.Timestamp("2019-01-14", tz="UTC"),
        pd.Timestamp("2019-02-11", tz="UTC"),
        pd.Timestamp("2019-03-21", tz="UTC"),
        pd.Timestamp("2019-04-29", tz="UTC"),
        pd.Timestamp("2019-04-30", tz="UTC"),
        pd.Timestamp("2019-05-01", tz="UTC"),
        pd.Timestamp("2019-05-02", tz="UTC"),
        pd.Timestamp("2019-05-03", tz="UTC"),
        pd.Timestamp("2019-05-04", tz="UTC"),
        pd.Timestamp("2019-05-06", tz="UTC"),
        pd.Timestamp("2019-07-15", tz="UTC"),
        pd.Timestamp("2019-08-12", tz="UTC"),
        pd.Timestamp("2019-09-16", tz="UTC"),
        pd.Timestamp("2019-09-23", tz="UTC"),
        pd.Timestamp("2019-10-14", tz="UTC"),
        pd.Timestamp("2019-10-22", tz="UTC"),
        pd.Timestamp("2019-11-04", tz="UTC"),
        pd.Timestamp("2019-11-23", tz="UTC"),
        pd.Timestamp("2019-12-31", tz="UTC"),
    ]

    valid_days = jpx_calendar.valid_days(pd.Timestamp("2019-01-01"), pd.Timestamp("2019-12-31"))
    for session_label in holidays_2019:
        assert session_label not in valid_days


def test_jpx_2020_holidays():
    jpx_calendar = JPXExchangeCalendar()

    # holidays we expect in 2020 (calendar changes for Olympics)
    holidays_2020 = [
        pd.Timestamp("2020-01-01", tz="UTC"),
        pd.Timestamp("2020-01-02", tz="UTC"),
        pd.Timestamp("2020-01-03", tz="UTC"),
        pd.Timestamp("2020-01-13", tz="UTC"),
        pd.Timestamp("2020-02-11", tz="UTC"),
        pd.Timestamp("2020-02-24", tz="UTC"),  # from 2/23
        pd.Timestamp("2020-03-20", tz="UTC"),
        pd.Timestamp("2020-04-29", tz="UTC"),
        pd.Timestamp("2020-05-03", tz="UTC"),
        pd.Timestamp("2020-05-04", tz="UTC"),
        pd.Timestamp("2020-05-05", tz="UTC"),
        pd.Timestamp("2020-07-23", tz="UTC"),  # sea day
        pd.Timestamp("2020-07-24", tz="UTC"),  # sports day
        pd.Timestamp("2020-08-10", tz="UTC"),  # mountain day
        pd.Timestamp("2020-09-21", tz="UTC"),
        pd.Timestamp("2020-09-22", tz="UTC"),
        pd.Timestamp("2020-10-01", tz="UTC"),  # Trading system failure
        pd.Timestamp("2020-11-03", tz="UTC"),
        pd.Timestamp("2020-11-23", tz="UTC"),
        pd.Timestamp("2020-12-31", tz="UTC"),
    ]

    valid_days = jpx_calendar.valid_days(pd.Timestamp("2020-01-01"), pd.Timestamp("2020-12-31"))
    for session_label in holidays_2020:
        assert session_label not in valid_days


def test_jpx_2021_holidays():
    jpx_calendar = JPXExchangeCalendar()

    # holidays we expect in 2021 (regular calendar generation resumed)
    holidays_2021 = [
        pd.Timestamp("2021-01-01", tz="UTC"),
        pd.Timestamp("2021-01-02", tz="UTC"),
        pd.Timestamp("2021-01-03", tz="UTC"),
        pd.Timestamp("2021-01-11", tz="UTC"),
        pd.Timestamp("2021-02-11", tz="UTC"),
        pd.Timestamp("2021-02-23", tz="UTC"),
        pd.Timestamp("2021-03-20", tz="UTC"),
        pd.Timestamp("2021-04-29", tz="UTC"),
        pd.Timestamp("2021-05-03", tz="UTC"),
        pd.Timestamp("2021-05-04", tz="UTC"),
        pd.Timestamp("2021-05-05", tz="UTC"),
        pd.Timestamp("2021-07-22", tz="UTC"),  # Marine day shift for COVID
        pd.Timestamp("2021-07-23", tz="UTC"),  # Sports day shift for COVID
        pd.Timestamp("2021-08-08", tz="UTC"),  # Mountain day shift for COVID
        pd.Timestamp("2021-08-09", tz="UTC"),  # Mountain day shift for COVID
        pd.Timestamp("2021-09-20", tz="UTC"),
        pd.Timestamp("2021-09-23", tz="UTC"),
        pd.Timestamp("2021-11-03", tz="UTC"),
        pd.Timestamp("2021-11-23", tz="UTC"),
        pd.Timestamp("2021-12-31", tz="UTC"),
    ]

    valid_days = jpx_calendar.valid_days(pd.Timestamp("2021-01-01"), pd.Timestamp("2021-12-31"))
    for session_label in holidays_2021:
        assert session_label not in valid_days


def test_jpx_closes_at_lunch():
    jpx_calendar = JPXExchangeCalendar()
    jpx_schedule = jpx_calendar.schedule(
        start_date=datetime.datetime(2015, 1, 14, tzinfo=ZoneInfo("Asia/Tokyo")),
        end_date=datetime.datetime(2015, 1, 16, tzinfo=ZoneInfo("Asia/Tokyo")),
    )

    assert jpx_calendar.open_at_time(
        schedule=jpx_schedule,
        timestamp=datetime.datetime(2015, 1, 14, 11, 0, tzinfo=ZoneInfo("Asia/Tokyo")),
    )

    assert not jpx_calendar.open_at_time(
        schedule=jpx_schedule,
        timestamp=datetime.datetime(2015, 1, 14, 12, 0, tzinfo=ZoneInfo("Asia/Tokyo")),
    )


def test_jpx_correctly_counts_jpx_autumn_equinox():
    jpx_calendar = JPXExchangeCalendar()
    jpx_schedule = jpx_calendar.schedule(start_date="2016-09-01", end_date="2019-09-30")
    assert pd.Timestamp("2016-09-22") not in jpx_schedule.index
    assert pd.Timestamp("2016-09-23") in jpx_schedule.index

    assert pd.Timestamp("2017-09-23") not in jpx_schedule.index  # EQUINOX Saturday
    assert pd.Timestamp("2017-09-24") not in jpx_schedule.index  # Sunday
    assert pd.Timestamp("2017-09-25") in jpx_schedule.index  # Monday

    assert pd.Timestamp("2018-09-22") not in jpx_schedule.index  # Saturday
    assert pd.Timestamp("2018-09-23") not in jpx_schedule.index  # EQUINOX Sunday
    assert pd.Timestamp("2018-09-24") not in jpx_schedule.index  # Equinox OBS

    assert pd.Timestamp("2019-09-22") not in jpx_schedule.index  # Sunday
    assert pd.Timestamp("2019-09-23") not in jpx_schedule.index  # EQUINOX
    assert pd.Timestamp("2019-09-24") in jpx_schedule.index  # Monday


def test_jpx_correctly_counts_jpx_vernal_equinox():
    jpx_calendar = JPXExchangeCalendar()
    jpx_schedule = jpx_calendar.schedule(start_date="2017-03-01", end_date="2019-09-30")

    assert pd.Timestamp("2017-03-20") not in jpx_schedule.index
    assert pd.Timestamp("2017-03-21") in jpx_schedule.index

    assert pd.Timestamp("2018-03-21") not in jpx_schedule.index

    assert pd.Timestamp("2019-03-21") not in jpx_schedule.index
    assert pd.Timestamp("2019-03-20") in jpx_schedule.index


def test_jpx_trading_days_since_1949(request):
    """
    Perform a full comparison of all known weekday trading days from 1949-05-16 to 2019-05-31 and
    make sure that it matches.
    """
    # get the expected dates from the csv file
    expected = pd.read_csv(
        os.path.join(request.fspath.dirname, "data", "jpx_open_weekdays_since_1949.csv"),
        index_col=0,
        parse_dates=True,
    ).index
    expected.name = None

    # calculated expected going direct to the underlying regular and ad_hoc calendars
    jpx_calendar = JPXExchangeCalendar()
    start_date = expected[0]
    end_date = expected[-1]
    reg_holidays = jpx_calendar.regular_holidays.holidays(start_date, end_date)
    adhoc_dates = (dt.tz_localize(None) for dt in jpx_calendar.adhoc_holidays)
    adhoc_index = pd.DatetimeIndex(adhoc_dates).sort_values()
    slice_locs = adhoc_index.slice_locs(start_date, end_date)
    adhoc_holidays = adhoc_index[slice_locs[0] : slice_locs[1]]
    holidays = reg_holidays
    holidays = holidays.append(adhoc_holidays)
    holidays = holidays.sort_values().unique()
    day_generator = pd.offsets.CustomBusinessDay(holidays=holidays)
    actual = pd.date_range(start_date, end_date, freq=day_generator)

    assert_index_equal(expected, actual)


def test_jpx_change_in_market_close():
    """
    The market close of Japan changed from 3:00 PM to 3:30 PM on November 5, 2024, make sure the
    calendar reflects this change.
    """
    jpx_calendar = JPXExchangeCalendar()
    jpx_schedule = jpx_calendar.schedule(start_date="2024-10-28", end_date="2024-11-08")

    business_dates_before_change = [
        "2024-10-28",
        "2024-10-29",
        "2024-10-30",
        "2024-10-31",
        "2024-11-01",
    ]

    business_dates_after_change = [
        "2024-11-05",
        "2024-11-06",
        "2024-11-07",
        "2024-11-08",
    ]

    for date in business_dates_before_change:
        assert jpx_schedule.loc[date, "market_close"] == pd.Timestamp(f"{date} 15:00", tz="Asia/Tokyo")

    for date in business_dates_after_change:
        assert jpx_schedule.loc[date, "market_close"] == pd.Timestamp(f"{date} 15:30", tz="Asia/Tokyo")


# ---------------------------------------------------------------------------
# OSE Index Futures
# ---------------------------------------------------------------------------


def test_ose_index_instantiates():
    assert OSEIndexFuturesCalendar() is not None


def test_ose_index_showa_day():
    assert _is_holiday(OSEIndexFuturesCalendar(), "2026-04-29")


def test_ose_index_golden_week():
    cal = OSEIndexFuturesCalendar()
    assert _is_holiday(cal, "2026-05-03")  # Constitution Day
    assert _is_holiday(cal, "2026-05-04")  # Greenery Day
    assert _is_holiday(cal, "2026-05-05")  # Children's Day


def test_ose_index_new_year():
    cal = OSEIndexFuturesCalendar()
    assert _is_holiday(cal, "2026-01-01")
    assert _is_holiday(cal, "2026-01-02")  # Jan 2-3 closed by convention
    assert _is_holiday(cal, "2026-01-03")


def test_ose_index_normal_hours():
    sched = _sched(OSEIndexFuturesCalendar(), "2026-03-10")
    # open: 08:45 JST = 23:45 UTC prev day
    assert _open(OSEIndexFuturesCalendar(), "2026-03-10") == pd.Timestamp("2026-03-09 23:45:00+00:00")
    # close: 06:00 JST next day = 21:00 UTC same row
    assert _close(OSEIndexFuturesCalendar(), "2026-03-10") == pd.Timestamp("2026-03-10 21:00:00+00:00")
    # break: 15:45-17:00 JST = 06:45-08:00 UTC
    assert sched["break_start"].iloc[0] == pd.Timestamp("2026-03-10 06:45:00+00:00")
    assert sched["break_end"].iloc[0] == pd.Timestamp("2026-03-10 08:00:00+00:00")


# ---------------------------------------------------------------------------
# OSE JGB Futures
# ---------------------------------------------------------------------------


def test_ose_jgb_instantiates():
    assert OSEJGBFuturesCalendar() is not None


def test_ose_jgb_holiday():
    assert _is_holiday(OSEJGBFuturesCalendar(), "2026-01-01")


# A trading day starts with the previous business day's night session:
#   market_open = night open, break_start = night close, break_end = day open, market_close = day close.
# JST = UTC+9. The lunch break is not modelled.


def _jgb_row(date):
    sched = _sched(OSEJGBFuturesCalendar(), date)
    assert len(sched) == 1, f"{date} is not a trading day"
    return sched.iloc[0]


def _assert_jgb(date, market_open, break_start, break_end, market_close):
    row = _jgb_row(date)
    assert row["market_open"] == pd.Timestamp(market_open, tz="UTC")
    assert row["break_start"] == pd.Timestamp(break_start, tz="UTC")
    assert row["break_end"] == pd.Timestamp(break_end, tz="UTC")
    assert row["market_close"] == pd.Timestamp(market_close, tz="UTC")


def test_ose_jgb_normal_hours():
    # Tue 10 Mar 2026: Monday's night session 15:30 - 06:00, then 08:45 - 15:02
    _assert_jgb(
        "2026-03-10",
        market_open="2026-03-09 06:30",  # Mon 15:30 JST
        break_start="2026-03-09 21:00",  # Tue 06:00 JST
        break_end="2026-03-09 23:45",  # Tue 08:45 JST
        market_close="2026-03-10 06:02",  # Tue 15:02 JST
    )


def test_ose_jgb_friday_night_belongs_to_monday():
    _assert_jgb(
        "2026-03-09",
        market_open="2026-03-06 06:30",  # Fri 15:30 JST
        break_start="2026-03-06 21:00",  # Sat 06:00 JST
        break_end="2026-03-08 23:45",  # Mon 08:45 JST
        market_close="2026-03-09 06:02",  # Mon 15:02 JST
    )


def test_ose_jgb_night_session_before_holidays():
    # Golden Week: Friday 1 May's night session belongs to Thursday 7 May.
    _assert_jgb(
        "2026-05-07",
        market_open="2026-05-01 06:30",  # Fri 15:30 JST
        break_start="2026-05-01 21:00",  # Sat 06:00 JST
        break_end="2026-05-06 23:45",  # Thu 08:45 JST
        market_close="2026-05-07 06:02",  # Thu 15:02 JST
    )


def test_ose_jgb_year_end_night_session_belongs_to_new_year():
    # The last business day's night session runs as normal and starts the first trading day of the year.
    _assert_jgb(
        "2027-01-04",
        market_open="2026-12-30 06:30",  # Wed 30 Dec 15:30 JST
        break_start="2026-12-30 21:00",  # Thu 31 Dec 06:00 JST
        break_end="2027-01-03 23:45",  # Mon 4 Jan 08:45 JST
        market_close="2027-01-04 06:02",  # Mon 4 Jan 15:02 JST
    )
    # 2012 (TSE): last trading day Fri 28 Dec, evening session 15:30 - 23:30.
    _assert_jgb(
        "2013-01-04",
        market_open="2012-12-28 06:30",  # Fri 28 Dec 15:30 JST
        break_start="2012-12-28 14:30",  # Fri 28 Dec 23:30 JST
        break_end="2013-01-03 23:45",  # Fri 4 Jan 08:45 JST
        market_close="2013-01-04 06:02",  # Fri 4 Jan 15:02 JST
    )


def test_ose_jgb_no_night_session_j_gate_3_migration():
    # Night session of Fri 17 Sep 2021 not held; Tue 21 Sep opens at 08:45.
    assert _open(OSEJGBFuturesCalendar(), "2021-09-21") == pd.Timestamp("2021-09-20 23:45", tz="UTC")


def test_ose_jgb_before_evening_session():
    # Until 18 Sep 2000: day session only, 09:00 - 15:00 (lunch break not modelled).
    _assert_jgb(
        "1999-06-15",
        market_open="1999-06-15 00:00",
        break_start="1999-06-15 00:00",
        break_end="1999-06-15 00:00",
        market_close="1999-06-15 06:00",
    )


def test_ose_jgb_evening_session_to_1800():
    _assert_jgb(
        "2005-06-15",
        market_open="2005-06-14 06:30",  # Tue 15:30 JST
        break_start="2005-06-14 09:00",  # Tue 18:00 JST
        break_end="2005-06-15 00:00",  # Wed 09:00 JST
        market_close="2005-06-15 06:00",  # Wed 15:00 JST
    )


def test_ose_jgb_evening_session_to_2330():
    # From 21 Nov 2011: day 08:45 - 15:02, evening to 23:30.
    _assert_jgb(
        "2012-06-13",
        market_open="2012-06-12 06:30",  # Tue 15:30 JST
        break_start="2012-06-12 14:30",  # Tue 23:30 JST
        break_end="2012-06-12 23:45",  # Wed 08:45 JST
        market_close="2012-06-13 06:02",  # Wed 15:02 JST
    )


def test_ose_jgb_night_session_close_history():
    assert _jgb_row("2015-06-17")["break_start"] == pd.Timestamp("2015-06-16 18:00", tz="UTC")  # 03:00 JST
    assert _jgb_row("2018-06-13")["break_start"] == pd.Timestamp("2018-06-12 20:30", tz="UTC")  # 05:30 JST
    assert _jgb_row("2022-06-15")["break_start"] == pd.Timestamp("2022-06-14 21:00", tz="UTC")  # 06:00 JST


def test_ose_jgb_new_hours_start_with_that_evenings_session():
    # Night session extended to 05:30 from 19 Jul 2016. Friday 15 Jul's session still
    # ran to 03:00 and belongs to Tue 19 Jul; Tue 19 Jul's own session runs to 05:30.
    assert _jgb_row("2016-07-19")["break_start"] == pd.Timestamp("2016-07-15 18:00", tz="UTC")  # Sat 03:00 JST
    assert _jgb_row("2016-07-20")["break_start"] == pd.Timestamp("2016-07-19 20:30", tz="UTC")  # Wed 05:30 JST


def test_ose_precious_instantiates():
    assert OSEPreciousMetalsFuturesCalendar() is not None


def test_ose_precious_showa_day_closed():
    assert OSEPreciousMetalsFuturesCalendar().schedule("2026-04-29", "2026-04-29").empty


def test_ose_precious_normal_hours():
    sched = OSEPreciousMetalsFuturesCalendar().schedule("2026-03-10", "2026-03-10")
    assert sched["market_open"].iloc[0] == pd.Timestamp("2026-03-09 23:45:00+00:00")
    assert sched["market_close"].iloc[0] == pd.Timestamp("2026-03-10 21:00:00+00:00") 