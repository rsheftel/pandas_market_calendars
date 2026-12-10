from dataclasses import dataclass, replace
from datetime import datetime, time
from typing import Any, List

import pandas as pd
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    EasterMonday,
    GoodFriday,
    Holiday,
)
from zoneinfo import ZoneInfo

from pandas_market_calendars.holidays.oz import *
from pandas_market_calendars.market_calendar import HolidayCalendar, MarketCalendar


class ASXExchangeCalendar(MarketCalendar):
    """
    Open Time: 10:00 AM, Australia/Sydney
    Close Time: 4:10 PM, Australia/Sydney

    https://www.asx.com.au/markets/market-resources/trading-hours-calendar/cash-market-trading-hours/trading-calendar

    Regularly-Observed Holidays:
    - New Year's Day (observed on Monday when Jan 1 is a Saturday or Sunday)
    - Australia Day (observed on Monday when Jan 26 is a Saturday or Sunday)
    - Good Friday (two days before Easter Sunday)
    - Easter Monday (the Monday after Easter Sunday)
    - ANZAC Day (April 25)
    - Queen's Birthday (second Monday in June)
    - Christmas Day (December 25, Saturday/Sunday to Monday)
    - Boxing Day (December 26, Saturday to Monday, Sunday to Tuesday)


    Regularly-Observed Early Closes:
    - Last Business Day before Christmas Day
    - Last Business Day of the Year

    """

    aliases = ["ASX"]
    regular_market_times = {
        "market_open": ((None, time(10)),),
        "market_close": ((None, time(16, 10)),),
    }

    @property
    def name(self) -> str:
        return "ASX"

    @property
    def full_name(self) -> str:
        return "Australian Securities Exchange"

    @property
    def tz(self) -> Any:
        return ZoneInfo("Australia/Sydney")

    @property
    def regular_holidays(self) -> Any:
        return HolidayCalendar(
            start_date="2011-01-01",
            rules=[
                OZNewYearsDay,
                AustraliaDay,
                AnzacDay,
                QueensBirthday,
                Christmas,
                BoxingDay,
                GoodFriday,
                EasterMonday,
            ],
        )

    @property
    def adhoc_holidays(self) -> List[Any]:
        return UniqueCloses

    @property
    def special_closes(self) -> List[Any]:
        return [
            (
                time(hour=14, minute=10, tzinfo=self.tz),
                AbstractHolidayCalendar(
                    rules=[
                        ChristmasEve,
                    ]
                ),
            ),
            (
                time(hour=14, minute=10, tzinfo=self.tz),
                AbstractHolidayCalendar(
                    rules=[
                        NewYearsEve,
                    ]
                ),
            ),
        ]


# =============================================================================
# ASX 24 (formerly SFE)
#
# A night session belongs to the NEXT trading day, so a trading day runs from
# the previous business day's night open to its own day close; the break is the
# gap between night close and day open.
#
# https://www.asx.com.au/markets/market-resources/trading-hours-calendar
# https://www.asx.com.au/markets/market-resources/asx-24-trading-calendar
# =============================================================================


@dataclass(frozen=True)
class SessionTimes:
    """Sydney local times."""

    night_open: time
    night_close_summer: time
    night_close_winter: time

    day_open: time
    day_close: time
    early_close: time


def _regular_times(s: SessionTimes) -> dict:
    return {
        "market_open": ((None, s.night_open, -1),),
        "break_start": ((None, s.night_close_summer),),
        "break_end": ((None, s.day_open),),
        "market_close": ((None, s.day_close),),
    }


def _rule_dates(rules: list, lo: pd.Timestamp, hi: pd.Timestamp) -> set:
    return set(AbstractHolidayCalendar(rules=rules).holidays(lo, hi))


_OVERRIDE_CACHE: dict = {}


