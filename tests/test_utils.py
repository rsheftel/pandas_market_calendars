import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal, assert_series_equal

import pandas_market_calendars as mcal
from pandas_market_calendars.calendars.nyse import NYSEExchangeCalendar
from tests.test_market_calendar import FakeBreakCalendar, FakeCalendar, FakeETHCalendar


def test_get_calendar():
    assert isinstance(mcal.get_calendar("NYSE"), NYSEExchangeCalendar)
    cal = mcal.get_calendar("NYSE", datetime.time(10, 0), datetime.time(14, 30))
    assert isinstance(cal, NYSEExchangeCalendar)
    assert cal.open_time == datetime.time(10, 0)
    assert cal.close_time == datetime.time(14, 30)

    # confirm that import works properly
    _ = mcal.get_calendar("CME_Equity")


def test_get_calendar_names():
    assert "ASX" in mcal.get_calendar_names()


def test_merge_schedules():
    cal1 = FakeCalendar()
    cal2 = NYSEExchangeCalendar()

    # cal1 is open on 2016-07-04 and cal2 is not
    sch1 = cal1.schedule("2016-07-01", "2016-07-06")
    sch2 = cal2.schedule("2016-07-01", "2016-07-06")

    # outer join will include July 4th and have
    expected = pd.DataFrame(
        {
            "market_open": [
                pd.Timestamp(x, tz="UTC")
                for x in [
                    "2016-07-01 02:13",
                    "2016-07-04 02:13",
                    "2016-07-05 02:13",
                    "2016-07-06 02:13",
                ]
            ],
            "market_close": [
                pd.Timestamp(x, tz="UTC")
                for x in [
                    "2016-07-01 20:00",
                    "2016-07-04 02:49",
                    "2016-07-05 20:00",
                    "2016-07-06 20:00",
                ]
            ],
        },
        columns=["market_open", "market_close"],
        index=pd.DatetimeIndex(["2016-07-01", "2016-07-04", "2016-07-05", "2016-07-06"]),
    )
    actual = mcal.merge_schedules([sch1, sch2], how="outer")
    assert_frame_equal(actual, expected)

    # reverse should also work
    actual = mcal.merge_schedules([sch2, sch1], how="outer")
    assert_frame_equal(actual, expected)

    # inner join will exclude July 4th because cal2 is closed and exclude
    # remaining days because the two schedules do not overlap intraday
    actual = mcal.merge_schedules([sch1, sch2], how="inner")
    assert actual.empty
    assert actual.columns.to_list() == ["market_open", "market_close"]

    # joining more than two calendars works correctly
    actual = mcal.merge_schedules([sch1, sch1, sch1], how="inner")
    assert_frame_equal(actual, sch1)

    with pytest.raises(ValueError):
        mcal.merge_schedules([sch1, sch2], how="left")


def test_merge_schedules_inner_excludes_reported_non_overlapping_session():
    nyse = mcal.get_calendar("XNYS")
    xetra = mcal.get_calendar("XETR")

    nyse_schedule = nyse.schedule("2024-12-01", "2024-12-31")
    xetra_schedule = xetra.schedule("2024-12-01", "2024-12-31")

    actual = mcal.merge_schedules([nyse_schedule, xetra_schedule], how="inner")

    assert not actual.empty
    assert pd.Timestamp("2024-12-02") in actual.index
    assert pd.Timestamp("2024-12-30") not in actual.index
    assert (actual["market_open"] < actual["market_close"]).all()


def test_merge_schedules_w_break():
    # this currently does not work as all breaks are lost
    cal = FakeCalendar()
    cal_breaks = FakeBreakCalendar()

    schedule = cal.schedule("2016-12-20", "2016-12-30")
    schedule_breaks = cal_breaks.schedule("2016-12-20", "2016-12-30")

    with pytest.warns(Warning) as w:
        result = mcal.merge_schedules([schedule, schedule_breaks])
    assert w[0].message.args[0] == "Merge schedules will drop the break_start and break_end from result."

    assert "break_start" not in result.columns
    assert "break_end" not in result.columns


def test_merge_schedules_empty_raises():
    with pytest.raises(ValueError, match="schedules must not be empty"):
        mcal.merge_schedules([])

    with pytest.raises(ValueError, match="schedules must not be empty"):
        mcal.merge_schedules([], how="inner")


