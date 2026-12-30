import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from pandas_market_calendars import get_calendar
from pandas_market_calendars.calendars.bse import BSEClosedDay, BSEExchangeCalendar, NSEClosedDay, NSEExchangeCalendar


def test_time_zone():
    assert BSEExchangeCalendar().tz == ZoneInfo("Asia/Calcutta")
    assert BSEExchangeCalendar().name == "BSE"
    assert NSEExchangeCalendar().tz == ZoneInfo("Asia/Calcutta")
    assert NSEExchangeCalendar().name == "NSE"


def test_holidays():
    bse_calendar = BSEExchangeCalendar()

    trading_days = bse_calendar.valid_days(pd.Timestamp("1997-01-01"), pd.Timestamp("2027-12-31"))
    for session_label in BSEClosedDay:
        assert session_label not in trading_days

    nse_calendar = NSEExchangeCalendar()
    nse_trading_days = nse_calendar.valid_days(pd.Timestamp("1997-01-01"), pd.Timestamp("2027-12-31"))
    for session_label in NSEClosedDay:
        assert session_label not in nse_trading_days

    assert pd.Timestamp("2024-05-20", tz="UTC") not in bse_calendar.valid_days("2024-05-17", "2024-05-21")
    assert pd.Timestamp("2024-05-20", tz="UTC") not in nse_calendar.valid_days("2024-05-17", "2024-05-21")

    # 2020 Id-ul-Fitr; Bakri Id fell on Saturday 1 August
    assert pd.Timestamp("2020-05-25", tz="UTC") not in bse_calendar.valid_days("2020-05-22", "2020-05-26")
    assert pd.Timestamp("2020-07-31", tz="UTC") in bse_calendar.valid_days("2020-07-30", "2020-08-03")

    # Special (non-scheduled) trading holidays
    assert pd.Timestamp("2024-01-22", tz="UTC") not in bse_calendar.valid_days("2024-01-19", "2024-01-23")
    assert pd.Timestamp("2024-11-20", tz="UTC") not in bse_calendar.valid_days("2024-11-18", "2024-11-21")
    assert pd.Timestamp("2026-01-15", tz="UTC") not in bse_calendar.valid_days("2026-01-13", "2026-01-16")
    assert pd.Timestamp("2026-01-15", tz="UTC") not in nse_calendar.valid_days("2026-01-13", "2026-01-16")


def test_2027_holidays():
    # NSE circular NSE/CMTR/78111 and BSE notice 20261222-8, both dated 2026-12-22, list the same weekday holidays.
    holidays = [
        "2027-01-26",  # Tue, Republic Day
        "2027-03-10",  # Wed, Id-Ul-Fitr
        "2027-03-22",  # Mon, Holi
        "2027-03-26",  # Fri, Good Friday
        "2027-04-14",  # Wed, Dr. Baba Saheb Ambedkar Jayanti
        "2027-04-15",  # Thu, Shri Ram Navami
        "2027-04-19",  # Mon, Shri Mahavir Jayanti
        "2027-05-17",  # Mon, Bakri Id
        "2027-06-16",  # Wed, Muharram
        "2027-10-29",  # Fri, Diwali Laxmi Pujan
    ]
    weekdays = pd.bdate_range("2027-01-01", "2027-12-31", tz="UTC")
    assert len(weekdays) == 261

    for calendar in (BSEExchangeCalendar(), NSEExchangeCalendar()):
        sessions = calendar.schedule("2027-01-01", "2027-12-31").index.tz_localize("UTC")

        assert len(sessions) == 251
        assert weekdays.difference(sessions).strftime("%Y-%m-%d").tolist() == holidays


def test_bse_closed_on_diwali_laxmi_pujan():
    bse_calendar = BSEExchangeCalendar()

    # Only the evening Muhurat session is held on these days
    for date in ("2014-10-23", "2015-11-11", "2017-10-19", "2018-11-07"):
        assert bse_calendar.schedule(date, date).empty

    # The days before are normal sessions
    for date in ("2014-10-22", "2015-11-10", "2017-10-18", "2018-11-06"):
        assert len(bse_calendar.schedule(date, date)) == 1


def test_weekend_sessions():
    # Each day has a BSE bhavcopy whose closes are the PREVCLOSE of the next session, e.g.
    # https://www.bseindia.com/download/BhavCopy/Equity/EQ010220_CSV.ZIP
    expected = {
        "2006-04-29": ("10:30", "13:30"),
        "2006-06-25": ("10:30", "11:30"),
        "2010-02-06": ("11:00", "12:30"),
        "2012-01-07": ("11:15", "12:45"),
        "2012-03-03": ("11:15", "12:45"),
        "2012-04-28": ("11:15", "12:45"),
        "2012-09-08": ("11:15", "12:45"),
        "2013-05-11": ("11:15", "12:45"),
        "2014-03-22": ("11:15", "12:45"),
        "2015-02-28": ("09:15", "15:30"),
        "2020-02-01": ("09:15", "15:30"),
        "2024-01-20": ("09:15", "15:30"),
        "2024-03-02": ("09:15", "12:30"),
        "2024-05-18": ("09:15", "12:30"),
        "2025-02-01": ("09:15", "15:30"),
        "2026-02-01": ("09:15", "15:30"),
    }
    schedule = BSEExchangeCalendar().schedule("1997-01-01", "2027-12-31", tz="Asia/Calcutta", interruptions=True)
    weekend = schedule[schedule.index.day_of_week >= 5]
    times = weekend[["market_open", "market_close"]].apply(lambda column: column.dt.strftime("%H:%M"))
    assert (
        dict(zip(weekend.index.strftime("%Y-%m-%d"), times.itertuples(index=False, name=None), strict=True)) == expected
    )

    # Trading moved to the disaster recovery site between two parts of the session
    breaks = schedule.dropna(subset="interruption_start_1")
    assert breaks.index.strftime("%Y-%m-%d").tolist() == ["2024-03-02", "2024-05-18"]
    assert set(breaks["interruption_start_1"].dt.strftime("%H:%M")) == {"10:00"}
    assert set(breaks["interruption_end_1"].dt.strftime("%H:%M")) == {"11:30"}


def test_bse_and_nse_aliases_are_separate_calendars():
    assert get_calendar("BSE").name == "BSE"
    assert get_calendar("XBOM").name == "BSE"
    assert get_calendar("NSE").name == "NSE"
    assert get_calendar("XNSE").name == "NSE"
    assert get_calendar("XNSE").name != get_calendar("BSE").name

    assert pd.Timestamp("2024-05-20", tz="UTC") not in get_calendar("XBOM").valid_days("2024-05-17", "2024-05-21")
    assert pd.Timestamp("2024-05-20", tz="UTC") not in get_calendar("XNSE").valid_days("2024-05-17", "2024-05-21")


def test_open_close_time():
    bse_calendar = BSEExchangeCalendar()
    india_time_zone = ZoneInfo("Asia/Calcutta")

    bse_schedule = bse_calendar.schedule(
        start_date=datetime.datetime(2015, 1, 14, tzinfo=india_time_zone),
        end_date=datetime.datetime(2015, 1, 16, tzinfo=india_time_zone),
    )

    assert bse_calendar.open_at_time(
        schedule=bse_schedule,
        timestamp=datetime.datetime(2015, 1, 14, 11, 0, tzinfo=india_time_zone),
    )

    with pytest.raises(ValueError):
        bse_calendar.open_at_time(
            schedule=bse_schedule,
            timestamp=datetime.datetime(2015, 1, 9, 12, 0, tzinfo=india_time_zone),
        )
