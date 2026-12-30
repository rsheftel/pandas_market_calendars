import pytest

import pandas_market_calendars as mcal


@pytest.mark.parametrize(
    "last_session, next_session",
    [
        ("2026-12-31", "2027-01-04"),  # New Year
        ("2027-02-03", "2027-02-11"),  # Tet
        ("2027-04-15", "2027-04-19"),  # Hung Kings' Commemoration Day
        ("2027-04-29", "2027-05-04"),  # Reunification Day and Labor Day
        ("2027-07-26", "2027-07-28"),  # War Invalids and Martyrs' Day
        ("2027-09-01", "2027-09-06"),  # National Day
        ("2027-11-23", "2027-11-25"),  # Vietnam Culture Day
    ],
)
def test_hose_2027_holiday_breaks(last_session: str, next_session: str) -> None:
    schedule = mcal.get_calendar("HOSE").schedule(last_session, next_session)
    assert schedule.index.strftime("%Y-%m-%d").tolist() == [last_session, next_session]


def test_xstc_2027_session_count() -> None:
    # 261 weekdays minus 13 trading holidays.
    sessions = mcal.get_calendar("XSTC").valid_days("2027-01-01", "2027-12-31")
    assert len(sessions) == 248