def test_merge_schedules_mixed_timezones():
    nyse = mcal.get_calendar("NYSE")
    lse = mcal.get_calendar("LSE")
    hkex = mcal.get_calendar("HKEX")

    nyse_et = nyse.schedule("2024-07-03", "2024-07-05", tz="America/New_York")
    lse_uk = lse.schedule("2024-07-03", "2024-07-05", tz="Europe/London")
    nyse_utc = nyse.schedule("2024-07-03", "2024-07-05", tz="UTC")
    lse_utc = lse.schedule("2024-07-03", "2024-07-05", tz="UTC")

    # Outer join with mixed timezones (including a one-sided holiday on 2024-07-04) normalizes to UTC
    actual_outer = mcal.merge_schedules([nyse_et, lse_uk], how="outer")
    expected_outer = mcal.merge_schedules([nyse_utc, lse_utc], how="outer")
    assert_frame_equal(actual_outer, expected_outer)
    assert isinstance(actual_outer["market_open"].dtype, pd.DatetimeTZDtype)
    assert isinstance(actual_outer["market_close"].dtype, pd.DatetimeTZDtype)
    assert actual_outer["market_open"].dt.tz == datetime.timezone.utc
    assert actual_outer["market_close"].dt.tz == datetime.timezone.utc

    # Downstream date_range and .dt accessors work on the merged schedule
    dr = mcal.date_range(actual_outer, "1h")
    assert not dr.empty
    assert dr.tz == datetime.timezone.utc

    # Inner join with mixed timezones normalizes to UTC and preserves DatetimeTZDtype
    actual_inner = mcal.merge_schedules([nyse_et, lse_uk], how="inner")
    expected_inner = mcal.merge_schedules([nyse_utc, lse_utc], how="inner")
    assert_frame_equal(actual_inner, expected_inner)
    assert isinstance(actual_inner["market_open"].dtype, pd.DatetimeTZDtype)
    assert isinstance(actual_inner["market_close"].dtype, pd.DatetimeTZDtype)

    # Input schedules are not mutated
    assert nyse_et["market_open"].dt.tz == ZoneInfo("America/New_York")
    assert lse_uk["market_open"].dt.tz == ZoneInfo("Europe/London")

    # Schedules sharing the same non-UTC timezone preserve that timezone
    nyse_same = mcal.merge_schedules([nyse_et, nyse_et], how="outer")
    assert nyse_same["market_open"].dt.tz == ZoneInfo("America/New_York")
    assert nyse_same["market_close"].dt.tz == ZoneInfo("America/New_York")

    # Mixed timezones with break columns warn and normalize to UTC
    hkex_hkt = hkex.schedule("2024-07-03", "2024-07-05", tz="Asia/Hong_Kong")
    hkex_utc = hkex.schedule("2024-07-03", "2024-07-05", tz="UTC")
    with pytest.warns(Warning, match="drop the break_start and break_end"):
        actual_three = mcal.merge_schedules([nyse_et, lse_uk, hkex_hkt], how="outer")
    with pytest.warns(Warning, match="drop the break_start and break_end"):
        expected_three = mcal.merge_schedules([nyse_utc, lse_utc, hkex_utc], how="outer")
    assert_frame_equal(actual_three, expected_three)
    assert hkex_hkt["break_start"].dt.tz == ZoneInfo("Asia/Hong_Kong")

    # Non-overlapping inner join with mixed timezones returns empty UTC schedule
    with pytest.warns(Warning, match="drop the break_start and break_end"):
        actual_no_overlap = mcal.merge_schedules([nyse_et, hkex_hkt], how="inner")
    assert actual_no_overlap.empty
    assert isinstance(actual_no_overlap["market_open"].dtype, pd.DatetimeTZDtype)
    assert isinstance(actual_no_overlap["market_close"].dtype, pd.DatetimeTZDtype)
    assert actual_no_overlap["market_open"].dt.tz == datetime.timezone.utc

    # Single schedule with mixed column timezones (including break columns) normalizes to UTC
    mixed_single = hkex_hkt.assign(
        market_open=hkex_hkt["market_open"].dt.tz_convert("America/New_York"),
        break_end=hkex_hkt["break_end"].dt.tz_convert("Europe/London"),
    )
    with pytest.warns(Warning, match="drop the break_start and break_end"):
        actual_single = mcal.merge_schedules([mixed_single], how="outer")
    for col in ("market_open", "market_close", "break_start", "break_end"):
        assert isinstance(actual_single[col].dtype, pd.DatetimeTZDtype)
        assert actual_single[col].dt.tz == datetime.timezone.utc