class ASX24BaseCalendar(MarketCalendar):
    # ---- rules -------------------------------------------------------------

    # Closures
    FULL_CLOSURES = [OZNewYearsDay, GoodFriday, EasterMonday, Christmas, BoxingDay]
    DAY_SESSION_CLOSED = [AustraliaDay, AnzacDay, QueensBirthday]  # night session still trades

    # Night session
    NIGHT_CLOSE_SEASON_TZ = ZoneInfo("America/New_York")  # summer/winter close follows its DST
    NO_NIGHT_SESSION_BEFORE = [Christmas, OZNewYearsDay]  # evening of the last business day before
    NIGHT_ENDS_AT_MIDNIGHT_BEFORE = [GoodFriday]

    # Day session
    EARLY_CLOSE = [
        Holiday("Christmas Eve", month=12, day=24),
        Holiday("New Year's Eve", month=12, day=31),
    ]

    OVERRIDE_YEARS = (2000, 2060)
    sessions: SessionTimes = None  # set per product

    # ---- engine ------------------------------------------------------------

    @property
    def name(self):
        return self.aliases[0]

    @property
    def tz(self):
        return ZoneInfo("Australia/Sydney")

    @property
    def regular_holidays(self):
        return AbstractHolidayCalendar(rules=self.FULL_CLOSURES)

    @property
    def adhoc_holidays(self):
        return UniqueCloses

    @property
    def special_closes(self):
        return [(self.sessions.early_close, AbstractHolidayCalendar(rules=self.EARLY_CLOSE))]

    @property
    def special_opens_adhoc(self):
        return self._overrides()["market_open"]

    @property
    def special_break_start_adhoc(self):
        return self._overrides()["break_start"]

    @property
    def special_closes_adhoc(self):
        return self._overrides()["market_close"]

    def _is_summer(self, day: pd.Timestamp) -> bool:
        return bool(datetime(day.year, day.month, day.day, 12, tzinfo=self.NIGHT_CLOSE_SEASON_TZ).dst())

    def _overrides(self) -> dict:
        # Built in one pass so no date gets two overrides for the same column
        # (pandas_market_calendars doesn't define which one would win).
        if type(self) in _OVERRIDE_CACHE:
            return _OVERRIDE_CACHE[type(self)]

        s = self.sessions
        lo, hi = pd.Timestamp(self.OVERRIDE_YEARS[0], 1, 1), pd.Timestamp(self.OVERRIDE_YEARS[1], 12, 31)
        biz = self.valid_days(lo, hi, tz=None)
        day_closed = _rule_dates(self.DAY_SESSION_CLOSED, lo, hi)
        midnight_before = _rule_dates(self.NIGHT_ENDS_AT_MIDNIGHT_BEFORE, lo, hi)
        no_night = {
            biz[i - 1]
            for i in biz.searchsorted(sorted(_rule_dates(self.NO_NIGHT_SESSION_BEFORE, lo, hi)))
            if i > 0
        }

        regular_open = (s.night_open, -1)
        regular_break_start = (s.night_close_summer, 0)
        out = {"market_open": {}, "break_start": {}, "market_close": {}}

        def add(market_time, value, day):
            out[market_time].setdefault(value, []).append(day)

        for p, d in zip(biz[:-1], biz[1:]):
            if p in no_night:
                add("market_open", (s.day_open, 0), d)
                continue

            night_open = (s.night_open, (p - d).days)
            if night_open != regular_open:
                add("market_open", night_open, d)

            morning = p + pd.Timedelta(days=1)
            if morning in midnight_before:
                close_time = time(0)
            elif self._is_summer(morning):
                close_time = s.night_close_summer
            else:
                close_time = s.night_close_winter
            night_close = (close_time, (morning - d).days)

            if d in day_closed:
                add("market_close", night_close, d)
            elif night_close != regular_break_start:
                add("break_start", night_close, d)

        result = {k: [(v, pd.DatetimeIndex(days)) for v, days in vals.items()] for k, vals in out.items()}
        _OVERRIDE_CACHE[type(self)] = result
        return result


class ASX24IndexFuturesCalendar(ASX24BaseCalendar):
    """AP / AM - SPI 200 futures and options."""

    aliases = ["ASX24_Index", "SFE_Index"]
    sessions = SessionTimes(
        night_open=time(17, 10),
        night_close_summer=time(7, 0),
        night_close_winter=time(8, 0),
        day_open=time(9, 50),
        day_close=time(16, 30),
        early_close=time(14, 30),
    )
    regular_market_times = _regular_times(sessions)


class ASX24IRFuturesCalendar(ASX24BaseCalendar):
    """IR / YT / XT - interest rate futures and options (earliest open across products)."""

    aliases = ["ASX24_Rates", "SFE_Rates"]
    sessions = SessionTimes(
        night_open=time(17, 8),
        night_close_summer=time(7, 0),
        night_close_winter=time(7, 30),
        day_open=time(8, 28),
        day_close=time(16, 30),
        early_close=time(12, 30),
    )
    regular_market_times = _regular_times(sessions)


class ASX24ThreeYearBondCalendar(ASX24IRFuturesCalendar):
    """YT - 3 year Treasury bond futures (Bloomberg YM)."""

    aliases = ["ASX24_YT", "SFE_YT"]
    sessions = replace(ASX24IRFuturesCalendar.sessions, night_open=time(17, 10), day_open=time(8, 30))
    regular_market_times = _regular_times(sessions)


class ASX24TenYearBondCalendar(ASX24IRFuturesCalendar):
    """XT - 10 year Treasury bond futures (Bloomberg XM)."""

    aliases = ["ASX24_XT", "SFE_XT"]
    sessions = replace(ASX24IRFuturesCalendar.sessions, night_open=time(17, 12), day_open=time(8, 32))
    regular_market_times = _regular_times(sessions) 