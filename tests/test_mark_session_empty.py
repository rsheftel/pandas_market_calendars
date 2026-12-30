import pandas as pd
import pytest
from pandas.testing import assert_index_equal

import pandas_market_calendars as mcal


@pytest.mark.parametrize("day", ["2026-12-26", "2026-12-28"])
def test_mark_session_empty_timestamps_preserve_index(day: str) -> None:
    schedule = mcal.get_calendar("NYSE").schedule(day, day)
    timestamps = pd.DatetimeIndex([], tz="America/New_York", name="bar")

    result = mcal.mark_session(schedule, timestamps)

    assert result.empty
    assert_index_equal(result.index, timestamps)
    assert isinstance(result.dtype, pd.CategoricalDtype)


def test_mark_session_empty_schedule_reports_missing_coverage() -> None:
    schedule = mcal.get_calendar("NYSE").schedule("2026-12-26", "2026-12-27")
    timestamps = pd.DatetimeIndex(["2026-12-26 15:00"], tz="UTC")

    with pytest.raises(ValueError, match="Insufficient Schedule"):
        mcal.mark_session(schedule, timestamps)
