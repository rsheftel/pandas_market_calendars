"""
This tests the Philippine Stock Exchange calendar from the exchange_calendars package that is brought in via the mirror
"""

import pandas as pd
from pandas.testing import assert_index_equal

import pandas_market_calendars as mcal


# memos of the exchange:
# https://documents.pse.com.ph/CircularOPSPDF/CN-2020-0002.pdf
# https://documents.pse.com.ph/CircularOPSPDF/CN-2020-0021.pdf
# https://documents.pse.com.ph/CircularOPSPDF/CN-2020-0025.pdf
# https://documents.pse.com.ph/CircularOPSPDF/CN-2020-0096.pdf
# https://documents.pse.com.ph/CircularOPSPDF/CN-2022-0035.pdf
# https://documents.pse.com.ph/CircularOPSPDF/CN-2022-0050.pdf
# https://documents.pse.com.ph/CircularOPSPDF/CN-2024-0038.pdf
# https://documents.pse.com.ph/CircularOPSPDF/CN-2026-0052.pdf


def test_closures_from_memos():
    cal = mcal.get_calendar("XPHS")
    closures = [
        "2020-01-13",
        "2020-03-17",
        "2020-03-18",
        "2020-11-12",
        "2022-09-26",
        "2022-12-26",
        "2024-07-24",
        "2026-11-02",
    ]
    assert not cal.valid_days("2020-01-01", "2026-12-31", tz=None).isin(pd.DatetimeIndex(closures)).any()


def test_trading_resumes_after_closures():
    cal = mcal.get_calendar("XPHS")

    # quarantine
    actual = cal.valid_days("2020-03-16", "2020-03-20", tz=None)
    assert_index_equal(actual, pd.DatetimeIndex(["2020-03-16", "2020-03-19", "2020-03-20"]))

    # All Souls' Day
    actual = cal.valid_days("2026-10-30", "2026-11-04", tz=None)
    assert_index_equal(actual, pd.DatetimeIndex(["2026-10-30", "2026-11-03", "2026-11-04"]))
