from datetime import time
from itertools import chain

import pandas as pd
from pandas.tseries.holiday import (
    MO,
    AbstractHolidayCalendar,
    DateOffset,
    GoodFriday,
    Holiday,
)
from pandas.tseries.offsets import BusinessDay
from zoneinfo import ZoneInfo

from pandas_market_calendars.holidays.uk import (
    BoxingDay,
    WeekendBoxingDay,
    WeekendChristmas,
)

from pandas_market_calendars.market_calendar import (
    FRIDAY,
    MONDAY,
    THURSDAY,
    TUESDAY,
    WEDNESDAY,
    MarketCalendar,
)
from pandas_market_calendars.holidays.ca import (
    NewYears,
    FamilyDay,
    VictoriaDay,
    CanadaDay,
    CivicHoliday,
    LaborDay,
    Thanksgiving,
    Christmas,
    TruthAndReconciliationDay,
    RemembranceDay,
    DayBeforeCanadaDay,
    DayBeforeFamilyDay,
    DayBeforeLaborDay,
    DayBeforeCivicHoliday,
    DayBeforeChristmas,
    DayBeforeNewYears,
    DayBeforeRemembranceDay,
    DayBeforeThanksgiving,
    DayBeforeTruthAndReconciliationDay,
    DayBeforeVictoriaDay,
    DayBeforeGoodFriday,
)


from .tsx import ChristmasEveEarlyClose2010Onwards


# Montréal Exchange hours history (Eastern time)
#   2009-09-18  index futures get a 06:00 early session (previously 09:30 open only)
#   2014-09-12  rates: 06:00 - 16:00
#   2016-12-19  rates close 16:00 -> 16:30 (from trade data; no MX circular found)
#   2018-09-24  index futures close 16:15 -> 16:30 (circular 124-18)
#   2018-10-09  rates open 06:00 -> 02:00
#   2019-02-25  index futures early session 06:00 -> 02:00
#   2021-09-20  rates and index futures open 20:00 the previous evening (Asian hours)
#   2022-10-03  BAX / CRA back to a 02:00 open (advisory A22-009)
# https://www.m-x.ca/en/trading/data/trading-hours-and-holidays

RATES_CLOSE_1630_FROM = "2016-12-19"  # first trading day after the 17-18 Dec 2016 weekend


class MonExBaseExchangeCalendar(MarketCalendar):
    """
    Base Exchange calendar for the TMX Montreal Exchange.

    Regularly-Observed Holidays:
    - New Years Day (observed on first business day on/after)
    - Family Day (Third Monday in February, starting in 2008)
    - Good Friday
    - Victoria Day (Monday before May 25th)
    - Canada Day (July 1st, observed first business day after)
    - Civic Holiday (First Monday in August)
    - Labor Day (First Monday in September)
    - Thanksgiving (Second Monday in October)
    - Christmas Day
        - Dec. 26th if Christmas is on a Sunday
        - Dec. 27th if Christmas is on a weekend
    - Boxing Day
        - Dec. 27th if Christmas is on a Sunday
        - Dec. 28th if Boxing Day is on a weekend

    Early closes:
    - Starting in 2010, if Christmas Eve falls on a weekday, the market
      closes at 1:00 pm that day. If it falls on a weekend, there is no
      early close.
    """

    @property
    def tz(self):
        return ZoneInfo("Canada/Eastern")

    @property
    def _regular_holidays(self):
        return [
            NewYears,
            FamilyDay,
            GoodFriday,
            VictoriaDay,
            CanadaDay,
            CivicHoliday,
            LaborDay,
            Thanksgiving,
            Christmas,
            WeekendChristmas,
            BoxingDay,
            WeekendBoxingDay,
        ]

    @property
    def regular_holidays(self):
        return AbstractHolidayCalendar(rules=self._regular_holidays)

    @property
    def special_closes(self):
        return [
            (
                self.regular_early_close,
                AbstractHolidayCalendar(rules=[ChristmasEveEarlyClose2010Onwards]),
            )
        ]

    regular_early_close = time(13, 0)


class MonExRatesExchangeCalendar(MonExBaseExchangeCalendar):
    regular_early_close = time(13, 30)

    @property
    def _regular_holidays(self):
        return super()._regular_holidays + [TruthAndReconciliationDay, RemembranceDay]

    @property
    def special_closes(self):
        return [
            (
                self.regular_early_close,
                AbstractHolidayCalendar(
                    rules=[
                        DayBeforeFamilyDay,
                        DayBeforeGoodFriday,
                        DayBeforeVictoriaDay,
                        DayBeforeCanadaDay,
                        DayBeforeCivicHoliday,
                        DayBeforeLaborDay,
                        DayBeforeTruthAndReconciliationDay,
                        DayBeforeThanksgiving,
                        DayBeforeRemembranceDay,
                        DayBeforeChristmas,
                        DayBeforeNewYears,
                    ]
                ),
            )
        ]


class MonExBondExchangeCalendar(MonExRatesExchangeCalendar):
    """CGZ / CGF / CGB bond futures."""

    aliases = ["TMX_Bond", "MonEx_Bond", "CDE_Bond"]

    regular_market_times = {
        "market_open": (
            (None, time(6, 0)),
            ("2018-10-09", time(2, 0)),
            ("2021-09-20", time(20, 0), -1),
        ),
        "market_close": (
            (None, time(16, 0)),
            (RATES_CLOSE_1630_FROM, time(16, 30)),
        ),
    }

    @property
    def name(self):
        return "MonEx_Bond"

    @property
    def full_name(self):
        return "Montreal Exchange Bonds"


class MonExStirExchangeCalendar(MonExRatesExchangeCalendar):
    """BAX / CRA / COA short-term interest rate futures."""

    aliases = ["TMX_STIR", "MonEx_STIR", "CDE_STIR"]

    regular_market_times = {
        "market_open": (
            (None, time(6, 0)),
            ("2018-10-09", time(2, 0)),
            ("2021-09-20", time(20, 0), -1),
            ("2022-10-03", time(2, 0)),
        ),
        "market_close": (
            (None, time(16, 0)),
            (RATES_CLOSE_1630_FROM, time(16, 30)),
        ),
    }

    @property
    def name(self):
        return "MonEx_STIR"

    @property
    def full_name(self):
        return "Montreal Exchange STIR futures"


class MonExIndexExchangeCalendar(MonExBaseExchangeCalendar):
    """SXF / SXM / SCF and sector index futures: early session, break 09:15-09:30, regular session."""

    aliases = ["TMX_Index", "MonEx_Index", "CDE_Index"]

    regular_market_times = {
        "market_open": (
            (None, time(9, 30)),
            ("2009-09-18", time(6, 0)),
            ("2019-02-25", time(2, 0)),
            ("2021-09-20", time(20, 0), -1),
        ),
        "break_start": ((None, time(9, 30)), ("2009-09-18", time(9, 15))),  # zero-length before 2009
        "break_end": ((None, time(9, 30)),),
        "market_close": ((None, time(16, 15)), ("2018-09-24", time(16, 30))),
    }

    @property
    def name(self):
        return "MonEx_Index"

    @property
    def full_name(self):
        return "Montreal Exchange Index futures" 