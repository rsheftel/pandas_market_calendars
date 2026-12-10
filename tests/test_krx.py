"""
Tests for KRX derivatives calendars.
"""

import pandas as pd
import pytest
import warnings

from pandas_market_calendars.calendars.krx import (
    KRXEquityIndexFuturesCalendar,
    KRXGovernmentBondFuturesCalendar,
    KRXGovernmentBondDayOnlyFuturesCalendar,
    KRXFXFuturesCalendar,
)


def _sched(cal, date):
    return cal.schedule(date, date)


def _assert_row(cal, date, market_open, break_start, break_end, market_close):
    sched = _sched(cal, date)
    assert len(sched) == 1, f"{date} is not a trading day"
    row = sched.iloc[0]
    assert row["market_open"] == pd.Timestamp(market_open, tz="UTC")
    assert row["break_start"] == pd.Timestamp(break_start, tz="UTC")
    assert row["break_end"] == pd.Timestamp(break_end, tz="UTC")
    assert row["market_close"] == pd.Timestamp(market_close, tz="UTC")


# ---------------------------------------------------------------------------
# Equity Index Futures (KOSPI 200)
# ---------------------------------------------------------------------------


def test_krx_equity_instantiates():
    assert KRXEquityIndexFuturesCalendar() is not None


def test_krx_equity_samil_day_closed():
    assert _sched(KRXEquityIndexFuturesCalendar(), "2026-03-01").empty


def test_krx_equity_chuseok_closed():
    assert _sched(KRXEquityIndexFuturesCalendar(), "2026-09-24").empty


def test_krx_equity_year_end_closed():
    assert _sched(KRXEquityIndexFuturesCalendar(), "2026-12-31").empty


def test_krx_equity_normal_hours():
    # KST = UTC+9, no DST
    sched = _sched(KRXEquityIndexFuturesCalendar(), "2026-03-10")
    assert sched["market_open"].iloc[0] == pd.Timestamp("2026-03-10 00:00:00+00:00")
    assert sched["break_start"].iloc[0] == pd.Timestamp("2026-03-10 06:45:00+00:00")
    assert sched["break_end"].iloc[0] == pd.Timestamp("2026-03-10 09:00:00+00:00")
    assert sched["market_close"].iloc[0] == pd.Timestamp("2026-03-10 20:00:00+00:00")


# ---------------------------------------------------------------------------
# Government Bond Futures (KTB)
#
# 3Y / 10Y: a trading day starts with the previous business day's night session
# (from 9 Jun 2025): market_open = night open, break_start = night close,
# break_end = day open, market_close = day close. Day-only days have a
# zero-length break at the open. KST = UTC+9.
# ---------------------------------------------------------------------------


def test_krx_bond_instantiates():
    assert KRXGovernmentBondFuturesCalendar() is not None


def test_krx_bond_liberation_day_closed():
    assert _sched(KRXGovernmentBondFuturesCalendar(), "2026-08-15").empty


def test_krx_bond_normal_hours():
    # Tue 10 Mar 2026: Monday's night session 18:00 - 06:00, then 08:45 - 15:45
    _assert_row(
        KRXGovernmentBondFuturesCalendar(),
        "2026-03-10",
        market_open="2026-03-09 09:00",  # Mon 18:00 KST
        break_start="2026-03-09 21:00",  # Tue 06:00 KST
        break_end="2026-03-09 23:45",  # Tue 08:45 KST
        market_close="2026-03-10 06:45",  # Tue 15:45 KST
    )


def test_krx_bond_friday_night_belongs_to_monday():
    _assert_row(
        KRXGovernmentBondFuturesCalendar(),
        "2026-03-09",
        market_open="2026-03-06 09:00",  # Fri 18:00 KST
        break_start="2026-03-06 21:00",  # Sat 06:00 KST
        break_end="2026-03-08 23:45",  # Mon 08:45 KST
        market_close="2026-03-09 06:45",  # Mon 15:45 KST
    )


def test_krx_bond_no_night_session_before_june_2025():
    # 2017: day session only, 09:00 - 15:45
    _assert_row(
        KRXGovernmentBondFuturesCalendar(),
        "2017-03-14",
        market_open="2017-03-14 00:00",
        break_start="2017-03-14 00:00",
        break_end="2017-03-14 00:00",
        market_close="2017-03-14 06:45",
    )


def test_krx_bond_night_session_starts_9_june_2025():
    cal = KRXGovernmentBondFuturesCalendar()
    # The first night session runs on the evening of 9 Jun, so 9 Jun itself is day-only.
    assert _sched(cal, "2025-06-09")["market_open"].iloc[0] == pd.Timestamp("2025-06-09 00:00", tz="UTC")
    _assert_row(
        cal,
        "2025-06-10",
        market_open="2025-06-09 09:00",  # Mon 18:00 KST
        break_start="2025-06-09 21:00",  # Tue 06:00 KST
        break_end="2025-06-10 00:00",  # Tue 09:00 KST
        market_close="2025-06-10 06:45",  # Tue 15:45 KST
    )


def test_krx_bond_day_open_0845_from_27_october_2025():
    _assert_row(
        KRXGovernmentBondFuturesCalendar(),
        "2025-10-27",
        market_open="2025-10-24 09:00",  # Fri 18:00 KST
        break_start="2025-10-24 21:00",  # Sat 06:00 KST
        break_end="2025-10-26 23:45",  # Mon 08:45 KST
        market_close="2025-10-27 06:45",  # Mon 15:45 KST
    )
    assert _sched(KRXGovernmentBondFuturesCalendar(), "2025-10-24")["break_end"].iloc[0] == pd.Timestamp(
        "2025-10-24 00:00", tz="UTC"
    )  # 09:00 KST the Friday before


def test_krx_bond_5y_30y_day_session_only():
    cal = KRXGovernmentBondDayOnlyFuturesCalendar()
    _assert_row(
        cal,
        "2026-03-10",
        market_open="2026-03-09 23:45",  # 08:45 KST
        break_start="2026-03-09 23:45",
        break_end="2026-03-09 23:45",
        market_close="2026-03-10 06:45",  # 15:45 KST
    )
    assert _sched(cal, "2025-10-24")["market_open"].iloc[0] == pd.Timestamp("2025-10-24 00:00", tz="UTC")  # 09:00


# ---------------------------------------------------------------------------
# FX Futures (USD/KRW)
# ---------------------------------------------------------------------------


def test_krx_fx_instantiates():
    assert KRXFXFuturesCalendar() is not None


def test_krx_fx_national_foundation_day_closed():
    assert _sched(KRXFXFuturesCalendar(), "2026-10-03").empty


def test_krx_fx_day_session_only():
    # No night session — close is 15:30 KST = 06:30 UTC same day
    sched = _sched(KRXFXFuturesCalendar(), "2026-03-10")
    assert sched["market_open"].iloc[0] == pd.Timestamp("2026-03-10 00:00:00+00:00")
    assert sched["market_close"].iloc[0] == pd.Timestamp("2026-03-10 06:30:00+00:00")
    assert "break_start" not in sched.columns 