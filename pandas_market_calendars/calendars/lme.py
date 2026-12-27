"""
London Metal Exchange (LME).

The LME closes on the public holidays of England and Wales, like the London Stock Exchange, so the
holiday rules are shared with :class:`~pandas_market_calendars.calendars.lse.LSEExchangeCalendar`. What
differs is the trading day: LMEselect, the electronic market, runs 01:00-19:00 London time with no break.

There are no early closes: LMEselect trades until 19:00 on 24 and 31 December, when only the Ring closes
early (14:40). US holidays such as Thanksgiving are not prompt dates for USD contracts, but they are normal
trading days. Ring sessions, the inter-office market and prompt dates are outside the scope of this calendar.

Sources:

* LME trading calendar 2025-2035, https://www.lme.com/-/media/files/trading/lme-trading-calendar-2025-2035.pdf
* Trading times, https://www.lme.com/en/trading/trading-venues/trading-times
* LME Notice 26/231 of 21 September 2026: non-business days to the end of 2027, and LMEselect hours on
  24 and 31 December, https://www.lme.com/-/media/files/news/notices/2026/09/calendar-and-market-holiday-26-231-nonbusiness-days-for-the-remainder-of-2026-and-for-2027.pdf
* The 2026 and 2027 closures were cross-checked against https://marketsopen.today/lme/holidays/2027 (CC BY 4.0).
"""

from datetime import time
from typing import Any

from pandas_market_calendars.calendars.lse import LSEExchangeCalendar


class LMEExchangeCalendar(LSEExchangeCalendar):
    """
    Exchange calendar for the London Metal Exchange (LMEselect).

    Open Time: 1:00 AM, Europe/London
    Close Time: 7:00 PM, Europe/London

    Regularly-Observed Holidays: the public holidays of England and Wales, as for the LSE.
    """

    aliases = ["LME", "XLME"]
    regular_market_times = {
        "market_open": ((None, time(1)),),
        "market_close": ((None, time(19)),),
    }

    @property
    def name(self) -> str:
        return "LME"

    @property
    def full_name(self) -> str:
        return "London Metal Exchange"

    @property
    def special_closes(self) -> list[Any]:
        return []
