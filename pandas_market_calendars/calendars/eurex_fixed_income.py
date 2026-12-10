from datetime import time
from typing import Any

import pandas as pd
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    EasterMonday,
    GoodFriday,
    Holiday,
)
from zoneinfo import ZoneInfo

from pandas_market_calendars.market_calendar import (
    FRIDAY,
    MONDAY,
    THURSDAY,
    TUESDAY,
    WEDNESDAY,
    MarketCalendar,
)


# New Year's Day
EUREXNewYearsDay = Holiday(
    "New Year's Day",
    month=1,
    day=1,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)
# Early May bank holiday
MayBank = Holiday(
    "Early May Bank Holiday",
    month=5,
    day=1,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)
# Christmas Eve
ChristmasEve = Holiday(
    "Christmas Eve",
    month=12,
    day=24,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)
# Christmas
Christmas = Holiday(
    "Christmas",
    month=12,
    day=25,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)
# Boxing day
BoxingDay = Holiday(
    "Boxing Day",
    month=12,
    day=26,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)
# New Year's Eve
NewYearsEve = Holiday(
    "New Year's Eve",
    month=12,
    day=31,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)


_OVERRIDE_CACHE: dict = {}


class EUREXFixedIncomeCalendar(MarketCalendar):
    """
    Euro-Bund / Bobl / Schatz / Buxl futures (FGBL, FGBM, FGBS, FGBX).

    https://www.eurex.com/ex-en/trade/trading-calendar
    Circular 210/05: close 19:00 -> 22:00 from 2005-11-21
    Circular 088/18: Asian hours from 2018-12-10, open fixed at 08:10 Singapore time
    """

    aliases = ["EUREX_Bond"]

    # ---- rules -------------------------------------------------------------

    # Hours (Europe/Berlin)
    regular_market_times = {
        "market_open": ((None, time(8, 0)), ("2018-12-10", time(1, 10))),
        "market_close": ((None, time(19, 0)), ("2005-11-21", time(22, 0))),
    }

    # Asian open: fixed in Singapore time, so 01:10 CET / 02:10 CEST
    ASIAN_OPEN = time(8, 10)
    ASIAN_OPEN_TZ = ZoneInfo("Asia/Singapore")
    ASIAN_OPEN_SINCE = pd.Timestamp("2018-12-10")

    # Holidays
    HOLIDAYS = [
        EUREXNewYearsDay,
        GoodFriday,
        EasterMonday,
        MayBank,
        ChristmasEve,
        Christmas,
        BoxingDay,
        NewYearsEve,
    ]

    OVERRIDE_YEARS = (2000, 2060)

    # ---- engine ------------------------------------------------------------

    @property
    def name(self) -> str:
        return self.aliases[0]

    @property
    def tz(self) -> Any:
        return ZoneInfo("Europe/Berlin")

    @property
    def regular_holidays(self) -> Any:
        return AbstractHolidayCalendar(rules=self.HOLIDAYS)

    @property
    def special_opens_adhoc(self):
        return self._overrides()["market_open"]

    def _overrides(self) -> dict:
        if type(self) in _OVERRIDE_CACHE:
            return _OVERRIDE_CACHE[type(self)]
        if self.ASIAN_OPEN_SINCE is None:  # no Asian hours
            return _OVERRIDE_CACHE.setdefault(type(self), {"market_open": []})

        days = pd.date_range(self.ASIAN_OPEN_SINCE, pd.Timestamp(self.OVERRIDE_YEARS[1], 12, 31), freq="B")
        offset = pd.Timedelta(hours=self.ASIAN_OPEN.hour, minutes=self.ASIAN_OPEN.minute)
        local = (days + offset).tz_localize(self.ASIAN_OPEN_TZ).tz_convert(self.tz).tz_localize(None)
        regular = self.regular_market_times["market_open"][-1][1]  # open in force since ASIAN_OPEN_SINCE

        opens = pd.Series(local.time, index=days)
        opens = opens[opens != regular]
        result = {
            "market_open": [(t, pd.DatetimeIndex(grp.index)) for t, grp in opens.groupby(opens)],
        }
        _OVERRIDE_CACHE[type(self)] = result
        return result


class EUREXFixedIncomeOATCalendar(EUREXFixedIncomeCalendar):
    """
    Euro-OAT futures (FOAT), listed 2012-04-16.

    Circular 084/20: from 2020-12-07 Asian hours (08:10 Singapore time) and close 19:00 -> 22:00.
    """

    aliases = ["EUREX_OAT"]

    regular_market_times = {
        "market_open": ((None, time(8, 0)), ("2020-12-07", time(1, 10))),
        "market_close": ((None, time(19, 0)), ("2020-12-07", time(22, 0))),
    }
    ASIAN_OPEN_SINCE = pd.Timestamp("2020-12-07")


class EUREXFixedIncomeBTPCalendar(EUREXFixedIncomeCalendar):
    """Short-, Mid- and Long-Term Euro-BTP futures (FBTS, FBTM, FBTP): 08:00 - 19:00 since listing (2009)."""

    aliases = ["EUREX_BTP"]

    regular_market_times = {
        "market_open": ((None, time(8, 0)),),
        "market_close": ((None, time(19, 0)),),
    }
    ASIAN_OPEN_SINCE = None 