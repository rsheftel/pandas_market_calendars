"""
KRX Derivatives Futures Calendars
====================================
Korea Exchange (KRX) derivatives market calendars.

All calendars subclass XKRXExchangeCalendar from pandas_market_calendars
(which mirrors exchange_calendars XKRX) to inherit the full Korean
public holiday set, and override regular_market_times for futures hours.

All times in KST = Asia/Seoul = UTC+9, no DST.

Night session (KRX's own, from 2025-06-09): trades belong to the NEXT trading
day, so a trading day with a night session is modelled as
    market_open   night open on the previous business day
    break_start   night close
    break_end     day open
    market_close  day close
Days with only a day session get a zero-length break at the open.

Sources:
  https://global.krx.co.kr/contents/GLB/05/0501/0501010000/GLB0501010000.jsp
  https://global.krx.co.kr/contents/GLB/02/0201/0201041003/Guide_to_Night_Session_in_KRX_Derivatives_Market.pdf
"""

from dataclasses import dataclass
from datetime import time
from typing import Optional
from zoneinfo import ZoneInfo

import pandas as pd

from pandas_market_calendars.market_calendar import MarketCalendar

from pandas_market_calendars.calendars.mirror import XKRXExchangeCalendar


class _KRXBase(MarketCalendar):
    """Delegates all holiday logic to the pmc XKRX mirror calendar."""

    _underlying = XKRXExchangeCalendar()

    @property
    def tz(self):
        return ZoneInfo("Asia/Seoul")

    @property
    def regular_holidays(self):
        return self._underlying.regular_holidays

    @property
    def adhoc_holidays(self):
        return self._underlying.adhoc_holidays

    @property
    def special_closes(self):
        return self._underlying.special_closes

    @property
    def special_closes_adhoc(self):
        return self._underlying.special_closes_adhoc


# ---------------------------------------------------------------------------
# Night-session engine
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Session:
    """KST. night_close_next_day: the night session ends after midnight."""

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


_OVERRIDE_CACHE: dict = {}


class KRXNightSessionMixin:
    """
    Use as KRXNightSessionMixin, _KRXBase. A plain mixin (not a MarketCalendar
    subclass) so it isn't registered under another calendar's aliases.
    """

    SESSIONS: tuple = ()  # ((first trading day, Session), ...), set per product
    NO_NIGHT_SESSION_ADHOC: list = []
    OVERRIDE_YEARS = (2000, 2060)

    @property
    def special_opens_adhoc(self):
        return self._overrides()["market_open"]

    @property
    def special_break_start_adhoc(self):
        return self._overrides()["break_start"]

    def _session_on(self, day: pd.Timestamp) -> Session:
        current = self.SESSIONS[0][1]
        for since, s in self.SESSIONS[1:]:
            if day >= pd.Timestamp(since):
                current = s
        return current

    def _overrides(self) -> dict:
        # One override per date and column; pandas_market_calendars doesn't
        # define which wins when lists overlap.
        if type(self) in _OVERRIDE_CACHE:
            return _OVERRIDE_CACHE[type(self)]

        lo, hi = pd.Timestamp(self.OVERRIDE_YEARS[0], 1, 1), pd.Timestamp(self.OVERRIDE_YEARS[1], 12, 31)
        biz = self.valid_days(lo, hi, tz=None)
        no_night = {pd.Timestamp(d) for d in self.NO_NIGHT_SESSION_ADHOC}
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


# ---------------------------------------------------------------------------
# Calendars
# ---------------------------------------------------------------------------


class KRXEquityIndexFuturesCalendar(_KRXBase):
    """
    Korea Exchange — Equity Index Futures & Options
    (KOSPI 200 Futures, KOSPI 200 Options, Mini KOSPI 200 Futures,
     KOSPI 200 Weekly Options, KOSDAQ 150 Futures,
     KRX 300 Futures, Sector Index Futures)

    NOTE: not yet updated. Uses today's hours for every year and attaches the
    night session to the same day. Before 2025-06-09 the night session was the
    Eurex/CME-linked product, not KRX.

    Day session   (KST = UTC+9): 09:00 – 15:45
    Night session (KST)        : 18:00 – 05:00 next calendar day
    """

    aliases = ["KRX_EQUITY", "KRX_KOSPI200"]

    regular_market_times = {
        "market_open": ((None, time(9, 0)),),
        "market_close": ((None, time(5, 0), 1),),  # 05:00 KST next calendar day
        "break_start": ((None, time(15, 45)),),  # end of day session
        "break_end": ((None, time(18, 0)),),  # start of night session
    }

    @property
    def name(self):
        return "KRX_EQUITY"


class KRXGovernmentBondFuturesCalendar(KRXNightSessionMixin, _KRXBase):
    """
    Korea Exchange — 3 Year and 10 Year KTB Futures (and options).

      from 2016-08-01   day 09:00 - 15:45, no night session
      from 2025-06-09   KRX night session 18:00 - 06:00 (next trading day)
      from 2025-10-27   day open 09:00 -> 08:45

    Holidays: inherited from XKRX. Late openings (first trading day of the
    year, college entrance exam day) are not modelled.
    """

    aliases = ["KRX_BOND", "KRX_KTB"]

    SESSIONS = (
        ("2016-08-01", Session(time(9, 0), time(15, 45))),
        ("2025-06-09", Session(time(9, 0), time(15, 45), time(18, 0), time(6, 0), True)),
        ("2025-10-27", Session(time(8, 45), time(15, 45), time(18, 0), time(6, 0), True)),
    )
    regular_market_times = _regular_times(SESSIONS)

    @property
    def name(self):
        return "KRX_BOND"


class KRXGovernmentBondDayOnlyFuturesCalendar(KRXNightSessionMixin, _KRXBase):
    """
    Korea Exchange — 5 Year and 30 Year KTB Futures: day session only.

      from 2016-08-01   09:00 - 15:45
      from 2025-10-27   08:45 - 15:45
    """

    aliases = ["KRX_KTB_5Y_30Y"]

    SESSIONS = (
        ("2016-08-01", Session(time(9, 0), time(15, 45))),
        ("2025-10-27", Session(time(8, 45), time(15, 45))),
    )
    regular_market_times = _regular_times(SESSIONS)

    @property
    def name(self):
        return "KRX_KTB_5Y_30Y"


class KRXFXFuturesCalendar(_KRXBase):
    """
    Korea Exchange — FX Futures & Options
    (USD/KRW Futures & Options,
     EUR/KRW Futures, JPY/KRW Futures, CNH/KRW Futures,
     USD/KRW Weekly Options)

    NOTE: not yet updated. KRX lists these at 08:45 - 15:45 today, and USD
    futures have traded in the KRX night session since 2025-06-09.

    Day session (KST): 09:00 – 15:30
    """

    aliases = ["KRX_FX", "KRX_USDKRW"]

    regular_market_times = {
        "market_open": ((None, time(9, 0)),),
        "market_close": ((None, time(15, 30)),),
    }

    @property
    def name(self):
        return "KRX_FX" 