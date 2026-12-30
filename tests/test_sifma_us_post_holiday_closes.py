import pandas as pd
import pytest

import pandas_market_calendars as mcal


@pytest.mark.parametrize(
    ("friday", "close"),
    [
        ("1996-07-05", "14:00"),
        ("1997-12-26", "14:00"),
        ("2004-01-02", "14:00"),
        # The same holidays fell on Thursdays in other years without a Friday early close.
        ("2024-07-05", "17:30"),
        ("2025-12-26", "17:30"),
        ("2026-01-02", "17:30"),
    ],
)
def test_sifma_us_friday_after_holiday(friday: str, close: str) -> None:
    calendar = mcal.get_calendar("SIFMA_US")
    schedule = calendar.schedule(friday, friday, tz="America/New_York")

    assert schedule.at[pd.Timestamp(friday), "market_close"] == pd.Timestamp(f"{friday} {close}", tz="America/New_York")
