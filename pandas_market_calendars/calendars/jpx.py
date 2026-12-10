from dataclasses import dataclass
from datetime import time
from itertools import chain
from typing import Any, List, Optional

import pandas as pd
from pandas.tseries.holiday import AbstractHolidayCalendar, Holiday
from zoneinfo import ZoneInfo

from pandas_market_calendars.holidays.jp import *
from pandas_market_calendars.holidays.us import USNewYearsDay
from pandas_market_calendars.market_calendar import MarketCalendar


# TODO:
# From 1949 to 1972 the TSE was open on all non-holiday Saturdays for a half day
# From 1973 to 1984 the TSE was open on all non-holiday Saturdays except the third Saturday of the month
# need to add support for weekmask to make this work properly


class JPXExchangeCalendar(MarketCalendar):
    """
    Exchange calendar for JPX

    Open Time: 9:31 AM, Asia/Tokyo
    LUNCH BREAK :facepalm: : 11:30 AM - 12:30 PM Asia/Tokyo
    Close Time: 3:30 PM, Asia/Tokyo

    Market close of Japan changed from 3:00 PM to 3:30 PM on November 5, 2024
    Reference:
    https://www.jpx.co.jp/english/equities/trading/domestic/tvdivq0000006blj-att/tradinghours_eg.pdf
    """

    aliases = ["JPX", "XJPX"]
    regular_market_times = {
        "market_open": ((None, time(9)),),
        "market_close": ((None, time(15)), ("2024-11-05", time(15, 30))),
        "break_start": ((None, time(11, 30)),),
        "break_end": ((None, time(12, 30)),),
    }
    regular_early_close = time(13)

    @property
    def name(self) -> str:
        return "JPX"

    @property
    def full_name(self) -> str:
        return "Japan Exchange Group"

    @property
    def tz(self) -> Any:
        return ZoneInfo("Asia/Tokyo")

    @property
    def adhoc_holidays(self) -> List[Any]:
        return list(
            chain(
                AscensionDays,
                MarriageDays,
                FuneralShowa,
                EnthronementDays,
                AutumnalCitizenDates,
                NoN225IndexPrices,
                EquityTradingSystemFailure,
            )
        )

    @property
    def regular_holidays(self) -> Any:
        return AbstractHolidayCalendar(
            rules=[
                USNewYearsDay,
                JapanNewYearsDay2,
                JapanNewYearsDay3,
                JapanComingOfAgeDay1951To1973,
                JapanComingOfAgeDay1974To1999,
                JapanComingOfAgeDay,
                JapanNationalFoundationDay1969To1973,
                JapanNationalFoundationDay,
                JapanEmperorsBirthday,
                JapanVernalEquinox,
                JapanShowaDayUntil1972,
                JapanShowaDay,
                JapanConstitutionMemorialDayUntil1972,
                JapanConstitutionMemorialDay,
                JapanGreeneryDay,
                JapanChildrensDayUntil1972,
                JapanChildrensDay,
                JapanGoldenWeekBonusDay,
                JapanMarineDay1996To2002,
                JapanMarineDay2003To2019,
                JapanMarineDay2020,
                JapanMarineDay2021,
                JapanMarineDay,
                JapanMountainDay2016to2019,
                JapanMountainDay2020,
                JapanMountainDay2021,
                JapanMountainDay2021NextDay,
                JapanMountainDay,
                JapanRespectForTheAgedDay1966To1972,
                JapanRespectForTheAgedDay1973To2002,
                JapanRespectForTheAgedDay,
                JapanAutumnalEquinox,
                JapanHealthAndSportsDay1966To1972,
                JapanHealthAndSportsDay1973To1999,
                JapanHealthAndSportsDay2000To2019,
                JapanSportsDay2020,
                JapanSportsDay2021,
                JapanSportsDay,
                JapanCultureDayUntil1972,
                JapanCultureDay,
                JapanLaborThanksgivingDayUntil1972,
                JapanLaborThanksgivingDay,
                JapanEmperorAkahitosBirthday,
                JapanDecember29Until1988,
                JapanDecember30Until1988,
                JapanBeforeNewYearsDay,
            ]
        )


