from zoneinfo import ZoneInfo

import pandas as pd
import pytest

import pandas_market_calendars as mcal


def test_hose_aliases_and_time_zone():
    for alias in ("HOSE", "XSTC"):
        hose = mcal.get_calendar(alias)
        assert hose.name == "HOSE"
        assert hose.tz == ZoneInfo("Asia/Ho_Chi_Minh")


def test_hose_market_times():
    schedule = mcal.get_calendar("HOSE").schedule("2026-12-21", "2026-12-21", tz="Asia/Ho_Chi_Minh")
    times = schedule.iloc[0].dt.strftime("%H:%M").to_dict()
    assert times == {"market_open": "09:00", "break_start": "11:30", "break_end": "13:00", "market_close": "14:45"}


@pytest.mark.parametrize(
    "start, end, sessions",
    [
        # Tet from February 16 to 20
        ("2026-02-13", "2026-02-24", ["2026-02-13", "2026-02-23", "2026-02-24"]),
        # Hung Kings' Commemoration Day is a Sunday, followed by April 30 and May 1
        ("2026-04-24", "2026-05-04", ["2026-04-24", "2026-04-28", "2026-04-29", "2026-05-04"]),
        # Vietnam Culture Day, new in 2026
        ("2026-11-23", "2026-11-25", ["2026-11-23", "2026-11-25"]),
        ("2025-11-24", "2025-11-24", ["2025-11-24"]),
        # April 29 was a day off, the Saturday worked instead had no trading
        ("2024-04-26", "2024-05-06", ["2024-04-26", "2024-05-02", "2024-05-03", "2024-05-06"]),
        # technical problem
        ("2018-01-22", "2018-01-25", ["2018-01-22", "2018-01-25"]),
    ],
)
def test_hose_sessions(start, end, sessions):
    actual = mcal.get_calendar("HOSE").valid_days(start, end, tz=None)
    assert actual.strftime("%Y-%m-%d").tolist() == sessions


def test_hose_sessions_per_year():
    # the number of days with a VN-Index value
    hose = mcal.get_calendar("HOSE")
    actual = {year: len(hose.valid_days(f"{year}-01-01", f"{year}-12-31")) for year in range(2018, 2026)}
    assert actual == {2018: 248, 2019: 250, 2020: 252, 2021: 250, 2022: 249, 2023: 249, 2024: 250, 2025: 249}