def test_mark_session():
    cal = FakeETHCalendar()
    sched = cal.schedule("2020-01-01", "2020-02-01", market_times="all", tz=cal.tz)

    dt = mcal.date_range(
        sched,
        "1h",
        closed="left",
        periods=8,
        session={"RTH", "ETH"},
        merge_adjacent=False,
    )

    assert_series_equal(
        pd.Series(
            [
                "closed",
                "pre",
                "pre",
                "rth",
                "rth",
                "post",
                "post",
                "closed",
            ],
            index=pd.to_datetime(
                [
                    "2020-01-02 08:00:00-05:00",
                    "2020-01-02 09:00:00-05:00",
                    "2020-01-02 09:30:00-05:00",
                    "2020-01-02 10:30:00-05:00",
                    "2020-01-02 11:30:00-05:00",
                    "2020-01-02 12:30:00-05:00",
                    "2020-01-02 13:00:00-05:00",
                    "2020-01-03 08:00:00-05:00",
                ],
                utc=True,
            ).tz_convert(
                ZoneInfo("America/New_York"),
            ),
            dtype=pd.CategoricalDtype(["closed", "post", "pre", "rth"], ordered=False),
        ),
        mcal.mark_session(sched, dt),
    )

    assert_series_equal(
        pd.Series(
            [
                "pre",
                "pre",
                "rth",
                "rth",
                "post",
                "post",
                "closed",
                "pre",
            ],
            index=pd.to_datetime(
                [
                    "2020-01-02 08:00:00-05:00",
                    "2020-01-02 09:00:00-05:00",
                    "2020-01-02 09:30:00-05:00",
                    "2020-01-02 10:30:00-05:00",
                    "2020-01-02 11:30:00-05:00",
                    "2020-01-02 12:30:00-05:00",
                    "2020-01-02 13:00:00-05:00",
                    "2020-01-03 08:00:00-05:00",
                ],
                utc=True,
            ).tz_convert(
                ZoneInfo("America/New_York"),
            ),
            dtype=pd.CategoricalDtype(["closed", "post", "pre", "rth"], ordered=False),
        ),
        mcal.mark_session(sched, dt, closed="left"),
    )

    # Test Label Mapping
    mapping = {"pre": 1, "rth": 2, "post": "_post"}
    assert_series_equal(
        pd.Series(
            [
                1,
                1,
                2,
                2,
                "_post",
                "_post",
                "closed",
                1,
            ],
            index=pd.to_datetime(
                [
                    "2020-01-02 08:00:00-05:00",
                    "2020-01-02 09:00:00-05:00",
                    "2020-01-02 09:30:00-05:00",
                    "2020-01-02 10:30:00-05:00",
                    "2020-01-02 11:30:00-05:00",
                    "2020-01-02 12:30:00-05:00",
                    "2020-01-02 13:00:00-05:00",
                    "2020-01-03 08:00:00-05:00",
                ],
                utc=True,
            ).tz_convert(
                ZoneInfo("America/New_York"),
            ),
            dtype=pd.CategoricalDtype([1, 2, "_post", "closed"], ordered=False),
        ),
        mcal.mark_session(sched, dt, closed="left", label_map=mapping),
    )

    CME = mcal.get_calendar("CME_Equity")
    sched = CME.schedule("2020-01-17", "2020-01-20", market_times="all")

    # Ensure the early close on the 20th gets labeled correctly
    assert_series_equal(
        pd.Series(
            ["rth", "rth", "rth", "closed"],
            index=pd.DatetimeIndex(
                [
                    "2020-01-20 17:15:00+00:00",
                    "2020-01-20 17:30:00+00:00",
                    "2020-01-20 17:45:00+00:00",
                    "2020-01-20 18:00:00+00:00",
                ],
                dtype="datetime64[ns, UTC]",
            ),
            dtype=pd.CategoricalDtype(categories=["break", "closed", "rth"], ordered=False),
        ),
        mcal.mark_session(
            sched,
            mcal.date_range(sched, "15m", start="2020-01-20 17:00", end="2020-01-20 18:00"),
            closed="left",
        ),
    )

    sched = CME.schedule("2020-01-20", "2020-01-21", market_times="all")
    assert_series_equal(
        pd.Series(
            ["rth", "rth", "rth", "closed", "rth", "rth", "rth", "rth"],
            index=pd.DatetimeIndex(
                [
                    "2020-01-20 17:15:00+00:00",
                    "2020-01-20 17:30:00+00:00",
                    "2020-01-20 17:45:00+00:00",
                    "2020-01-20 18:00:00+00:00",
                    "2020-01-20 23:15:00+00:00",
                    "2020-01-20 23:30:00+00:00",
                    "2020-01-20 23:45:00+00:00",
                    "2020-01-21 00:00:00+00:00",
                ],
                dtype="datetime64[ns, UTC]",
            ),
            dtype=pd.CategoricalDtype(categories=["break", "closed", "rth"], ordered=False),
        ),
        mcal.mark_session(
            sched,
            mcal.date_range(sched, "15m", start="2020-01-20 17:00", end="2020-01-21 00:00"),
            closed="left",
        ),
    )


