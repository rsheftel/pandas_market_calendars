from datetime import time
from typing import Any
from zoneinfo import ZoneInfo

from pandas.tseries.holiday import AbstractHolidayCalendar

from pandas_market_calendars.holidays.cme import (
    GoodFriday2010,
    GoodFriday2012,
    GoodFriday2015,
    GoodFriday2021,
    GoodFriday2022,
    GoodFridayAfter2022JobsReport,
    GoodFridayAfter2022NoJobsReport,
    GoodFridayBefore2021NotEarlyClose,
    USIndependenceDayAfter2014,
    USIndependenceDayBefore2014,
    USIndependenceDayBefore2022PreviousDay,
    USLaborDayStarting1887After2014,
    USLaborDayStarting1887Before2014,
    USMartinLutherKingJrAfter1998Before2015,
    USMartinLutherKingJrAfter2015,
    USMemorialDay2013AndPrior,
    USMemorialDayAfter2013,
    USPresidentsDayAfter2015,
    USPresidentsDayBefore2015,
    USThanksgivingAfter2014,
    USThanksgivingBefore2014,
    USThanksgivingFriday,
)
from pandas_market_calendars.holidays.us import (
    Christmas,
    ChristmasEveInOrAfter1993,
    USJuneteenthAfter2022,
    USNewYearsDay,
)

from .cme_globex_base import CMEGlobexBaseExchangeCalendar


class CMEGlobexEquitiesExchangeCalendar(CMEGlobexBaseExchangeCalendar):
    """CME Globex U.S. equity index hours.

    International equity indexes kept regular hours on the 2018 and 2025
    National Days of Mourning and do not follow this schedule on those dates.
    """

    aliases = ["CME Globex Equity"]

    regular_market_times = {
        "market_open": ((None, time(17), -1),),  # offset by -1 day
        "market_close": ((None, time(16)),),
    }

    @property
    def tz(self) -> Any:
        return ZoneInfo("America/Chicago")

    @property
    def name(self) -> str:
        """
        Name of the market

        :return: string name
        """
        return "CME Globex Equities"

    @property
    def regular_holidays(self) -> Any:
        return AbstractHolidayCalendar(
            rules=[
                USNewYearsDay,
                GoodFridayBefore2021NotEarlyClose,
                GoodFriday2022,
                GoodFridayAfter2022NoJobsReport,
                Christmas,
            ]
        )

    @property
    def special_closes_adhoc(self) -> list[Any]:
        # U.S. equity index futures traded overnight on both National Days of Mourning.
        # https://www.cmegroup.com/notices/ser/2018/12/SER-8289.pdf
        # https://www.cmegroup.com/content/dam/cmegroup/notices/ser/2025/01/ser-9499r.pdf
        return [(time(8, 30), ["2018-12-05", "2025-01-09"])]

    @property
    def special_closes(self) -> list[Any]:
        # Source https://www.cmegroup.com/tools-information/holiday-calendar.html
        return [
            (
                time(10, 30),
                AbstractHolidayCalendar(
                    rules=[
                        USMartinLutherKingJrAfter1998Before2015,
                        USPresidentsDayBefore2015,
                        USMemorialDay2013AndPrior,
                        USIndependenceDayBefore2014,
                        USLaborDayStarting1887Before2014,
                        USThanksgivingBefore2014,
                    ]
                ),
            ),
            (
                time(12, 15),
                AbstractHolidayCalendar(
                    rules=[
                        USIndependenceDayBefore2022PreviousDay,
                        USThanksgivingFriday,
                        ChristmasEveInOrAfter1993,
                    ]
                ),
            ),
            (
                time(12),
                AbstractHolidayCalendar(
                    rules=[
                        USMartinLutherKingJrAfter2015,
                        USPresidentsDayAfter2015,
                        USMemorialDayAfter2013,
                        USIndependenceDayAfter2014,
                        USLaborDayStarting1887After2014,
                        USThanksgivingAfter2014,
                        USJuneteenthAfter2022,
                    ]
                ),
            ),
            (
                time(8, 15),
                AbstractHolidayCalendar(
                    rules=[
                        GoodFriday2010,
                        GoodFriday2012,
                        GoodFriday2015,
                        GoodFriday2021,
                        GoodFridayAfter2022JobsReport,
                    ]
                ),
            ),
        ]
