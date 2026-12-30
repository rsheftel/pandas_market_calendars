import pandas_market_calendars as mcal


def test_xtae_election_days_closed():
    cal = mcal.get_calendar("XTAE")
    closed = [
        "2013-01-22",
        "2015-03-17",
        "2018-10-30",
        "2024-02-27",
        "2026-10-27",
    ]
    # Adjacent regular sessions that must remain open
    open_days = [
        "2013-01-21",
        "2015-03-16",
        "2018-10-29",
        "2024-02-26",
        "2026-10-26",
    ]
    for day in closed:
        assert cal.valid_days(day, day).empty, day
    for day in open_days:
        assert not cal.valid_days(day, day).empty, day