def test_mark_session_edge_case():
    # Edge case test where mark_session needs an additional schedule row because the first
    # timestamp of a given date range lands in the post market session of the day prior
    NYSE = mcal.get_calendar("NYSE")
    sched = NYSE.schedule("2015-12-25", "2016-01-05", market_times="all", tz="UTC")
    dt = pd.date_range("2015-12-31T23:00", "2016-01-01T02:00", freq="30min", tz="UTC")

    assert_series_equal(
        pd.Series(
            [
                "post",
                "post",
                "post",
                "post",
                "closed",
                "closed",
                "closed",
            ],
            index=dt,
            dtype=pd.CategoricalDtype(["closed", "post", "pre", "rth"], ordered=False),
        ),
        mcal.mark_session(sched, dt, closed="left"),
    )


def test_mark_session_after_daylight_saving_fall_back() -> None:
    tz = ZoneInfo("America/New_York")
    schedule = pd.DataFrame(
        {
            "market_open": pd.DatetimeIndex(["2025-11-02 22:00"], tz=tz),
            "market_close": pd.DatetimeIndex(["2025-11-02 23:30"], tz=tz),
        },
        index=pd.DatetimeIndex(["2025-11-02"]),
    )
    timestamps = pd.DatetimeIndex(["2025-11-02 22:30", "2025-11-02 23:15", "2025-11-02 23:30"], tz=tz)

    right = mcal.mark_session(schedule, timestamps, closed="right").astype("string")
    left = mcal.mark_session(schedule, timestamps, closed="left").astype("string")

    assert_series_equal(right, pd.Series(["rth", "rth", "rth"], index=timestamps, dtype="string"))
    assert_series_equal(left, pd.Series(["rth", "rth", "closed"], index=timestamps, dtype="string"))


def test_mark_session_open_at_midnight() -> None:
    # A first open exactly at midnight of the schedule's timezone must still leave a leading 'closed' bin
    schedule = pd.DataFrame(
        {
            "market_open": pd.DatetimeIndex(["2024-12-27 00:00", "2024-12-30 00:00"], tz="UTC"),
            "market_close": pd.DatetimeIndex(["2024-12-27 06:30", "2024-12-30 06:30"], tz="UTC"),
        },
        index=pd.DatetimeIndex(["2024-12-27", "2024-12-30"]),
    )
    timestamps = pd.DatetimeIndex(["2024-12-27 00:00", "2024-12-27 03:00", "2024-12-27 06:30"], tz="UTC")

    right = mcal.mark_session(schedule, timestamps, closed="right").astype("string")
    left = mcal.mark_session(schedule, timestamps, closed="left").astype("string")

    assert_series_equal(right, pd.Series(["closed", "rth", "rth"], index=timestamps, dtype="string"))
    assert_series_equal(left, pd.Series(["rth", "rth", "closed"], index=timestamps, dtype="string"))


@pytest.mark.parametrize(
    ("day", "tz"),
    [("2024-04-26", "Africa/Cairo"), ("2021-10-29", "Asia/Amman")],
)
def test_mark_session_midnight_transition(day: str, tz: str) -> None:
    # Midnight is skipped in Cairo and repeated in Amman, but the session starts hours later.
    schedule = FakeCalendar().schedule(day, day, tz=tz)
    timestamps = pd.date_range(schedule.iloc[0, 0], schedule.iloc[0, 1], periods=3)

    right = mcal.mark_session(schedule, timestamps, closed="right").astype("string")
    left = mcal.mark_session(schedule, timestamps, closed="left").astype("string")

    assert_series_equal(right, pd.Series(["closed", "rth", "rth"], index=timestamps, dtype="string"))
    assert_series_equal(left, pd.Series(["rth", "rth", "closed"], index=timestamps, dtype="string"))


def test_mark_session_closed_before_trimmed_schedule() -> None:
    days = pd.date_range("2025-01-01", periods=4)
    opens = (days + pd.Timedelta("23:45:00")).tz_localize("Pacific/Pago_Pago")
    schedule = pd.DataFrame({"market_open": opens, "market_close": opens + pd.Timedelta(minutes=5)}, index=days)
    # Local January 2 is already January 4 in the timestamp's timezone.
    timestamps = pd.DatetimeIndex(["2025-01-02 23:33"], tz="Pacific/Pago_Pago").tz_convert("Pacific/Kiritimati")

    assert mcal.mark_session(schedule, timestamps).tolist() == ["closed"]
