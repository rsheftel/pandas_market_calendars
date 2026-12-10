from itertools import chain

import pandas as pd
from zoneinfo import ZoneInfo

from pandas_market_calendars.calendars.asx import ASXExchangeCalendar, ASX24IndexFuturesCalendar, ASX24IRFuturesCalendar


def test_time_zone():
    assert ASXExchangeCalendar().tz == ZoneInfo("Australia/Sydney")


def test_2019_holidays():
    # 2019/01/28 - Australia Day (additional day)
    asx = ASXExchangeCalendar()
    good_dates = asx.valid_days("2019-01-01", "2019-12-31")
    for date in ["2019-01-28"]:
        assert pd.Timestamp(date, tz="UTC") not in good_dates


def test_2021_holidays():
    # 2021/01/26 - Australia Day
    # 2021/12/27 - Christmas (additional day)
    # 2021/12/28 - Boxing Day (additional day)
    asx = ASXExchangeCalendar()
    good_dates = asx.valid_days("2021-01-01", "2021-12-31")
    for date in ["2021-01-26", "2021-12-27", "2021-12-28"]:
        assert pd.Timestamp(date, tz="UTC") not in good_dates


def test_2022_holidays():
    # 2022/01/26 - Australia Day
    # 2022/12/25 - Christmas
    # 2022/12/26 - Boxing Day
    asx = ASXExchangeCalendar()
    good_dates = asx.valid_days("2022-01-01", "2022-12-31")
    for date in ["2022-01-26", "2022-12-25", "2022-12-26"]:
        assert pd.Timestamp(date, tz="UTC") not in good_dates


def test_unique_holidays():
    australia_unique_hols_names = ["QEII_DayOfMourning"]
    australia_unique_hols = {i: {"closed": None, "open": None} for i in australia_unique_hols_names}

    # One-off holiday additions and removals in Australia

    # National Day of Mourning for Her Majesty the Queen
    australia_unique_hols["QEII_DayOfMourning"]["closed"] = [pd.Timestamp("2022-09-22")]

    # Test of closed dates
    asx = ASXExchangeCalendar()
    # get all the closed dates
    closed_days = [australia_unique_hols[k].get("closed") for k in australia_unique_hols]
    good_dates = asx.valid_days("1990-01-01", "2022-12-31")
    for date in chain.from_iterable(closed_days):
        assert pd.Timestamp(date, tz="UTC") not in good_dates

    # Test of open dates
    open_days = [australia_unique_hols[k].get("open") for k in australia_unique_hols]
    open_days = [i for i in open_days if i]
    good_dates = asx.valid_days("1990-01-01", "2022-12-31")
    for date in chain.from_iterable(open_days):
        assert pd.Timestamp(date, tz="UTC") in good_dates


# ---------------------------------------------------------------------------
# ASX 24
#
# A trading day D runs from the previous business day's night session to D's
# day session:
#   market_open   night open, previous business day evening
#   break_start   night close, the following morning
#   break_end     day open on D
#   market_close  day close on D
# SPI 200 (Sydney): night 17:10 - 07:00 (US summer) / 08:00 (US winter),
# day 09:50 - 16:30, early close 14:30.
# Sydney is AEST (UTC+10) from the first Sunday in April, AEDT (UTC+11) from
# the first Sunday in October.
# ---------------------------------------------------------------------------


def _sched(date):
    return ASX24IndexFuturesCalendar().schedule(date, date)


def _row(date):
    sched = _sched(date)
    assert len(sched) == 1, f"{date} is not a trading day"
    return sched.iloc[0]


def _ts(s):
    return pd.Timestamp(s, tz="UTC")


def _assert_row(date, market_open, break_start, break_end, market_close):
    row = _row(date)
    assert row["market_open"] == _ts(market_open)
    assert row["break_start"] == _ts(break_start)
    assert row["break_end"] == _ts(break_end)
    assert row["market_close"] == _ts(market_close)


def test_asx24_instantiates():
    assert ASX24IndexFuturesCalendar() is not None


def test_asx24_good_friday_closed():
    assert _sched("2026-04-03").empty


def test_asx24_easter_monday_closed():
    assert _sched("2026-04-06").empty


def test_asx24_anzac_day_on_weekend():
    # ANZAC Day 2026 is a Saturday. For a weekday ANZAC Day (day session closed,
    # night session still trades) see test_asx24_friday_holiday_day_session_closed.
    assert _sched("2026-04-25").empty


def test_asx24_christmas_closed():
    assert _sched("2026-12-25").empty


def test_asx24_boxing_day_observed_closed():
    # Dec 26 2026 is Saturday -> observed Monday Dec 28
    assert _sched("2026-12-28").empty


def test_asx24_normal_day_hours():
    # Wed 10 June 2026, AEST (UTC+10), US summer time
    _assert_row(
        "2026-06-10",
        market_open="2026-06-09 07:10",  # Tue 17:10 AEST
        break_start="2026-06-09 21:00",  # Wed 07:00 AEST
        break_end="2026-06-09 23:50",  # Wed 09:50 AEST
        market_close="2026-06-10 06:30",  # Wed 16:30 AEST
    )


def test_asx24_christmas_eve_early_close():
    # Dec 24 2026 = AEDT (UTC+11); 14:30 AEDT = 03:30 UTC
    sched = _sched("2026-12-24")
    assert not sched.empty
    assert sched["market_close"].iloc[0] == pd.Timestamp("2026-12-24 03:30:00+00:00")


def test_asx24_new_years_eve_early_close():
    sched = _sched("2026-12-31")
    assert not sched.empty
    assert sched["market_close"].iloc[0] == pd.Timestamp("2026-12-31 03:30:00+00:00")


