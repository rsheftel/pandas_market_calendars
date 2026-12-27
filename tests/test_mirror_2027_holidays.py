import pandas as pd

import pandas_market_calendars as mcal


def closed_weekdays(name, year):
    days = mcal.get_calendar(name).valid_days(f"{year}-01-01", f"{year}-12-31", tz=None)
    return pd.bdate_range(f"{year}-01-01", f"{year}-12-31").difference(days).strftime("%Y-%m-%d").tolist()


def test_xshg_2027_holidays():
    expected = [
        "2027-01-01",
        "2027-02-05",
        "2027-02-08",
        "2027-02-09",
        "2027-02-10",
        "2027-02-11",
        "2027-02-12",
        "2027-04-05",
        "2027-05-03",
        "2027-05-04",
        "2027-05-05",
        "2027-06-09",
        "2027-09-15",
        "2027-10-01",
        "2027-10-04",
        "2027-10-05",
        "2027-10-06",
        "2027-10-07",
    ]
    assert closed_weekdays("XSHG", 2027) == expected
    assert closed_weekdays("XSHG", 2026) == closed_weekdays("SSE", 2026)


def test_xses_2027_holidays():
    assert closed_weekdays("XSES", 2027) == [
        "2027-01-01",
        "2027-02-08",
        "2027-03-10",
        "2027-03-26",
        "2027-05-17",
        "2027-05-20",
        "2027-08-09",
        "2027-10-28",
    ]
