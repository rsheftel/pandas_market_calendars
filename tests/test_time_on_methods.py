"""
Tests for get_time_on, close_time_on, and open_time_on methods.

These methods should return the actual time (regular or special) for a given date.
"""

import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

import pandas_market_calendars as mcal
from pandas_market_calendars.market_calendar import MarketCalendar


class TestNYSETimeOnMethods:
    """Test time_on methods for NYSE calendar."""

    @pytest.fixture
    def nyse(self):
        return mcal.get_calendar("NYSE")

    def test_close_time_on_regular_day(self, nyse):
        # Regular trading day should return standard close time
        close_time = nyse.close_time_on(datetime.date(2024, 12, 2))
        assert close_time.hour == 16
        assert close_time.minute == 0

    def test_close_time_on_early_close_day_after_thanksgiving(self, nyse):
        # Day after Thanksgiving (Black Friday) - early close at 1pm
        close_time = nyse.close_time_on(datetime.date(2024, 11, 29))
        assert close_time.hour == 13
        assert close_time.minute == 0

    def test_close_time_on_early_close_christmas_eve(self, nyse):
        # Christmas Eve - early close at 1pm
        close_time = nyse.close_time_on(datetime.date(2024, 12, 24))
        assert close_time.hour == 13
        assert close_time.minute == 0

    def test_close_time_on_early_close_july_3(self, nyse):
        # July 3rd - early close at 1pm (when not Friday)
        close_time = nyse.close_time_on(datetime.date(2024, 7, 3))
        assert close_time.hour == 13
        assert close_time.minute == 0

    def test_close_time_on_multiple_years(self, nyse):
        # Test Black Friday across multiple years to ensure consistency
        close_2023 = nyse.close_time_on(datetime.date(2023, 11, 24))
        close_2024 = nyse.close_time_on(datetime.date(2024, 11, 29))
        close_2025 = nyse.close_time_on(datetime.date(2025, 11, 28))

        # All should be 1pm
        assert close_2023.hour == 13
        assert close_2024.hour == 13
        assert close_2025.hour == 13

    def test_open_time_on_regular_day(self, nyse):
        # Regular trading day should return standard open time
        open_time = nyse.open_time_on(datetime.date(2024, 12, 2))
        assert open_time.hour == 9
        assert open_time.minute == 30

    def test_close_time_on_consistency_with_schedule(self, nyse):
        # Verify close_time_on matches what schedule shows
        test_date = datetime.date(2024, 11, 29)
        close_time = nyse.close_time_on(test_date)

        # Get schedule for the same date
        schedule = nyse.schedule(start_date=test_date, end_date=test_date)
        schedule_close = schedule.loc[schedule.index[0], "market_close"]

        # Convert schedule close (UTC) to local time
        schedule_close_local = schedule_close.tz_convert(nyse.tz).time()

        # They should match
        assert close_time.hour == schedule_close_local.hour
        assert close_time.minute == schedule_close_local.minute

    def test_open_time_on_consistency_with_schedule(self, nyse):
        # Verify open_time_on matches what schedule shows
        test_date = datetime.date(2024, 12, 2)
        open_time = nyse.open_time_on(test_date)

        # Get schedule for the same date
        schedule = nyse.schedule(start_date=test_date, end_date=test_date)
        schedule_open = schedule.loc[schedule.index[0], "market_open"]

        # Convert schedule open (UTC) to local time
        schedule_open_local = schedule_open.tz_convert(nyse.tz).time()

        # They should match
        assert open_time.hour == schedule_open_local.hour
        assert open_time.minute == schedule_open_local.minute

    def test_close_time_on_with_timestamp_input(self, nyse):
        # Should work with pd.Timestamp as input
        import pandas as pd

        close_time = nyse.close_time_on(pd.Timestamp("2024-11-29"))
        assert close_time.hour == 13
        assert close_time.minute == 0

    def test_close_time_on_with_string_input(self, nyse):
        # Should work with string date as input
        close_time = nyse.close_time_on("2024-11-29")
        assert close_time.hour == 13
        assert close_time.minute == 0


class _TstSpecialBoundsCalendar(MarketCalendar):
    @property
    def name(self):
        return "_TstSpecialBounds"

    regular_market_times = {
        "pre": ((None, datetime.time(8, 0)),),
        "market_open": ((None, datetime.time(9, 30)),),
        "break_start": ((None, datetime.time(11, 30)),),
        "break_end": ((None, datetime.time(13, 0)),),
        "market_close": ((None, datetime.time(16, 0)),),
        "post": ((None, datetime.time(17, 0)),),
    }

    def __init__(self, open_time=None, close_time=None):
        self._tz = ZoneInfo("America/New_York")
        self._regular_holidays = None
        self._adhoc_holidays = ()
        self._special_opens = []
        self._special_opens_adhoc = [(datetime.time(12, 0), ["2024-03-04"])]
        self._special_closes = []
        self._special_closes_adhoc = [(datetime.time(12, 0), ["2024-03-05"])]
        super().__init__(open_time, close_time)

    @property
    def tz(self):
        return self._tz

    @property
    def regular_holidays(self):
        return self._regular_holidays

    @property
    def adhoc_holidays(self):
        return self._adhoc_holidays

    @property
    def special_opens(self):
        return self._special_opens

    @property
    def special_opens_adhoc(self):
        return self._special_opens_adhoc

    @property
    def special_closes(self):
        return self._special_closes

    @property
    def special_closes_adhoc(self):
        return self._special_closes_adhoc


