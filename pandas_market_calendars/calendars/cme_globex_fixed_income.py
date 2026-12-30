from datetime import time
from typing import Any

from pandas.tseries.holiday import AbstractHolidayCalendar

from pandas_market_calendars.holidays.cme import (
    GoodFriday2009,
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
    USLaborDayStarting1887After2014,
    USLaborDayStarting1887Before2014,
    USLaborDayStarting1887Before2015FridayBefore,
    USMartinLutherKingJrAfter1998Before2015,
    USMartinLutherKingJrAfter1998Before2016FridayBefore,
    USMartinLutherKingJrAfter2015,
    USMemorialDay2013AndPrior,
    USMemorialDay2015AndPriorFridayBefore,
    USMemorialDayAfter2013,
    USPresidentsDayAfter2015,
    USPresidentsDayBefore2015,
    USPresidentsDayBefore2016FridayBefore,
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


class CMEGlobexFixedIncomeCalendar(CMEGlobexBaseExchangeCalendar):
    aliases = ["CME Globex Fixed Income", "CME Globex Interest Rate Products"]

    regular_market_times = {
        "market_open": ((None, time(17), -1),),
        "market_close": ((None, time(16)),),
    }

    """
    Not yet implemented:
        Christmas/New_Years
            5am special open for a couple years (see tests)

    """

    @property
    def name(self) -> str:
        return "CME Globex Fixed Income"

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
    def adhoc_holidays(self) -> list[Any]:
        # Globex rates reopened at 17:00 for the December 6 trade date.
        # https://www.cmegroup.com/notices/ser/2018/12/SER-8289.pdf
        return ["2018-12-05"]

    @property
    def special_closes_adhoc(self) -> list[Any]:
        return [
            (time(15, 15), ["2010-07-02", "2011-07-01"]),
            # On January 9, Globex trading continued for 15 minutes after the noon settlement.
            # https://www.cmegroup.com/content/dam/cmegroup/notices/ser/2025/01/ser-9499r.pdf
            (time(12, 15), ["2010-12-31", "2025-01-09"]),
        ]

    @property
    def special_closes(self) -> list[Any]:
        # Source https://www.cmegroup.com/tools-information/holiday-calendar.html
        return [
            (
                time(12),
                AbstractHolidayCalendar(
                    rules=[
                        USMartinLutherKingJrAfter1998Before2015,
                        USMartinLutherKingJrAfter2015,
                        USPresidentsDayBefore2015,
                        USPresidentsDayAfter2015,
                        USMemorialDay2013AndPrior,
                        USMemorialDayAfter2013,
                        USIndependenceDayBefore2014,
                        USIndependenceDayAfter2014,
                        USLaborDayStarting1887Before2014,
                        USLaborDayStarting1887After2014,
                        USThanksgivingBefore2014,
                        USThanksgivingAfter2014,
                        USJuneteenthAfter2022,
                    ]
                ),
            ),
            (
                time(15, 15),
                AbstractHolidayCalendar(
                    rules=[
                        USMartinLutherKingJrAfter1998Before2016FridayBefore,
                        USPresidentsDayBefore2016FridayBefore,
                        GoodFriday2009,
                        USMemorialDay2015AndPriorFridayBefore,
                        USLaborDayStarting1887Before2015FridayBefore,
                    ]
                ),
            ),
            (
                time(12, 15),
                AbstractHolidayCalendar(
                    rules=[
                        USThanksgivingFriday,
                        ChristmasEveInOrAfter1993,
                    ]
                ),
            ),
            (
                time(10, 15),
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
