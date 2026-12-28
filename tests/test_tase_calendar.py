import pandas as pd
from pandas.testing import assert_index_equal, assert_series_equal

import pandas_market_calendars as mcal


def test_tase_pre_2026_week_is_sunday_to_thursday():
    actual = mcal.get_calendar("TASE").schedule("2025-06-01", "2025-06-12").index

    expected = pd.DatetimeIndex(
        [
            pd.Timestamp("2025-06-03"),  # Tue (Jun 1-2 closed for Shavuot)
            pd.Timestamp("2025-06-04"),
            pd.Timestamp("2025-06-05"),
            pd.Timestamp("2025-06-08"),  # Sun
            pd.Timestamp("2025-06-09"),
            pd.Timestamp("2025-06-10"),
            pd.Timestamp("2025-06-11"),
            pd.Timestamp("2025-06-12"),
        ]
    )

    assert_index_equal(actual, expected)


def test_tase_trading_week_transition():
    # Last Sunday session was 2026-01-04; Monday-Friday trading from 2026-01-05
    actual = mcal.get_calendar("TASE").schedule("2025-12-28", "2026-01-12").index

    expected = pd.DatetimeIndex(
        [
            pd.Timestamp("2025-12-28"),  # Sun
            pd.Timestamp("2025-12-29"),
            pd.Timestamp("2025-12-30"),
            pd.Timestamp("2025-12-31"),
            pd.Timestamp("2026-01-01"),  # Thu
            pd.Timestamp("2026-01-04"),  # Sun, last Sunday session
            pd.Timestamp("2026-01-05"),  # Mon, first Monday-Friday week
            pd.Timestamp("2026-01-06"),
            pd.Timestamp("2026-01-07"),
            pd.Timestamp("2026-01-08"),
            pd.Timestamp("2026-01-09"),  # Fri, first Friday session
            pd.Timestamp("2026-01-12"),  # Mon (no Sunday session on Jan 11)
        ]
    )

    assert_index_equal(actual, expected)


def test_tase_valid_days_across_transition_in_any_time_zone():
    tase = mcal.get_calendar("TASE")
    expected = tase.valid_days("2025-12-28", "2026-01-12", tz=None)

    for tz in ("Asia/Jerusalem", "America/New_York"):
        assert_index_equal(tase.valid_days("2025-12-28", "2026-01-12", tz=tz).tz_localize(None), expected)


def test_tase_valid_days_normalizes_crossover_and_tz_none():
    tase = mcal.get_calendar("TASE")

    # Non-midnight timestamps on the last Sunday session (2026-01-04) must not drop it
    single_day = tase.valid_days("2026-01-04 12:00", "2026-01-04 18:00")
    assert_index_equal(single_day, pd.DatetimeIndex(["2026-01-04"], tz="UTC"), check_freq=False)

    across_crossover = tase.valid_days("2026-01-04 12:00", "2026-01-06 18:00")
    assert_index_equal(
        across_crossover,
        pd.DatetimeIndex(["2026-01-04", "2026-01-05", "2026-01-06"], tz="UTC"),
        check_freq=False,
    )

    ending_on_crossover = tase.valid_days("2026-01-01 12:00", "2026-01-04 18:00")
    assert_index_equal(
        ending_on_crossover,
        pd.DatetimeIndex(["2026-01-01", "2026-01-04"], tz="UTC"),
        check_freq=False,
    )

    # tz-aware inputs with tz=None keep wall-clock calendar dates instead of shifting via UTC
    east_start = pd.Timestamp("2026-01-04 01:00", tz="Asia/Jerusalem")
    east_end = pd.Timestamp("2026-01-06 01:00", tz="Asia/Jerusalem")
    assert_index_equal(
        tase.valid_days(east_start, east_end, tz=None),
        pd.DatetimeIndex(["2026-01-04", "2026-01-05", "2026-01-06"]),
        check_freq=False,
    )

    west_start = pd.Timestamp("2026-01-04 23:00", tz="America/New_York")
    west_end = pd.Timestamp("2026-01-06 23:00", tz="America/New_York")
    assert_index_equal(
        tase.valid_days(west_start, west_end, tz=None),
        pd.DatetimeIndex(["2026-01-04", "2026-01-05", "2026-01-06"]),
        check_freq=False,
    )


def test_tase_friday_early_close():
    actual = mcal.get_calendar("TASE").schedule("2026-01-05", "2026-01-09")

    expected = pd.Series(
        index=[
            pd.Timestamp("2026-01-05"),
            pd.Timestamp("2026-01-06"),
            pd.Timestamp("2026-01-07"),
            pd.Timestamp("2026-01-08"),
            pd.Timestamp("2026-01-09"),
        ],
        data=[
            pd.Timestamp("2026-01-05 15:14:00+00:00"),  # 17:14 Asia/Jerusalem
            pd.Timestamp("2026-01-06 15:14:00+00:00"),
            pd.Timestamp("2026-01-07 15:14:00+00:00"),
            pd.Timestamp("2026-01-08 15:14:00+00:00"),
            pd.Timestamp("2026-01-09 11:34:00+00:00"),  # 13:34 Asia/Jerusalem
        ],
        name="market_close",
    )

    assert_series_equal(actual["market_close"], expected)