# ---------------------------------------------------------------------------
# OSE (Osaka Exchange) Derivatives Calendars
#
# OSE's trading day starts with the night session: a night session belongs to
# the NEXT business day. Modelled as
#     market_open   night open on the previous business day
#     break_start   night close
#     break_end     day open
#     market_close  day close
# Days with only one session get a zero-length break at the open.
#
# Source: https://www.jpx.co.jp/english/derivatives/rules/trading-hours/index.html
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Session:
    """JST. night_close_next_day: the night session ends after midnight."""

    day_open: time
    day_close: time
    night_open: Optional[time] = None
    night_close: Optional[time] = None
    night_close_next_day: bool = False


def _regular_times(sessions: tuple) -> dict:
    """An ordinary weekday (previous business day = yesterday) for each era."""
    out = {"market_open": [], "break_start": [], "break_end": [], "market_close": []}
    for i, (since, s) in enumerate(sessions):
        key = None if i == 0 else since
        if s.night_open:
            out["market_open"].append((key, s.night_open, -1))
            out["break_start"].append((key, s.night_close, 0 if s.night_close_next_day else -1))
        else:
            out["market_open"].append((key, s.day_open))
            out["break_start"].append((key, s.day_open))
        out["break_end"].append((key, s.day_open))
        out["market_close"].append((key, s.day_close))
    return {k: tuple(v) for k, v in out.items()}


_NewYear = Holiday("New Year", month=1, day=1)
_OVERRIDE_CACHE: dict = {}


class OSEDerivativesMixin:
    """
    Night-session engine for OSE calendars. Use as OSEDerivativesMixin, JPXExchangeCalendar.
    A plain mixin (not a MarketCalendar subclass) so it isn't registered under JPX's aliases.
    """

    # ---- rules -------------------------------------------------------------

    SESSIONS: tuple = ()  # ((first trading day, Session), ...), set per product

    # Night session
    NO_NIGHT_SESSION_BEFORE = [_NewYear]  # none on the last business day of the year
    NO_NIGHT_SESSION_ADHOC = ["2021-09-17"]  # J-GATE 3.0 migration

    OVERRIDE_YEARS = (1985, 2060)

    # ---- engine ------------------------------------------------------------

    @property
    def special_opens_adhoc(self):
        return self._overrides()["market_open"]

    @property
    def special_break_start_adhoc(self):
        return self._overrides()["break_start"]

    def _session_on(self, day: pd.Timestamp) -> Session:
        current = self.SESSIONS[0][1]
        for since, s in self.SESSIONS:
            if since is not None and day >= pd.Timestamp(since):
                current = s
        return current

    def _overrides(self) -> dict:
        # One override per date and column; pandas_market_calendars doesn't
        # define which wins when lists overlap.
        if type(self) in _OVERRIDE_CACHE:
            return _OVERRIDE_CACHE[type(self)]

        lo, hi = pd.Timestamp(self.OVERRIDE_YEARS[0], 1, 1), pd.Timestamp(self.OVERRIDE_YEARS[1], 12, 31)
        biz = self.valid_days(lo, hi, tz=None)
        new_years = AbstractHolidayCalendar(rules=self.NO_NIGHT_SESSION_BEFORE).holidays(lo, hi)
        no_night = {biz[i - 1] for i in biz.searchsorted(new_years) if i > 0}
        no_night |= {pd.Timestamp(d) for d in self.NO_NIGHT_SESSION_ADHOC}

        out = {"market_open": {}, "break_start": {}}

        def add(market_time, value, day):
            out[market_time].setdefault(value, []).append(day)

        def night(s: Session, gap: int):
            return (s.night_open, gap), (s.night_close, gap + (1 if s.night_close_next_day else 0))

        for p, d in zip(biz[:-1], biz[1:]):
            day_rules = self._session_on(d)
            night_rules = self._session_on(p)  # a night session follows the rules of the evening it runs
            regular = night(day_rules, -1) if day_rules.night_open else None

            if p in no_night or not night_rules.night_open:
                if regular:
                    add("market_open", (day_rules.day_open, 0), d)  # breaks clamp to the open
                continue

            actual = night(night_rules, (p - d).days)
            if actual[0] != regular[0]:
                add("market_open", actual[0], d)
            if actual[1] != regular[1]:
                add("break_start", actual[1], d)

        result = {k: [(v, pd.DatetimeIndex(days)) for v, days in vals.items()] for k, vals in out.items()}
        _OVERRIDE_CACHE[type(self)] = result
        return result


