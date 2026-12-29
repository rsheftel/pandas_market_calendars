from datetime import time
from typing import Any, Literal
from zoneinfo import ZoneInfo

from pandas import DatetimeIndex, Timedelta, Timestamp, date_range
from pandas.tseries.offsets import CustomBusinessDay

from pandas_market_calendars.calendar_utils import Day_Anchor, Month_Anchor
from pandas_market_calendars.market_calendar import FRIDAY, MarketCalendar


TASEClosedDay = [
    # 2005
    Timestamp("2005-04-24", tz="Asia/Jerusalem"),
    Timestamp("2005-05-11", tz="Asia/Jerusalem"),
    Timestamp("2005-05-12", tz="Asia/Jerusalem"),
    Timestamp("2005-06-12", tz="Asia/Jerusalem"),
    Timestamp("2005-06-13", tz="Asia/Jerusalem"),
    Timestamp("2005-08-14", tz="Asia/Jerusalem"),
    Timestamp("2005-10-03", tz="Asia/Jerusalem"),
    Timestamp("2005-10-04", tz="Asia/Jerusalem"),
    Timestamp("2005-10-05", tz="Asia/Jerusalem"),
    Timestamp("2005-10-12", tz="Asia/Jerusalem"),
    Timestamp("2005-10-13", tz="Asia/Jerusalem"),
    Timestamp("2005-10-17", tz="Asia/Jerusalem"),
    Timestamp("2005-10-18", tz="Asia/Jerusalem"),
    Timestamp("2005-10-24", tz="Asia/Jerusalem"),
    Timestamp("2005-10-25", tz="Asia/Jerusalem"),
    # 2006
    Timestamp("2006-03-14", tz="Asia/Jerusalem"),
    Timestamp("2006-04-12", tz="Asia/Jerusalem"),
    Timestamp("2006-04-13", tz="Asia/Jerusalem"),
    Timestamp("2006-04-18", tz="Asia/Jerusalem"),
    Timestamp("2006-04-19", tz="Asia/Jerusalem"),
    Timestamp("2006-05-02", tz="Asia/Jerusalem"),
    Timestamp("2006-05-03", tz="Asia/Jerusalem"),
    Timestamp("2006-06-01", tz="Asia/Jerusalem"),
    Timestamp("2006-08-03", tz="Asia/Jerusalem"),
    Timestamp("2006-09-24", tz="Asia/Jerusalem"),
    Timestamp("2006-10-01", tz="Asia/Jerusalem"),
    Timestamp("2006-10-02", tz="Asia/Jerusalem"),
    # 2007
    Timestamp("2007-03-04", tz="Asia/Jerusalem"),
    Timestamp("2007-04-02", tz="Asia/Jerusalem"),
    Timestamp("2007-04-03", tz="Asia/Jerusalem"),
    Timestamp("2007-04-08", tz="Asia/Jerusalem"),
    Timestamp("2007-04-09", tz="Asia/Jerusalem"),
    Timestamp("2007-04-23", tz="Asia/Jerusalem"),
    Timestamp("2007-04-24", tz="Asia/Jerusalem"),
    Timestamp("2007-05-22", tz="Asia/Jerusalem"),
    Timestamp("2007-05-23", tz="Asia/Jerusalem"),
    Timestamp("2007-07-24", tz="Asia/Jerusalem"),
    Timestamp("2007-09-12", tz="Asia/Jerusalem"),
    Timestamp("2007-09-13", tz="Asia/Jerusalem"),
    Timestamp("2007-09-26", tz="Asia/Jerusalem"),
    Timestamp("2007-09-27", tz="Asia/Jerusalem"),
    Timestamp("2007-10-03", tz="Asia/Jerusalem"),
    Timestamp("2007-10-04", tz="Asia/Jerusalem"),
    # 2008
    Timestamp("2008-04-20", tz="Asia/Jerusalem"),
    Timestamp("2008-05-07", tz="Asia/Jerusalem"),
    Timestamp("2008-05-08", tz="Asia/Jerusalem"),
    Timestamp("2008-06-08", tz="Asia/Jerusalem"),
    Timestamp("2008-06-09", tz="Asia/Jerusalem"),
    Timestamp("2008-08-10", tz="Asia/Jerusalem"),
    Timestamp("2008-09-29", tz="Asia/Jerusalem"),
    Timestamp("2008-09-30", tz="Asia/Jerusalem"),
    Timestamp("2008-10-01", tz="Asia/Jerusalem"),
    Timestamp("2008-10-08", tz="Asia/Jerusalem"),
    Timestamp("2008-10-09", tz="Asia/Jerusalem"),
    Timestamp("2008-10-13", tz="Asia/Jerusalem"),
    Timestamp("2008-10-14", tz="Asia/Jerusalem"),
    Timestamp("2008-10-20", tz="Asia/Jerusalem"),
    Timestamp("2008-10-21", tz="Asia/Jerusalem"),
    # 2009
    Timestamp("2009-03-10", tz="Asia/Jerusalem"),
    Timestamp("2009-04-08", tz="Asia/Jerusalem"),
    Timestamp("2009-04-09", tz="Asia/Jerusalem"),
    Timestamp("2009-04-14", tz="Asia/Jerusalem"),
    Timestamp("2009-04-15", tz="Asia/Jerusalem"),
    Timestamp("2009-04-28", tz="Asia/Jerusalem"),
    Timestamp("2009-04-29", tz="Asia/Jerusalem"),
    Timestamp("2009-05-28", tz="Asia/Jerusalem"),
    Timestamp("2009-07-30", tz="Asia/Jerusalem"),
    Timestamp("2009-09-20", tz="Asia/Jerusalem"),
    Timestamp("2009-09-27", tz="Asia/Jerusalem"),
    Timestamp("2009-09-28", tz="Asia/Jerusalem"),
    # 2010
    Timestamp("2010-02-28", tz="Asia/Jerusalem"),
    Timestamp("2010-03-29", tz="Asia/Jerusalem"),
    Timestamp("2010-03-30", tz="Asia/Jerusalem"),
    Timestamp("2010-04-04", tz="Asia/Jerusalem"),
    Timestamp("2010-04-05", tz="Asia/Jerusalem"),
    Timestamp("2010-04-19", tz="Asia/Jerusalem"),
    Timestamp("2010-04-20", tz="Asia/Jerusalem"),
    Timestamp("2010-05-18", tz="Asia/Jerusalem"),
    Timestamp("2010-05-19", tz="Asia/Jerusalem"),
    Timestamp("2010-07-20", tz="Asia/Jerusalem"),
    Timestamp("2010-09-08", tz="Asia/Jerusalem"),
    Timestamp("2010-09-09", tz="Asia/Jerusalem"),
    Timestamp("2010-09-22", tz="Asia/Jerusalem"),
    Timestamp("2010-09-23", tz="Asia/Jerusalem"),
    Timestamp("2010-09-29", tz="Asia/Jerusalem"),
    Timestamp("2010-09-30", tz="Asia/Jerusalem"),
    # 2011
    Timestamp("2011-03-20", tz="Asia/Jerusalem"),
    Timestamp("2011-04-18", tz="Asia/Jerusalem"),
    Timestamp("2011-04-19", tz="Asia/Jerusalem"),
    Timestamp("2011-04-24", tz="Asia/Jerusalem"),
    Timestamp("2011-04-25", tz="Asia/Jerusalem"),
    Timestamp("2011-05-09", tz="Asia/Jerusalem"),
    Timestamp("2011-05-10", tz="Asia/Jerusalem"),
    Timestamp("2011-06-07", tz="Asia/Jerusalem"),
    Timestamp("2011-06-08", tz="Asia/Jerusalem"),
    Timestamp("2011-08-09", tz="Asia/Jerusalem"),
    Timestamp("2011-09-28", tz="Asia/Jerusalem"),
    Timestamp("2011-09-29", tz="Asia/Jerusalem"),
    Timestamp("2011-10-12", tz="Asia/Jerusalem"),
    Timestamp("2011-10-13", tz="Asia/Jerusalem"),
    Timestamp("2011-10-19", tz="Asia/Jerusalem"),
    Timestamp("2011-10-20", tz="Asia/Jerusalem"),
    # 2012
    Timestamp("2012-03-08", tz="Asia/Jerusalem"),
    Timestamp("2012-04-12", tz="Asia/Jerusalem"),
    Timestamp("2012-04-25", tz="Asia/Jerusalem"),
    Timestamp("2012-04-26", tz="Asia/Jerusalem"),
    Timestamp("2012-05-27", tz="Asia/Jerusalem"),
    Timestamp("2012-07-29", tz="Asia/Jerusalem"),
    Timestamp("2012-09-16", tz="Asia/Jerusalem"),
    Timestamp("2012-09-17", tz="Asia/Jerusalem"),
    Timestamp("2012-09-18", tz="Asia/Jerusalem"),
    Timestamp("2012-09-25", tz="Asia/Jerusalem"),
    Timestamp("2012-09-26", tz="Asia/Jerusalem"),
    Timestamp("2012-09-30", tz="Asia/Jerusalem"),
    Timestamp("2012-10-01", tz="Asia/Jerusalem"),
    Timestamp("2012-10-07", tz="Asia/Jerusalem"),
    Timestamp("2012-10-08", tz="Asia/Jerusalem"),
    # 2013
    # Knesset election day, no trading: https://en.globes.co.il/en/article-1000815959
    Timestamp("2013-01-22", tz="Asia/Jerusalem"),
    Timestamp("2013-02-24", tz="Asia/Jerusalem"),
    Timestamp("2013-03-25", tz="Asia/Jerusalem"),
    Timestamp("2013-03-26", tz="Asia/Jerusalem"),
    Timestamp("2013-03-31", tz="Asia/Jerusalem"),
    Timestamp("2013-04-01", tz="Asia/Jerusalem"),
    Timestamp("2013-04-15", tz="Asia/Jerusalem"),
    Timestamp("2013-04-16", tz="Asia/Jerusalem"),
    Timestamp("2013-05-14", tz="Asia/Jerusalem"),
    Timestamp("2013-05-15", tz="Asia/Jerusalem"),
    Timestamp("2013-07-16", tz="Asia/Jerusalem"),
    Timestamp("2013-09-04", tz="Asia/Jerusalem"),
    Timestamp("2013-09-05", tz="Asia/Jerusalem"),
    Timestamp("2013-09-18", tz="Asia/Jerusalem"),
    Timestamp("2013-09-19", tz="Asia/Jerusalem"),
    Timestamp("2013-09-25", tz="Asia/Jerusalem"),
    Timestamp("2013-09-26", tz="Asia/Jerusalem"),
    # 2014
    Timestamp("2014-03-16", tz="Asia/Jerusalem"),
    Timestamp("2014-04-14", tz="Asia/Jerusalem"),
    Timestamp("2014-04-15", tz="Asia/Jerusalem"),
    Timestamp("2014-04-20", tz="Asia/Jerusalem"),
    Timestamp("2014-04-21", tz="Asia/Jerusalem"),
    Timestamp("2014-05-05", tz="Asia/Jerusalem"),
    Timestamp("2014-05-06", tz="Asia/Jerusalem"),
    Timestamp("2014-06-03", tz="Asia/Jerusalem"),
    Timestamp("2014-06-04", tz="Asia/Jerusalem"),
    Timestamp("2014-08-05", tz="Asia/Jerusalem"),
    Timestamp("2014-09-24", tz="Asia/Jerusalem"),
    Timestamp("2014-09-25", tz="Asia/Jerusalem"),
    Timestamp("2014-10-08", tz="Asia/Jerusalem"),
    Timestamp("2014-10-09", tz="Asia/Jerusalem"),
    Timestamp("2014-10-15", tz="Asia/Jerusalem"),
    Timestamp("2014-10-16", tz="Asia/Jerusalem"),
    # 2015
    Timestamp("2015-03-05", tz="Asia/Jerusalem"),
    # Knesset election day, no trading:
    # https://www.prnewswire.com/news-releases/tel-aviv-stock-exchange-weekly-review-15-19-march-2015-296897861.html
    Timestamp("2015-03-17", tz="Asia/Jerusalem"),
    Timestamp("2015-04-09", tz="Asia/Jerusalem"),
    Timestamp("2015-04-22", tz="Asia/Jerusalem"),
    Timestamp("2015-04-23", tz="Asia/Jerusalem"),
    Timestamp("2015-05-24", tz="Asia/Jerusalem"),
    Timestamp("2015-07-26", tz="Asia/Jerusalem"),
    Timestamp("2015-09-13", tz="Asia/Jerusalem"),
    Timestamp("2015-09-14", tz="Asia/Jerusalem"),
    Timestamp("2015-09-15", tz="Asia/Jerusalem"),
    Timestamp("2015-09-22", tz="Asia/Jerusalem"),
    Timestamp("2015-09-23", tz="Asia/Jerusalem"),
    Timestamp("2015-09-27", tz="Asia/Jerusalem"),
    Timestamp("2015-09-28", tz="Asia/Jerusalem"),
    Timestamp("2015-10-04", tz="Asia/Jerusalem"),
    Timestamp("2015-10-05", tz="Asia/Jerusalem"),
    # 2016
    Timestamp("2016-03-24", tz="Asia/Jerusalem"),
    Timestamp("2016-04-28", tz="Asia/Jerusalem"),
    Timestamp("2016-05-11", tz="Asia/Jerusalem"),
    Timestamp("2016-05-12", tz="Asia/Jerusalem"),
    Timestamp("2016-06-12", tz="Asia/Jerusalem"),
    Timestamp("2016-08-14", tz="Asia/Jerusalem"),
    Timestamp("2016-10-02", tz="Asia/Jerusalem"),
    Timestamp("2016-10-03", tz="Asia/Jerusalem"),
    Timestamp("2016-10-04", tz="Asia/Jerusalem"),
    Timestamp("2016-10-11", tz="Asia/Jerusalem"),
    Timestamp("2016-10-12", tz="Asia/Jerusalem"),
    Timestamp("2016-10-16", tz="Asia/Jerusalem"),
    Timestamp("2016-10-17", tz="Asia/Jerusalem"),
    Timestamp("2016-10-23", tz="Asia/Jerusalem"),
    Timestamp("2016-10-24", tz="Asia/Jerusalem"),
    # 2017
    Timestamp("2017-03-12", tz="Asia/Jerusalem"),
    Timestamp("2017-04-10", tz="Asia/Jerusalem"),
    Timestamp("2017-04-11", tz="Asia/Jerusalem"),
    Timestamp("2017-04-16", tz="Asia/Jerusalem"),
    Timestamp("2017-04-17", tz="Asia/Jerusalem"),
    Timestamp("2017-05-01", tz="Asia/Jerusalem"),
    Timestamp("2017-05-02", tz="Asia/Jerusalem"),
    Timestamp("2017-05-30", tz="Asia/Jerusalem"),
    Timestamp("2017-05-31", tz="Asia/Jerusalem"),
    Timestamp("2017-08-01", tz="Asia/Jerusalem"),
    Timestamp("2017-09-20", tz="Asia/Jerusalem"),
    Timestamp("2017-09-21", tz="Asia/Jerusalem"),
    Timestamp("2017-10-04", tz="Asia/Jerusalem"),
    Timestamp("2017-10-05", tz="Asia/Jerusalem"),
    Timestamp("2017-10-11", tz="Asia/Jerusalem"),
    Timestamp("2017-10-12", tz="Asia/Jerusalem"),
    # 2018
    Timestamp("2018-03-01", tz="Asia/Jerusalem"),
    Timestamp("2018-04-05", tz="Asia/Jerusalem"),
    Timestamp("2018-04-18", tz="Asia/Jerusalem"),
    Timestamp("2018-04-19", tz="Asia/Jerusalem"),
    Timestamp("2018-05-20", tz="Asia/Jerusalem"),
    Timestamp("2018-07-22", tz="Asia/Jerusalem"),
    Timestamp("2018-09-09", tz="Asia/Jerusalem"),
    Timestamp("2018-09-10", tz="Asia/Jerusalem"),
    Timestamp("2018-09-11", tz="Asia/Jerusalem"),
    Timestamp("2018-09-18", tz="Asia/Jerusalem"),
    Timestamp("2018-09-19", tz="Asia/Jerusalem"),
    Timestamp("2018-09-23", tz="Asia/Jerusalem"),
    Timestamp("2018-09-24", tz="Asia/Jerusalem"),
    Timestamp("2018-09-30", tz="Asia/Jerusalem"),
    Timestamp("2018-10-01", tz="Asia/Jerusalem"),
    # Municipal election day, no trading: https://www.globes.co.il/news/article.aspx?did=1001258585
    Timestamp("2018-10-30", tz="Asia/Jerusalem"),
    # 2019
    Timestamp("2019-03-21", tz="Asia/Jerusalem"),
    Timestamp("2019-04-09", tz="Asia/Jerusalem"),
    Timestamp("2019-04-25", tz="Asia/Jerusalem"),
    Timestamp("2019-04-26", tz="Asia/Jerusalem"),
    Timestamp("2019-05-08", tz="Asia/Jerusalem"),
    Timestamp("2019-05-09", tz="Asia/Jerusalem"),
    Timestamp("2019-06-09", tz="Asia/Jerusalem"),
    Timestamp("2019-08-11", tz="Asia/Jerusalem"),
    Timestamp("2019-09-17", tz="Asia/Jerusalem"),
    Timestamp("2019-09-29", tz="Asia/Jerusalem"),
    Timestamp("2019-09-30", tz="Asia/Jerusalem"),
    Timestamp("2019-10-01", tz="Asia/Jerusalem"),
    Timestamp("2019-10-08", tz="Asia/Jerusalem"),
    Timestamp("2019-10-09", tz="Asia/Jerusalem"),
    Timestamp("2019-10-13", tz="Asia/Jerusalem"),
    Timestamp("2019-10-14", tz="Asia/Jerusalem"),
    Timestamp("2019-10-20", tz="Asia/Jerusalem"),
    Timestamp("2019-10-21", tz="Asia/Jerusalem"),
    # 2020
    Timestamp("2020-03-02", tz="Asia/Jerusalem"),
    Timestamp("2020-03-10", tz="Asia/Jerusalem"),
    Timestamp("2020-04-08", tz="Asia/Jerusalem"),
    Timestamp("2020-04-09", tz="Asia/Jerusalem"),
    Timestamp("2020-04-14", tz="Asia/Jerusalem"),
    Timestamp("2020-04-15", tz="Asia/Jerusalem"),
    Timestamp("2020-04-28", tz="Asia/Jerusalem"),
    Timestamp("2020-04-29", tz="Asia/Jerusalem"),
    Timestamp("2020-05-28", tz="Asia/Jerusalem"),
    Timestamp("2020-05-29", tz="Asia/Jerusalem"),
    Timestamp("2020-07-30", tz="Asia/Jerusalem"),
    Timestamp("2020-09-20", tz="Asia/Jerusalem"),
    Timestamp("2020-09-27", tz="Asia/Jerusalem"),
    Timestamp("2020-09-28", tz="Asia/Jerusalem"),
    # 2021
    Timestamp("2021-02-26", tz="Asia/Jerusalem"),
    # Knesset election day, no trading: https://www.globes.co.il/news/article.aspx?did=1001364832
    Timestamp("2021-03-23", tz="Asia/Jerusalem"),
    Timestamp("2021-03-28", tz="Asia/Jerusalem"),
    Timestamp("2021-04-02", tz="Asia/Jerusalem"),
    Timestamp("2021-04-14", tz="Asia/Jerusalem"),
    Timestamp("2021-04-15", tz="Asia/Jerusalem"),
    Timestamp("2021-05-16", tz="Asia/Jerusalem"),
    Timestamp("2021-05-17", tz="Asia/Jerusalem"),
    Timestamp("2021-07-18", tz="Asia/Jerusalem"),
    Timestamp("2021-09-06", tz="Asia/Jerusalem"),
    Timestamp("2021-09-07", tz="Asia/Jerusalem"),
    Timestamp("2021-09-08", tz="Asia/Jerusalem"),
    Timestamp("2021-09-15", tz="Asia/Jerusalem"),
    Timestamp("2021-09-16", tz="Asia/Jerusalem"),
    Timestamp("2021-09-20", tz="Asia/Jerusalem"),
    Timestamp("2021-09-21", tz="Asia/Jerusalem"),
    Timestamp("2021-09-27", tz="Asia/Jerusalem"),
    Timestamp("2021-09-28", tz="Asia/Jerusalem"),
    # 2022
    Timestamp("2022-03-17", tz="Asia/Jerusalem"),
    Timestamp("2022-03-18", tz="Asia/Jerusalem"),
    Timestamp("2022-04-15", tz="Asia/Jerusalem"),
    Timestamp("2022-04-21", tz="Asia/Jerusalem"),
    Timestamp("2022-04-22", tz="Asia/Jerusalem"),
    # Memorial Day, no trading: https://www.globes.co.il/news/article.aspx?did=1001410913
    Timestamp("2022-05-04", tz="Asia/Jerusalem"),
    Timestamp("2022-05-05", tz="Asia/Jerusalem"),
    Timestamp("2022-06-05", tz="Asia/Jerusalem"),
    Timestamp("2022-08-07", tz="Asia/Jerusalem"),
    Timestamp("2022-09-25", tz="Asia/Jerusalem"),
    Timestamp("2022-09-26", tz="Asia/Jerusalem"),
    Timestamp("2022-09-27", tz="Asia/Jerusalem"),
    Timestamp("2022-10-04", tz="Asia/Jerusalem"),
    Timestamp("2022-10-05", tz="Asia/Jerusalem"),
    Timestamp("2022-10-09", tz="Asia/Jerusalem"),
    Timestamp("2022-10-10", tz="Asia/Jerusalem"),
    Timestamp("2022-10-16", tz="Asia/Jerusalem"),
    Timestamp("2022-10-17", tz="Asia/Jerusalem"),
    Timestamp("2022-11-01", tz="Asia/Jerusalem"),
    # 2023
    Timestamp("2023-03-07", tz="Asia/Jerusalem"),
    Timestamp("2023-04-05", tz="Asia/Jerusalem"),
    Timestamp("2023-04-06", tz="Asia/Jerusalem"),
    Timestamp("2023-04-11", tz="Asia/Jerusalem"),
    Timestamp("2023-04-12", tz="Asia/Jerusalem"),
    Timestamp("2023-04-25", tz="Asia/Jerusalem"),
    Timestamp("2023-04-26", tz="Asia/Jerusalem"),
    Timestamp("2023-05-25", tz="Asia/Jerusalem"),
    Timestamp("2023-05-26", tz="Asia/Jerusalem"),
    Timestamp("2023-07-27", tz="Asia/Jerusalem"),
    Timestamp("2023-09-15", tz="Asia/Jerusalem"),
    Timestamp("2023-09-17", tz="Asia/Jerusalem"),
    Timestamp("2023-09-24", tz="Asia/Jerusalem"),
    Timestamp("2023-09-25", tz="Asia/Jerusalem"),
    Timestamp("2023-09-29", tz="Asia/Jerusalem"),
    Timestamp("2023-10-06", tz="Asia/Jerusalem"),
    # 2024
    # Municipal election day, no trading: https://www.globes.co.il/news/article.aspx?did=1001472292
    Timestamp("2024-02-27", tz="Asia/Jerusalem"),
    Timestamp("2024-03-24", tz="Asia/Jerusalem"),
    Timestamp("2024-04-22", tz="Asia/Jerusalem"),
    Timestamp("2024-04-23", tz="Asia/Jerusalem"),
    Timestamp("2024-04-28", tz="Asia/Jerusalem"),
    Timestamp("2024-04-29", tz="Asia/Jerusalem"),
    Timestamp("2024-05-13", tz="Asia/Jerusalem"),
    Timestamp("2024-05-14", tz="Asia/Jerusalem"),
    Timestamp("2024-06-11", tz="Asia/Jerusalem"),
    Timestamp("2024-06-12", tz="Asia/Jerusalem"),
    Timestamp("2024-08-13", tz="Asia/Jerusalem"),
    Timestamp("2024-10-02", tz="Asia/Jerusalem"),
    Timestamp("2024-10-03", tz="Asia/Jerusalem"),
    Timestamp("2024-10-04", tz="Asia/Jerusalem"),
    Timestamp("2024-10-11", tz="Asia/Jerusalem"),
    Timestamp("2024-10-16", tz="Asia/Jerusalem"),
    Timestamp("2024-10-17", tz="Asia/Jerusalem"),
    Timestamp("2024-10-23", tz="Asia/Jerusalem"),
    Timestamp("2024-10-24", tz="Asia/Jerusalem"),
    # 2025
    Timestamp("2025-03-14", tz="Asia/Jerusalem"),
    Timestamp("2025-04-13", tz="Asia/Jerusalem"),
    Timestamp("2025-04-18", tz="Asia/Jerusalem"),
    Timestamp("2025-04-30", tz="Asia/Jerusalem"),
    Timestamp("2025-05-01", tz="Asia/Jerusalem"),
    Timestamp("2025-06-01", tz="Asia/Jerusalem"),
    Timestamp("2025-06-02", tz="Asia/Jerusalem"),
    Timestamp("2025-08-03", tz="Asia/Jerusalem"),
    Timestamp("2025-09-22", tz="Asia/Jerusalem"),
    Timestamp("2025-09-23", tz="Asia/Jerusalem"),
    Timestamp("2025-09-24", tz="Asia/Jerusalem"),
    Timestamp("2025-10-01", tz="Asia/Jerusalem"),
    Timestamp("2025-10-02", tz="Asia/Jerusalem"),
    Timestamp("2025-10-06", tz="Asia/Jerusalem"),
    Timestamp("2025-10-07", tz="Asia/Jerusalem"),
    Timestamp("2025-10-13", tz="Asia/Jerusalem"),
    Timestamp("2025-10-14", tz="Asia/Jerusalem"),
    # 2026 (Monday-Friday trading week from 2026-01-05)
    Timestamp("2026-03-03", tz="Asia/Jerusalem"),
    Timestamp("2026-04-01", tz="Asia/Jerusalem"),
    Timestamp("2026-04-02", tz="Asia/Jerusalem"),
    Timestamp("2026-04-07", tz="Asia/Jerusalem"),
    Timestamp("2026-04-08", tz="Asia/Jerusalem"),
    Timestamp("2026-04-21", tz="Asia/Jerusalem"),
    Timestamp("2026-04-22", tz="Asia/Jerusalem"),
    Timestamp("2026-05-21", tz="Asia/Jerusalem"),
    Timestamp("2026-05-22", tz="Asia/Jerusalem"),
    Timestamp("2026-07-23", tz="Asia/Jerusalem"),
    Timestamp("2026-09-11", tz="Asia/Jerusalem"),
    Timestamp("2026-09-18", tz="Asia/Jerusalem"),
    Timestamp("2026-09-21", tz="Asia/Jerusalem"),
    Timestamp("2026-09-25", tz="Asia/Jerusalem"),
    Timestamp("2026-10-02", tz="Asia/Jerusalem"),
    Timestamp("2026-10-27", tz="Asia/Jerusalem"),
    # 2027
    Timestamp("2027-03-23", tz="Asia/Jerusalem"),
    Timestamp("2027-04-21", tz="Asia/Jerusalem"),
    Timestamp("2027-04-22", tz="Asia/Jerusalem"),
    Timestamp("2027-04-27", tz="Asia/Jerusalem"),
    Timestamp("2027-04-28", tz="Asia/Jerusalem"),
    Timestamp("2027-05-11", tz="Asia/Jerusalem"),
    Timestamp("2027-05-12", tz="Asia/Jerusalem"),
    Timestamp("2027-06-10", tz="Asia/Jerusalem"),
    Timestamp("2027-06-11", tz="Asia/Jerusalem"),
    Timestamp("2027-08-12", tz="Asia/Jerusalem"),
    Timestamp("2027-10-01", tz="Asia/Jerusalem"),
    Timestamp("2027-10-08", tz="Asia/Jerusalem"),
    Timestamp("2027-10-11", tz="Asia/Jerusalem"),
    Timestamp("2027-10-15", tz="Asia/Jerusalem"),
    Timestamp("2027-10-22", tz="Asia/Jerusalem"),
]

