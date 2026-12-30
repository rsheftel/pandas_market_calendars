from datetime import time
from typing import Any
from zoneinfo import ZoneInfo

from pandas import DatetimeIndex

from pandas_market_calendars.market_calendar import MarketCalendar


# Weekdays without trading. Dates from 2017-08-24 through 2026-12-25 were checked against the VN-Index.
HOSEClosedDays = [
    # 2015
    "2015-01-01",
    "2015-01-02",
    "2015-02-16",
    "2015-02-17",
    "2015-02-18",
    "2015-02-19",
    "2015-02-20",
    "2015-02-23",
    "2015-04-28",
    "2015-04-29",
    "2015-04-30",
    "2015-05-01",
    "2015-09-02",
    # 2016
    "2016-01-01",
    "2016-02-08",
    "2016-02-09",
    "2016-02-10",
    "2016-02-11",
    "2016-02-12",
    "2016-04-18",
    "2016-05-02",
    "2016-05-03",
    "2016-09-02",
    # 2017
    "2017-01-02",
    "2017-01-26",
    "2017-01-27",
    "2017-01-30",
    "2017-01-31",
    "2017-02-01",
    "2017-04-06",
    "2017-05-01",
    "2017-05-02",
    "2017-09-04",
    # 2018
    "2018-01-01",
    "2018-01-23",
    "2018-01-24",
    "2018-02-14",
    "2018-02-15",
    "2018-02-16",
    "2018-02-19",
    "2018-02-20",
    "2018-04-25",
    "2018-04-30",
    "2018-05-01",
    "2018-09-03",
    "2018-12-31",
    # 2019
    "2019-01-01",
    "2019-02-04",
    "2019-02-05",
    "2019-02-06",
    "2019-02-07",
    "2019-02-08",
    "2019-04-15",
    "2019-04-29",
    "2019-04-30",
    "2019-05-01",
    "2019-09-02",
    # 2020
    "2020-01-01",
    "2020-01-23",
    "2020-01-24",
    "2020-01-27",
    "2020-01-28",
    "2020-01-29",
    "2020-04-02",
    "2020-04-30",
    "2020-05-01",
    "2020-09-02",
    # 2021
    "2021-01-01",
    "2021-02-10",
    "2021-02-11",
    "2021-02-12",
    "2021-02-15",
    "2021-02-16",
    "2021-04-21",
    "2021-04-30",
    "2021-05-03",
    "2021-09-02",
    "2021-09-03",
    # 2022
    "2022-01-03",
    "2022-01-31",
    "2022-02-01",
    "2022-02-02",
    "2022-02-03",
    "2022-02-04",
    "2022-04-11",
    "2022-05-02",
    "2022-05-03",
    "2022-09-01",
    "2022-09-02",
    # 2023
    "2023-01-02",
    "2023-01-20",
    "2023-01-23",
    "2023-01-24",
    "2023-01-25",
    "2023-01-26",
    "2023-05-01",
    "2023-05-02",
    "2023-05-03",
    "2023-09-01",
    "2023-09-04",
    # 2024
    "2024-01-01",
    "2024-02-08",
    "2024-02-09",
    "2024-02-12",
    "2024-02-13",
    "2024-02-14",
    "2024-04-18",
    "2024-04-29",
    "2024-04-30",
    "2024-05-01",
    "2024-09-02",
    "2024-09-03",
    # 2025
    "2025-01-01",
    "2025-01-27",
    "2025-01-28",
    "2025-01-29",
    "2025-01-30",
    "2025-01-31",
    "2025-04-07",
    "2025-04-30",
    "2025-05-01",
    "2025-05-02",
    "2025-09-01",
    "2025-09-02",
    # 2026
    "2026-01-01",
    "2026-01-02",
    "2026-02-16",
    "2026-02-17",
    "2026-02-18",
    "2026-02-19",
    "2026-02-20",
    "2026-04-27",
    "2026-04-30",
    "2026-05-01",
    "2026-08-31",
    "2026-09-01",
    "2026-09-02",
    "2026-11-24",
    # 2027
    "2027-01-01",
    "2027-02-04",
    "2027-02-05",
    "2027-02-08",
    "2027-02-09",
    "2027-02-10",
    "2027-04-16",
    "2027-04-30",
    "2027-05-03",
    "2027-07-27",
    "2027-09-02",
    "2027-09-03",
    "2027-11-24",
]


class HOSEExchangeCalendar(MarketCalendar):
    """
    Exchange calendar for the Ho Chi Minh City Stock Exchange (HOSE), Vietnam

    Open Time: 9:00 AM Asia/Ho_Chi_Minh, the start of the opening auction, which is matched at 9:15 AM
    Break: 11:30 AM to 1:00 PM
    Close Time: 2:45 PM, when the closing auction is matched

    Negotiated trades can be reported until 3:00 PM, which is not included.

    The holidays cover 2015 through 2027. The exchange announces the next year's holidays in December.
    https://web.archive.org/web/20261212162250/https://static2.vietstock.vn/vietstock/2025/12/9/4__20251209_thong_bao_ve_lich_nghi_2026_toan_thi_truong.pdf
    https://www.hsx.vn/lich-giao-dich/hose--thong-bao-ve-viec-cong-bo-lich-nghi-giao-dich-trong-nam-2027/2520608

    Regularly-Observed Holidays:
    - New Year's Day
    - Lunar New Year (Tet)
    - Hung Kings' Commemoration Day
    - Reunification Day (April 30)
    - International Labor Day (May 1)
    - War Invalids and Martyrs' Day (July 27, since 2027)
    - National Day (September 2, two days since 2021)
    - Vietnam Culture Day (November 24, since 2026)

    A holiday on a weekend is taken on a weekday close to it, and the government can declare a Friday or a Monday next
    to a holiday a day off. The Saturday that is worked instead is not a trading day.

    There was no trading on 2018-01-23 and 2018-01-24 because of a technical problem.
    """

    aliases = ["HOSE", "XSTC"]
    regular_market_times = {
        "market_open": ((None, time(9)),),
        "market_close": ((None, time(14, 45)),),
        "break_start": ((None, time(11, 30)),),
        "break_end": ((None, time(13)),),
    }

    @property
    def name(self) -> str:
        return "HOSE"

    @property
    def full_name(self) -> str:
        return "Ho Chi Minh City Stock Exchange"

    @property
    def tz(self) -> Any:
        return ZoneInfo("Asia/Ho_Chi_Minh")

    @property
    def adhoc_holidays(self) -> list[Any]:
        return list(DatetimeIndex(HOSEClosedDays, tz="UTC"))