# ---- Fridays ---------------------------------------------------------------


def test_asx24_friday_row_ends_at_day_close():
    # Fri 12 June 2026: Thursday's night session, then Friday's day session.
    # Nothing after 16:30 Friday belongs to Friday.
    _assert_row(
        "2026-06-12",
        market_open="2026-06-11 07:10",  # Thu 17:10 AEST
        break_start="2026-06-11 21:00",  # Fri 07:00 AEST
        break_end="2026-06-11 23:50",  # Fri 09:50 AEST
        market_close="2026-06-12 06:30",  # Fri 16:30 AEST
    )


def test_asx24_friday_night_belongs_to_monday():
    # Mon 15 June 2026 opens with Friday night's session; the break spans the weekend.
    _assert_row(
        "2026-06-15",
        market_open="2026-06-12 07:10",  # Fri 17:10 AEST
        break_start="2026-06-12 21:00",  # Sat 07:00 AEST
        break_end="2026-06-14 23:50",  # Mon 09:50 AEST
        market_close="2026-06-15 06:30",  # Mon 16:30 AEST
    )


def test_asx24_friday_night_us_winter():
    # Fri 13 Nov 2026, AEDT (UTC+11), US winter: night session runs to 08:00 Saturday.
    _assert_row(
        "2026-11-16",
        market_open="2026-11-13 06:10",  # Fri 17:10 AEDT
        break_start="2026-11-13 21:00",  # Sat 08:00 AEDT
        break_end="2026-11-15 22:50",  # Mon 09:50 AEDT
        market_close="2026-11-16 05:30",  # Mon 16:30 AEDT
    )


def test_asx24_friday_night_before_us_clock_change():
    # US clocks go forward Sun 8 March 2026. Friday night ends on Saturday,
    # still US winter (08:00); Monday night is the first at 07:00.
    assert _row("2026-03-09")["break_start"] == _ts("2026-03-06 21:00")  # Sat 7 Mar 08:00 AEDT
    assert _row("2026-03-10")["break_start"] == _ts("2026-03-09 20:00")  # Tue 10 Mar 07:00 AEDT


def test_asx24_friday_night_before_monday_holiday():
    # King's Birthday, Mon 8 June 2026: day session closed. Friday night's session is
    # the whole of Monday's trade date (zero-length break at the close).
    _assert_row(
        "2026-06-08",
        market_open="2026-06-05 07:10",  # Fri 17:10 AEST
        break_start="2026-06-05 21:00",  # Sat 07:00 AEST
        break_end="2026-06-05 21:00",
        market_close="2026-06-05 21:00",
    )
    # Monday evening's session still runs and opens Tuesday.
    assert _row("2026-06-09")["market_open"] == _ts("2026-06-08 07:10")  # Mon 17:10 AEST


def test_asx24_friday_holiday_day_session_closed():
    # ANZAC Day, Fri 25 April 2025: day session closed. Thursday night's session is
    # Friday's whole trade date, and Friday evening's session opens Monday.
    _assert_row(
        "2025-04-25",
        market_open="2025-04-24 07:10",  # Thu 17:10 AEST
        break_start="2025-04-24 21:00",  # Fri 07:00 AEST
        break_end="2025-04-24 21:00",
        market_close="2025-04-24 21:00",
    )
    assert _row("2025-04-28")["market_open"] == _ts("2025-04-25 07:10")  # Fri 17:10 AEST


def test_asx24_good_friday_thursday_night_to_midnight():
    # Thursday 2 April 2026 night session stops at midnight and belongs to Tue 7 April.
    _assert_row(
        "2026-04-07",
        market_open="2026-04-02 06:10",  # Thu 17:10 AEDT
        break_start="2026-04-02 13:00",  # Fri 00:00 AEDT
        break_end="2026-04-06 23:50",  # Tue 09:50 AEST (DST ended 5 April)
        market_close="2026-04-07 06:30",  # Tue 16:30 AEST
    )


def test_asx24_friday_christmas_eve_no_night_session():
    # Fri 24 Dec 2027: early close and no night session. Christmas (Sat) is observed
    # Mon 27, Boxing Day (Sun) Tue 28, so Wed 29 opens at the day session.
    assert _row("2027-12-24")["market_close"] == _ts("2027-12-24 03:30")  # 14:30 AEDT
    _assert_row(
        "2027-12-29",
        market_open="2027-12-28 22:50",  # Wed 09:50 AEDT
        break_start="2027-12-28 22:50",
        break_end="2027-12-28 22:50",
        market_close="2027-12-29 05:30",  # Wed 16:30 AEDT
    )


def test_asx24_friday_new_years_eve_no_night_session():
    # Fri 31 Dec 2027: early close and no night session. New Year's Day (Sat) is
    # observed Mon 3 Jan, so Tue 4 Jan opens at the day session.
    assert _row("2027-12-31")["market_close"] == _ts("2027-12-31 03:30")  # 14:30 AEDT
    assert _sched("2028-01-03").empty
    assert _row("2028-01-04")["market_open"] == _ts("2028-01-03 22:50")  # Tue 09:50 AEDT


def test_asx24_friday_before_christmas_full_day_no_night_session():
    # Fri 23 Dec 2022 is the last business day before Christmas (Sun). Not Dec 24,
    # so no early close, but still no night session. Next trading day is Wed 28 Dec.
    assert _row("2022-12-23")["market_close"] == _ts("2022-12-23 05:30")  # 16:30 AEDT
    assert _row("2022-12-28")["market_open"] == _ts("2022-12-27 22:50")  # Wed 09:50 AEDT 