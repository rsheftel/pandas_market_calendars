from datetime import time
from itertools import chain
from typing import Any
from zoneinfo import ZoneInfo

from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    GoodFriday,
    USLaborDay,
    USPresidentsDay,
    USThanksgivingDay,
)

from pandas_market_calendars.holidays.us import (
    Christmas,
    ChristmasEveInOrAfter1993,
    FridayAfterIndependenceDayPre2013,
    HurricaneSandyClosings,
    MonTuesThursBeforeIndependenceDay,
    USBlackFridayInOrAfter1993,
    USIndependenceDay,
    USJuneteenthAfter2022,
    USMartinLutherKingJrAfter1998,
    USMemorialDay,
    USNationalDaysofMourning,
    USNewYearsDay,
    WednesdayBeforeIndependenceDayPost2013,
)
from pandas_market_calendars.market_calendar import MarketCalendar


class CFEExchangeCalendar(MarketCalendar):
    """
    Exchange calendar for the CBOE Futures Exchange (CFE).

    http://cfe.cboe.com/aboutcfe/expirationcalendar.aspx

    Open Time: 8:30am, America/Chicago
    Close Time: 3:00pm, America/Chicago (3:15pm before December 6, 2021)

    These are the regular trading hours of VX futures.
    https://cdn.cboe.com/resources/release_notes/2021/CFE-to-Update-Post-Settlement-Trading-Session-Hours-and-Adjust-Pre-Open-Sequence-for-TAS-and-non-TAS-Contracts.pdf

    (We are ignoring extended trading hours for now)
    """

    aliases = ["CFE", "CBOE_Futures"]
    regular_market_times = {
        "market_open": ((None, time(8, 30)),),
        "market_close": ((None, time(15, 15)), ("2021-12-06", time(15))),
    }

    @property
    def name(self) -> str:
        return "CFE"

    @property
    def full_name(self) -> str:
        return "CBOE Futures Exchange"

    @property
    def tz(self) -> Any:
        return ZoneInfo("America/Chicago")

    @property
    def regular_holidays(self) -> Any:
        return AbstractHolidayCalendar(
            rules=[
                USNewYearsDay,
                USMartinLutherKingJrAfter1998,
                USPresidentsDay,
                GoodFriday,
                USJuneteenthAfter2022,
                USIndependenceDay,
                USMemorialDay,
                USLaborDay,
                USThanksgivingDay,
                Christmas,
            ]
        )

    @property
    def special_closes(self) -> list[Any]:
        return [
            (
                time(12, 15),
                AbstractHolidayCalendar(
                    rules=[
                        MonTuesThursBeforeIndependenceDay,
                        FridayAfterIndependenceDayPre2013,
                        WednesdayBeforeIndependenceDayPost2013,
                        USBlackFridayInOrAfter1993,
                        ChristmasEveInOrAfter1993,
                    ]
                ),
            )
        ]

    @property
    def adhoc_holidays(self) -> list[Any]:
        return list(
            chain(
                HurricaneSandyClosings,
                USNationalDaysofMourning,
            )
        )


class CBOEEquityOptionsExchangeCalendar(CFEExchangeCalendar):
    name = "CBOE_Equity_Options"
    aliases = [name]
    regular_market_times = {
        "market_open": ((None, time(8, 30)),),
        "market_close": ((None, time(15)),),
    }

    @property
    def special_closes(self) -> list[Any]:
        return [
            (
                time(12),
                AbstractHolidayCalendar(
                    rules=[
                        MonTuesThursBeforeIndependenceDay,
                        FridayAfterIndependenceDayPre2013,
                        WednesdayBeforeIndependenceDayPost2013,
                        USBlackFridayInOrAfter1993,
                        ChristmasEveInOrAfter1993,
                    ]
                ),
            )
        ]


class CBOEIndexOptionsExchangeCalendar(CFEExchangeCalendar):
    name = "CBOE_Index_Options"
    aliases = [name]
    regular_market_times = {
        "market_open": ((None, time(8, 30)),),
        "market_close": ((None, time(15, 15)),),
    }
