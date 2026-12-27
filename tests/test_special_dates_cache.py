import pandas as pd
import pytest

from pandas_market_calendars import get_calendar


@pytest.mark.parametrize("warm_cache", [False, True])
def test_special_dates_does_not_expose_cached_schedule(warm_cache: bool) -> None:
    calendar = get_calendar("NYSE")
    date = "2025-07-03"
    close = pd.Timestamp("2025-07-03 17:00", tz="UTC")

    if warm_cache:
        calendar.schedule(date, date)

    early_closes = calendar.special_dates("market_close", date, date, filter_holidays=False)
    assert early_closes.iloc[0] == close
    early_closes.iloc[0] = close + pd.Timedelta(hours=1)

    assert calendar.schedule(date, date)["market_close"].iloc[0] == close