class TestGetTimeOnSpecialBounds:
    def test_hkex_break_end_on_half_day_conforms_to_early_close(self):
        # Arrange
        hkex = mcal.get_calendar("HKEX")
        half_day = datetime.date(2024, 2, 9)
        regular_day = datetime.date(2024, 2, 8)

        # Act
        sched_half = hkex.schedule(half_day, half_day, tz=hkex.tz)
        break_start_half = hkex.break_start_on(half_day)
        break_end_half = hkex.break_end_on(half_day)
        break_end_regular = hkex.break_end_on(regular_day)

        # Assert
        expected_close = sched_half.loc[sched_half.index[0], "market_close"].time().replace(tzinfo=hkex.tz)
        assert break_start_half == expected_close
        assert break_end_half == expected_close
        assert break_end_half.hour == 12
        assert break_end_half.minute == 0
        assert break_end_regular.hour == 13
        assert break_end_regular.minute == 0

    def test_cme_equity_break_times_on_early_close_conform_to_close(self):
        # Arrange
        cme = mcal.get_calendar("CME_Equity")
        black_friday = datetime.date(2024, 11, 29)
        mlk_day = datetime.date(2024, 1, 15)

        # Act
        sched_bf = cme.schedule(black_friday, black_friday, tz=cme.tz)
        break_start_bf = cme.break_start_on(black_friday)
        break_end_bf = cme.break_end_on(black_friday)
        break_start_mlk = cme.break_start_on(mlk_day)
        break_end_mlk = cme.break_end_on(mlk_day)

        # Assert
        expected_bf = sched_bf.loc[sched_bf.index[0], "market_close"].time().replace(tzinfo=cme.tz)
        assert break_start_bf == expected_bf
        assert break_end_bf == expected_bf
        assert cme["break_end", black_friday] == expected_bf
        assert break_start_mlk.hour == 12
        assert break_start_mlk.minute == 0
        assert break_end_mlk.hour == 12
        assert break_end_mlk.minute == 0

    def test_get_time_on_conforms_to_special_open_and_close(self):
        # Arrange
        cal = _TstSpecialBoundsCalendar()
        sched = cal.schedule("2024-03-04", "2024-03-05", tz=cal.tz, market_times="all")

        # Act
        late_open_day = datetime.date(2024, 3, 4)
        early_close_day = datetime.date(2024, 3, 5)

        # Assert
        for col in sched.columns:
            for day in (late_open_day, early_close_day):
                expected = sched.loc[pd.Timestamp(day), col].time().replace(tzinfo=cal.tz)
                assert cal.get_time_on(col, day) == expected

        assert cal.get_time_on("pre", late_open_day).hour == 12
        assert cal.get_time_on("break_start", late_open_day).hour == 12
        assert cal.get_time_on("break_end", late_open_day).hour == 13
        assert cal.get_time_on("break_start", early_close_day).hour == 11
        assert cal.get_time_on("break_end", early_close_day).hour == 12
        assert cal.get_time_on("post", early_close_day).hour == 12

    def test_get_time_on_preserves_explicit_column_special_time(self):
        # Arrange
        nyse = mcal.get_calendar("NYSE")
        black_friday = datetime.date(2024, 11, 29)
        sched_nyse = nyse.schedule(black_friday, black_friday, tz=nyse.tz, market_times="all")

        class _TstExplicitPostCalendar(_TstSpecialBoundsCalendar):
            @property
            def special_post_adhoc(self):
                return [(datetime.time(17, 30), ["2024-03-05"])]

        explicit_cal = _TstExplicitPostCalendar()

        # Act
        nyse_post = nyse.get_time_on("post", black_friday)
        explicit_post = explicit_cal.get_time_on("post", datetime.date(2024, 3, 5))
        explicit_break_end = explicit_cal.get_time_on("break_end", datetime.date(2024, 3, 5))

        # Assert
        expected_nyse_post = sched_nyse.loc[sched_nyse.index[0], "post"].time().replace(tzinfo=nyse.tz)
        assert nyse_post == expected_nyse_post
        assert nyse_post.hour == 17
        assert explicit_post.hour == 17
        assert explicit_post.minute == 30
        assert explicit_break_end.hour == 12

    def test_get_time_on_no_night_session_conforms_to_open(self):
        # Arrange
        czce = mcal.get_calendar("CZCE_CF")
        day = datetime.date(2024, 1, 2)
        sched = czce.schedule(day, day, tz=czce.tz)

        # Act
        night_close = czce.get_time_on("night_close", day)

        # Assert
        expected = sched.loc[sched.index[0], "night_close"].time().replace(tzinfo=czce.tz)
        assert night_close == expected
        assert night_close.hour == 9
        assert night_close.minute == 0