def _closing_times(start, end):
    schedule = mcal.get_calendar("TASE").schedule(start, end, tz="Asia/Jerusalem")
    return dict(zip(schedule.index.strftime("%Y-%m-%d"), schedule["market_close"].dt.strftime("%H:%M"), strict=True))


def test_tase_open_moved_to_ten_in_2020():
    schedule = mcal.get_calendar("TASE").schedule("2020-01-29", "2020-02-03", tz="Asia/Jerusalem")

    actual = dict(zip(schedule.index.strftime("%Y-%m-%d"), schedule["market_open"].dt.strftime("%H:%M"), strict=True))

    assert actual == {
        "2020-01-29": "09:45",
        "2020-01-30": "09:45",
        "2020-02-02": "10:00",  # Sun
        "2020-02-03": "10:00",
    }


def test_tase_regular_and_sunday_closes():
    # the regular close moved from 16:14 to 17:14 on 2013-06-16, but not on Sundays
    assert _closing_times("2013-06-12", "2013-06-17") == {
        "2013-06-12": "16:14",
        "2013-06-13": "16:14",
        "2013-06-16": "16:14",  # Sun
        "2013-06-17": "17:14",
    }

    # the Sunday close moved from 16:14 to 15:39 on 2020-03-08
    assert _closing_times("2020-03-01", "2020-03-08") == {
        "2020-03-01": "16:14",  # Sun
        "2020-03-03": "17:14",
        "2020-03-04": "17:14",
        "2020-03-05": "17:14",
        "2020-03-08": "15:39",  # Sun
    }

    # last Sunday session
    assert _closing_times("2026-01-01", "2026-01-05") == {
        "2026-01-01": "17:14",
        "2026-01-04": "15:39",  # Sun
        "2026-01-05": "17:14",
    }


def test_tase_interim_day_closes():
    # Passover 2022, with an interim Sunday
    assert _closing_times("2022-04-14", "2022-04-24") == {
        "2022-04-14": "17:14",
        "2022-04-17": "14:14",  # Sun
        "2022-04-18": "14:14",
        "2022-04-19": "14:14",
        "2022-04-20": "14:14",
        "2022-04-24": "15:39",  # Sun
    }

    # Passover 2026, the interim Friday has the regular Friday close
    assert _closing_times("2026-03-31", "2026-04-09") == {
        "2026-03-31": "17:14",
        "2026-04-03": "13:34",  # Fri
        "2026-04-06": "14:14",
        "2026-04-09": "17:14",
    }

    # Sukkot 2026
    assert _closing_times("2026-09-24", "2026-10-05") == {
        "2026-09-24": "17:14",
        "2026-09-28": "14:14",
        "2026-09-29": "14:14",
        "2026-09-30": "14:14",
        "2026-10-01": "14:14",
        "2026-10-05": "17:14",
    }


def test_tase_2026_high_holidays():
    # Rosh Hashanah eve (Fri Sep 11), Fri Sep 18 before Yom Kippur eve on
    # Sunday, Yom Kippur (Mon Sep 21), Sukkot eve (Fri Sep 25)
    actual = mcal.get_calendar("TASE").schedule("2026-09-07", "2026-09-28").index

    expected = pd.DatetimeIndex(
        [
            pd.Timestamp("2026-09-07"),
            pd.Timestamp("2026-09-08"),
            pd.Timestamp("2026-09-09"),
            pd.Timestamp("2026-09-10"),
            pd.Timestamp("2026-09-14"),
            pd.Timestamp("2026-09-15"),
            pd.Timestamp("2026-09-16"),
            pd.Timestamp("2026-09-17"),
            pd.Timestamp("2026-09-22"),
            pd.Timestamp("2026-09-23"),
            pd.Timestamp("2026-09-24"),
            pd.Timestamp("2026-09-28"),
        ]
    )

    assert_index_equal(actual, expected)


def test_tase_2026_passover():
    # Passover eve/first day (Apr 1-2), seventh day eve/day (Apr 7-8)
    actual = mcal.get_calendar("TASE").schedule("2026-03-30", "2026-04-10").index

    expected = pd.DatetimeIndex(
        [
            pd.Timestamp("2026-03-30"),
            pd.Timestamp("2026-03-31"),
            pd.Timestamp("2026-04-03"),  # Fri, Passover interim day
            pd.Timestamp("2026-04-06"),
            pd.Timestamp("2026-04-09"),
            pd.Timestamp("2026-04-10"),
        ]
    )

    assert_index_equal(actual, expected)