class OSEJGBFuturesCalendar(OSEDerivativesMixin, JPXExchangeCalendar):
    """
    Osaka Exchange (OSE) — JGB Futures & Interest Rate Futures
    (10-Year JGB Futures, 5-Year JGB Futures, 3-Year JGB Futures,
     20-Year JGB Futures, Options on 10-Year JGB Futures,
     Euroyen TIBOR Futures, TONA Futures)

    Listed on TSE until 2014-03-24. Not part of OSE holiday trading.
    The lunch break (11:00/11:02 - 12:30) is not modelled.
    """

    aliases = ["OSE_JGB", "OSE_BOND"]

    SESSIONS = (
        ("1985-10-19", Session(time(9, 0), time(15, 0))),
        ("2000-09-18", Session(time(9, 0), time(15, 0), time(15, 30), time(18, 0))),
        ("2011-11-21", Session(time(8, 45), time(15, 2), time(15, 30), time(23, 30))),
        ("2014-03-24", Session(time(8, 45), time(15, 2), time(15, 30), time(3, 0), True)),
        ("2016-07-19", Session(time(8, 45), time(15, 2), time(15, 30), time(5, 30), True)),
        ("2021-09-21", Session(time(8, 45), time(15, 2), time(15, 30), time(6, 0), True)),
    )
    regular_market_times = _regular_times(SESSIONS)

    @property
    def name(self):
        return "OSE_JGB"


# NOTE: the two calendars below still attach the night session to the same
# day and use today's hours for every year. See the history in the reply
# before relying on them.


class OSEIndexFuturesCalendar(JPXExchangeCalendar):
    """
    Osaka Exchange (OSE) — Equity Index Futures & Options
    (Nikkei 225 Futures / Mini / Micro, TOPIX Futures / mini-TOPIX,
     JPX-Nikkei 400 Futures, TOPIX Core30, TOPIX Banks Index,
     TSE REIT Index, RN Prime Index, DJIA Futures,
     India Nifty50 Futures, FTSE China 50 Index Futures,
     Nikkei 225 / TOPIX Dividend Index Futures,
     Nikkei 225 Options / Weekly Options)

    Day session  (JST): 08:45 – 15:45
    Night session (JST): 17:00 – 06:00 next day

    Source: https://www.jpx.co.jp/english/derivatives/rules/trading-hours/index.html
    """

    aliases = ["OSE", "OSE_INDEX", "OSE_NK225", "OSE_TOPIX"]

    regular_market_times = {
        "market_open": ((None, time(8, 45)),),
        "market_close": ((None, time(6, 0), 1),),  # 06:00 JST next calendar day
        "break_start": ((None, time(15, 45)),),  # end of day session
        "break_end": ((None, time(17, 0)),),  # start of night session
    }

    @property
    def name(self):
        return "OSE"


class OSEPreciousMetalsFuturesCalendar(JPXExchangeCalendar):
    """
    Osaka Exchange (OSE) — Precious Metals Futures & Options
    (Gold Standard Futures, Gold Mini Futures, Gold Rolling-Spot Futures,
     Options on Gold Futures, Pocket Gold 100 Futures,
     Silver Futures,
     Platinum Standard Futures, Platinum Mini Futures,
     Platinum Rolling-Spot Futures, Pocket Platinum 100 Futures,
     Palladium Futures)

    Day session  (JST): 08:45 – 15:45
    Night session (JST): 17:00 – 06:00 next day

    Source: https://www.jpx.co.jp/english/derivatives/rules/trading-hours/
    """

    aliases = ["OSE_PRECIOUS"]

    regular_market_times = {
        "market_open": ((None, time(8, 45)),),
        "market_close": ((None, time(6, 0), 1),),  # 06:00 JST next calendar day
        "break_start": ((None, time(15, 45)),),  # end of day session
        "break_end": ((None, time(17, 0)),),  # start of night session
    }

    @property
    def name(self):
        return "OSE_PRECIOUS" 