# First and last day of the Passover and Sukkot interim days (Chol HaMoed), which close early. Fridays from 2026 are not
# listed, because they keep the Friday close: https://www.tase.co.il/en/content/knowledge_center/trading_vacation_schedule/
TASEInterimDays = [
    ("2019-04-21", "2019-04-24"),
    ("2019-10-15", "2019-10-17"),
    ("2020-04-12", "2020-04-13"),
    ("2020-10-04", "2020-10-08"),
    ("2021-03-29", "2021-04-01"),
    ("2021-09-22", "2021-09-26"),
    ("2022-04-17", "2022-04-20"),
    ("2022-10-11", "2022-10-13"),
    ("2023-04-09", "2023-04-10"),
    ("2023-10-01", "2023-10-05"),
    ("2024-04-24", "2024-04-25"),
    ("2024-10-20", "2024-10-22"),
    ("2025-04-14", "2025-04-17"),
    ("2025-10-08", "2025-10-12"),
    ("2026-04-06", "2026-04-06"),
    ("2026-09-28", "2026-10-01"),
    ("2027-04-26", "2027-04-26"),
    ("2027-10-18", "2027-10-21"),
]


class TASEExchangeCalendar(MarketCalendar):
    """
    Exchange calendar for TASE Stock Exchange

    TASE moved from a Sunday-Thursday to a Monday-Friday trading week effective
    2026-01-05; the last Sunday session was 2026-01-04. Friday sessions close
    early, ahead of Shabbat.
    https://www.tase.co.il/en/content/knowledge_center/trading_vacation_schedule/

    Note the dates before 2026 are only checked against 2020 and 2021
    https://info.tase.co.il/Eng/about_tase/corporate/Pages/vacation_schedule.aspx

    The holidays start in 2005. Before 2019 they are the ones of exchange_calendars, plus the election days with a source

    Opening times for the regular trading of equities (not including closing auction call)
    Open Time: 10:00 AM Asia/Jerusalem (9:45 AM until 2020-01-30)
    Close Time: 5:14 PM Asia/Jerusalem (4:14 PM until 2013-06-13)
    Friday Close Time: 1:34 PM Asia/Jerusalem
    Sunday Close Time until 2026-01-04: 3:39 PM Asia/Jerusalem (4:14 PM until 2020-03-01)
    Close Time on the interim days of Passover and Sukkot: 2:14 PM Asia/Jerusalem

    Trading closed an hour later from 2013-06-16, except on Sundays, and Sundays closed earlier from 2020-03-08
    https://www.prnewswire.com/news-releases/extension-of-tel-aviv-stock-exchange-trading-hours-starting-16-june-2013-209154911.html
    https://focus.world-exchanges.org/articles/tase-announces-new-trading-hours

    The open is that of the shares in the TASE indices, which moved from 9:45 to 10:00 on 2020-02-02 (same links)

    Daylight Saving Time in Israel comes into effect on the Friday before the last Sunday in March, and lasts until the
    last Sunday in October.
    During the Daylight Saving time period the clock will be UTC+3, and for the rest of the year UTC+2.

    Regularly-Observed Holidays (not necessarily in order):
    - Purim
    - Passover_I_Eve
    - Passover_I
    - Passover_II_Eve
    - Passover_II
    - Independence_Day
    - Yom_HaZikaron
    - Shavuot_Eve
    - Shavuot
    - Tisha_beAv
    - Jewish_New_Year_Eve
    - Jewish_New_Year_I
    - Jewish_New_Year_II
    - Yom_Kippur_Eve
    - Yom_Kippur
    - Sukkoth_Eve
    - Sukkoth
    - Simchat_Tora_Eve
    - Simchat_Tora
    """

    aliases = ["TASE"]
    regular_market_times = {
        "market_open": ((None, time(9, 45)), ("2020-02-02", time(10))),
        "market_close": ((None, time(16, 14)), ("2013-06-16", time(17, 14))),
    }

    # Last session of the Sunday-Thursday trading week; Monday-Friday trading
    # started 2026-01-05
    _sunday_end = Timestamp("2026-01-04", tz="UTC")

    @property
    def name(self) -> str:
        return "TASE"

    @property
    def full_name(self) -> str:
        return "Tel Aviv Stock Exchange"

    @property
    def tz(self) -> Any:
        return ZoneInfo("Asia/Jerusalem")

    @property
    def adhoc_holidays(self) -> list[Any]:
        return TASEClosedDay

    @property
    def weekmask(self) -> str:
        return "Mon Tue Wed Thu Fri"

    @property
    def weekmask_pre_2026(self) -> str:
        return "Sun Mon Tue Wed Thu"

    def holidays_pre_2026(self) -> CustomBusinessDay:
        """
        TASE traded Sunday-Thursday before the move to a Monday-Friday trading
        week effective 2026-01-05 (the last Sunday session was 2026-01-04).
        CustomBusinessDay object that can be used in place of holidays() for
        dates prior to the crossover.

        :return: CustomBusinessDay object of holidays
        """
        if hasattr(self, "_holidays_pre_2026"):
            return self._holidays_pre_2026

        self._holidays_pre_2026 = CustomBusinessDay(
            holidays=self.adhoc_holidays,
            weekmask=self.weekmask_pre_2026,
        )
        return self._holidays_pre_2026

    def _holidays_htf(self) -> CustomBusinessDay:
        """
        One CustomBusinessDay for both trading weeks: open Sunday to Friday, with the Fridays before and the
        Sundays after the crossover as holidays.

        :return: CustomBusinessDay object of holidays
        """
        if not hasattr(self, "_holidays_both_weeks"):
            sunday_end = self._sunday_end.tz_localize(None)
            fridays = date_range("1900-01-01", sunday_end, freq="W-FRI")
            sundays = date_range(sunday_end + Timedelta(days=1), "2200-12-31", freq="W-SUN")
            self._holidays_both_weeks = CustomBusinessDay(
                holidays=[*self.adhoc_holidays, *fridays.to_numpy("datetime64[D]"), *sundays.to_numpy("datetime64[D]")],
                weekmask="Sun Mon Tue Wed Thu Fri",
            )
        return self._holidays_both_weeks

    @property
    def special_closes(self) -> list[Any]:
        # Friday sessions (from 2026-01-05) end at 13:34, before Shabbat
        return [(time(13, 34), FRIDAY)]

    @property
    def special_closes_adhoc(self) -> list[Any]:
        interim_days = DatetimeIndex([day for start, end in TASEInterimDays for day in date_range(start, end)])
        # An interim Sunday has the interim close, so it must not get the Sunday close as well
        sundays = date_range("2013-06-16", self._sunday_end.tz_localize(None), freq="W-SUN").difference(interim_days)
        return [
            (time(16, 14), sundays[sundays < "2020-03-08"]),
            (time(15, 39), sundays[sundays >= "2020-03-08"]),
            (time(14, 14), interim_days),
        ]

    def valid_days(self, start_date: Any, end_date: Any, tz: Any = "UTC") -> DatetimeIndex:
        """
        Get a DatetimeIndex of valid open business days.

        Handles the trading week change from Sunday-Thursday to Monday-Friday
        effective 2026-01-05.

        :param start_date: start date
        :param end_date: end date
        :param tz: time zone in either string or pytz.timezone
        :return: DatetimeIndex of valid business days
        """
        start_date = Timestamp(start_date)
        end_date = Timestamp(end_date)
        start_date = start_date.tz_convert(tz) if start_date.tz else start_date.tz_localize(tz)
        end_date = end_date.tz_convert(tz) if end_date.tz else end_date.tz_localize(tz)

        sunday_end = self._sunday_end.tz_localize(None).tz_localize(tz)

        # Entirely within the Monday-Friday trading week. Call super.
        if start_date > sunday_end:
            return super().valid_days(start_date, end_date, tz=tz)

        # Entirely within the Sunday-Thursday trading week. Augment the super call.
        if end_date <= sunday_end:
            return date_range(
                start_date,
                end_date,
                freq=self.holidays_pre_2026(),
                normalize=True,
                tz=tz,
            )

        # Range is split across the crossover. Concatenate two date_range calls.
        days_pre = date_range(
            start_date,
            sunday_end,
            freq=self.holidays_pre_2026(),
            normalize=True,
            tz=tz,
        )
        days_post = date_range(sunday_end, end_date, freq=self.holidays(), normalize=True, tz=tz)
        return days_pre.union(days_post)

    def date_range_htf(
        self,
        frequency: str | Timedelta | int | float,
        start: str | Timestamp | int | float | None = None,
        end: str | Timestamp | int | float | None = None,
        periods: int | None = None,
        closed: Literal["left", "right"] | None = "right",
        *,
        day_anchor: Day_Anchor = "SAT",  # Change the default day anchor
        month_anchor: Month_Anchor = "JAN",
    ) -> DatetimeIndex:
        return super().date_range_htf(
            frequency,
            start,
            end,
            periods,
            closed,
            day_anchor=day_anchor,
            month_anchor=month_anchor,
        )