def test_tase_2027_high_holidays():
    # Rosh Hashanah eve (Fri Oct 1), Fri Oct 8 before Yom Kippur eve on Sunday,
    # Yom Kippur (Mon Oct 11), Sukkot eve (Fri Oct 15), Simchat Torah eve
    # (Fri Oct 22)
    actual = mcal.get_calendar("TASE").schedule("2027-09-27", "2027-10-25").index

    expected = pd.DatetimeIndex(
        [
            pd.Timestamp("2027-09-27"),
            pd.Timestamp("2027-09-28"),
            pd.Timestamp("2027-09-29"),
            pd.Timestamp("2027-09-30"),
            pd.Timestamp("2027-10-04"),
            pd.Timestamp("2027-10-05"),
            pd.Timestamp("2027-10-06"),
            pd.Timestamp("2027-10-07"),
            pd.Timestamp("2027-10-12"),
            pd.Timestamp("2027-10-13"),
            pd.Timestamp("2027-10-14"),
            pd.Timestamp("2027-10-18"),
            pd.Timestamp("2027-10-19"),
            pd.Timestamp("2027-10-20"),
            pd.Timestamp("2027-10-21"),
            pd.Timestamp("2027-10-25"),
        ]
    )

    assert_index_equal(actual, expected)


def test_tase_2026_election_day():
    actual = mcal.get_calendar("TASE").schedule("2026-10-26", "2026-10-28").index

    expected = pd.DatetimeIndex([pd.Timestamp("2026-10-26"), pd.Timestamp("2026-10-28")])

    assert_index_equal(actual, expected)


def test_tase_2021_2024_corrected_dates():
    """
    Closed: 2021-03-23 (Knesset election), 2022-05-04 (Memorial Day), 2024-02-27 (municipal elections).
    Open: 2023-03-08 and 2024-03-25 (Shushan Purim), 2023-10-31 (municipal elections postponed by the war).

    Globes daily TASE reports:
    2021-03-23: https://www.globes.co.il/news/article.aspx?did=1001364832
    2022-05-04: https://www.globes.co.il/news/article.aspx?did=1001410913
    2023-03-08: https://www.globes.co.il/news/article.aspx?did=1001440597
    2023-10-31: https://www.globes.co.il/news/article.aspx?did=1001461311
    2024-02-27: https://www.globes.co.il/news/article.aspx?did=1001472292
    2024-03-25: https://www.globes.co.il/news/article.aspx?did=1001474588
    """
    sessions = mcal.get_calendar("TASE").valid_days("2021-01-01", "2024-12-31")

    for date in ["2021-03-23", "2022-05-04", "2024-02-27"]:
        assert pd.Timestamp(date, tz="UTC") not in sessions

    for date in ["2023-03-08", "2023-10-31", "2024-03-25"]:
        assert pd.Timestamp(date, tz="UTC") in sessions

    # neighbouring trading days are unchanged
    for date in ["2021-03-22", "2022-05-03", "2023-03-09", "2023-11-01", "2024-02-28", "2024-03-26"]:
        assert pd.Timestamp(date, tz="UTC") in sessions


def test_tase_holidays_before_2019():
    sessions = mcal.get_calendar("TASE").valid_days("2005-01-01", "2018-12-31", tz=None)
    weekdays = pd.bdate_range("2015-01-01", "2015-12-31", freq="C", weekmask="Sun Mon Tue Wed Thu")

    closed_2015 = weekdays.difference(sessions).strftime("%Y-%m-%d").tolist()

    assert closed_2015 == [
        "2015-03-05",  # Purim
        "2015-03-17",  # Knesset election
        "2015-04-09",  # Passover II eve (Passover I and II were on a Saturday and a Friday)
        "2015-04-22",  # Memorial Day
        "2015-04-23",  # Independence Day
        "2015-05-24",  # Shavuot
        "2015-07-26",  # Tisha beAv
        "2015-09-13",  # Jewish New Year eve
        "2015-09-14",  # Jewish New Year
        "2015-09-15",
        "2015-09-22",  # Yom Kippur eve
        "2015-09-23",  # Yom Kippur
        "2015-09-27",  # Sukkoth eve
        "2015-09-28",  # Sukkoth
        "2015-10-04",  # Simchat Tora eve
        "2015-10-05",  # Simchat Tora
    ]

    # Knesset election 2013 and municipal elections 2018, with the trading days next to them
    for date in ["2013-01-22", "2018-10-30"]:
        assert pd.Timestamp(date) not in sessions
    for date in ["2013-01-21", "2013-01-23", "2018-10-29", "2018-10-31"]:
        assert pd.Timestamp(date) in sessions

    # 210 holidays and the three election days
    all_weekdays = pd.bdate_range("2005-01-01", "2018-12-31", freq="C", weekmask="Sun Mon Tue Wed Thu")
    closed = all_weekdays.difference(sessions)
    assert len(closed) == 213
    assert closed.year.value_counts().between(12, 17).all()
