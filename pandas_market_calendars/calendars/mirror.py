"""
Imported calendars from the exchange_calendars project

GitHub: https://github.com/gerrymanoim/exchange_calendars
"""

from datetime import time
from typing import Any

import exchange_calendars
import pandas as pd
from pandas.tseries.holiday import Holiday, next_monday
from pandas.tseries.offsets import CustomBusinessDay

from pandas_market_calendars.holidays.cn import all_holidays as cn_holidays
from pandas_market_calendars.holidays.taifex import SATURDAY_SESSIONS
from pandas_market_calendars.market_calendar import HolidayCalendar, MarketCalendar


DAYMASKS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MIRROR_HOLIDAY_START_DATES = {"XNYS": "1885-01-01"}

# The holidays of XSHG and XSES in exchange_calendars 4.13.4 end in 2026. XSHG has the same days as the SSE calendar.
# Singapore: https://www.mom.gov.sg/employment-practices/public-holidays
#
# exchange_calendars starts XTKS in 1997, so its equinox lists and special days start there too. These weekday
# national holidays before 1997 come from the Cabinet Office list:
# https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv
MIRROR_ADHOC_HOLIDAYS = {
    "XSHG": [day for day in cn_holidays if day.year >= 2027],
    "XSES": [
        pd.Timestamp("2027-01-01"),  # New Year's Day
        pd.Timestamp("2027-02-08"),  # Chinese New Year, in lieu of Sunday
        pd.Timestamp("2027-03-10"),  # Hari Raya Puasa
        pd.Timestamp("2027-03-26"),  # Good Friday
        pd.Timestamp("2027-05-17"),  # Hari Raya Haji
        pd.Timestamp("2027-05-20"),  # Vesak Day
        pd.Timestamp("2027-08-09"),  # National Day
        pd.Timestamp("2027-10-28"),  # Deepavali
    ],
    "XTKS": [
        pd.Timestamp("1990-03-21"),  # Vernal Equinox Day
        pd.Timestamp("1990-09-24"),  # substitute holiday, Autumnal Equinox Day fell on a Sunday
        pd.Timestamp("1990-11-12"),  # Enthronement ceremony of Emperor Akihito
        pd.Timestamp("1991-03-21"),  # Vernal Equinox Day
        pd.Timestamp("1991-09-23"),  # Autumnal Equinox Day
        pd.Timestamp("1992-03-20"),  # Vernal Equinox Day
        pd.Timestamp("1992-09-23"),  # Autumnal Equinox Day
        pd.Timestamp("1993-06-09"),  # Wedding of Crown Prince Naruhito
        pd.Timestamp("1993-09-23"),  # Autumnal Equinox Day
        pd.Timestamp("1994-03-21"),  # Vernal Equinox Day
        pd.Timestamp("1994-09-23"),  # Autumnal Equinox Day
        pd.Timestamp("1995-03-21"),  # Vernal Equinox Day
        pd.Timestamp("1996-03-20"),  # Vernal Equinox Day
        pd.Timestamp("1996-09-23"),  # Autumnal Equinox Day
    ],
    # Closures of the Philippine Stock Exchange that exchange_calendars does not have. The number is the exchange's memo:
    # https://documents.pse.com.ph/CircularOPSPDF/CN-2026-0052.pdf
    "XPHS": [
        pd.Timestamp("2020-01-13"),  # ash from Taal Volcano, CN-2020-0002
        pd.Timestamp("2020-03-17"),  # start of the COVID-19 quarantine, CN-2020-0021
        pd.Timestamp("2020-03-18"),  # trading resumed on March 19, CN-2020-0025
        pd.Timestamp("2020-11-12"),  # Typhoon Ulysses, CN-2020-0096
        pd.Timestamp("2022-01-04"),  # technical problems, CN-2022-0002
        pd.Timestamp("2022-02-25"),  # People Power Revolution Anniversary, CN-2022-0006
        pd.Timestamp("2022-09-26"),  # Typhoon Karding, CN-2022-0035
        pd.Timestamp("2022-12-26"),  # additional special day, CN-2022-0050
        pd.Timestamp("2024-07-24"),  # Typhoon Carina, CN-2024-0038
        pd.Timestamp("2026-11-02"),  # All Souls' Day, CN-2026-0052
    ],
    # Riga and Vilnius also close on other weekdays, mostly to make a long weekend. exchange_calendars has a few of
    # them for Riga, the rest since 2006 come from the exchange's list of trading holidays:
    # https://nasdaqbaltic.com/statistics/en/calendar?filter=1&category=3&from=2006-01-01&to=2026-12-31
    "XRIS": [
        pd.Timestamp("2006-11-28"),
        pd.Timestamp("2006-11-29"),
        pd.Timestamp("2007-04-30"),
        pd.Timestamp("2008-05-02"),
        pd.Timestamp("2008-11-17"),
        pd.Timestamp("2009-01-02"),
        pd.Timestamp("2009-06-22"),
        pd.Timestamp("2010-05-03"),
        pd.Timestamp("2010-06-25"),
        pd.Timestamp("2010-11-19"),
        pd.Timestamp("2012-04-30"),
        pd.Timestamp("2013-12-23"),
        pd.Timestamp("2013-12-30"),
        pd.Timestamp("2014-05-02"),
        pd.Timestamp("2014-11-17"),
        pd.Timestamp("2015-01-02"),
        pd.Timestamp("2015-06-22"),
        pd.Timestamp("2017-05-05"),
        pd.Timestamp("2018-04-30"),
        pd.Timestamp("2018-07-09"),
        pd.Timestamp("2018-09-24"),
        pd.Timestamp("2020-06-22"),
        pd.Timestamp("2021-05-03"),
        pd.Timestamp("2021-06-25"),
        pd.Timestamp("2021-11-19"),
        pd.Timestamp("2026-01-02"),
        pd.Timestamp("2026-06-22"),
    ],
    "XLIT": [
        pd.Timestamp("2006-01-02"),
        pd.Timestamp("2006-02-17"),
        pd.Timestamp("2006-03-13"),
        pd.Timestamp("2006-04-18"),
        pd.Timestamp("2006-05-08"),
        pd.Timestamp("2006-06-26"),
        pd.Timestamp("2006-07-07"),
        pd.Timestamp("2006-08-14"),
        pd.Timestamp("2007-03-12"),
        pd.Timestamp("2007-04-10"),
        pd.Timestamp("2007-04-30"),
        pd.Timestamp("2007-05-07"),
        pd.Timestamp("2007-06-25"),
        pd.Timestamp("2008-02-18"),
        pd.Timestamp("2008-03-10"),
        pd.Timestamp("2008-03-25"),
        pd.Timestamp("2008-05-02"),
        pd.Timestamp("2008-05-05"),
        pd.Timestamp("2008-06-23"),
        pd.Timestamp("2008-07-07"),
        pd.Timestamp("2008-11-03"),
        pd.Timestamp("2009-01-02"),
        pd.Timestamp("2010-02-15"),
        pd.Timestamp("2010-03-12"),
        pd.Timestamp("2010-06-25"),
        pd.Timestamp("2010-07-05"),
        pd.Timestamp("2011-10-31"),
    ],
}

# exchange_calendars has no Saturday sessions for XTAI. TWSE traded on make-up Saturdays until the end of 2018.
# exchange_calendars closes XPHS on every December 24 and 31, but in 2021 the exchange traded half a day on both:
# https://documents.pse.com.ph/CircularOPSPDF/CN-2021-0063.pdf
MIRROR_ADHOC_SESSIONS = {
    "XPHS": [pd.Timestamp("2021-12-24"), pd.Timestamp("2021-12-31")],
    "XTAI": SATURDAY_SESSIONS,
}

# Constitution Day is a Korean public holiday again from 2026, and exchange_calendars does not have it yet. When July 17
# is a Saturday or Sunday, the first day after it that is not a holiday is a substitute holiday. No other Korean public
# holiday falls in July, so that is the Monday. Presidential Decree No. 36290, articles 2 and 3, and the KRX schedule:
# https://www.law.go.kr/lsInfoP.do?lsiSeq=285779&viewCls=lsRvsDocInfoR
# https://global.krx.co.kr/contents/GLB/05/0501/0501110000/GLB0501110000.jsp
# The Nasdaq Baltic exchanges close on December 25 every year. exchange_calendars has that day only for 2023:
# https://nasdaqbaltic.com/statistics/en/calendar?filter=1&category=3&from=2026-12-01&to=2026-12-31
MIRROR_HOLIDAY_RULES = {
    "XKRX": [
        Holiday("Constitution Day", month=7, day=17, start_date="2026-01-01", observance=next_monday),
    ],
    "XLIT": [Holiday("Christmas Day", month=12, day=25)],
    "XRIS": [Holiday("Christmas Day", month=12, day=25)],
    "XTAL": [Holiday("Christmas Day", month=12, day=25)],
}

# KRX opens and closes one hour late on the day of the college entrance exam (CSAT) and announces it a few weeks before.
# exchange_calendars has these days up to 2025:
# https://view.asiae.co.kr/en/article/2026110510203377880
MIRROR_SPECIAL_OPENS_ADHOC = {"XKRX": [(time(10), ["2026-11-19"])]}
# The half days of XPHS are the sessions added above.
MIRROR_SPECIAL_CLOSES_ADHOC = {
    "XKRX": [(time(16, 30), ["2026-11-19"])],
    "XPHS": [(time(12, 10), ["2021-12-24", "2021-12-31"])],
}


# XTAE (Tel Aviv Stock Exchange) changed from Sun-Thu to Mon-Fri on Jan 5, 2026
XTAE_TRANSITION_DATE = pd.Timestamp("2026-01-05")
XTAE_WEEKMASK_OLD = "Sun Mon Tue Wed Thu"  # Before Jan 5, 2026
XTAE_WEEKMASK_NEW = "Mon Tue Wed Thu Fri"  # From Jan 5, 2026


class TradingCalendar(MarketCalendar):
    """
    This class provides access to all the information on opens, breaks and closes that are available
    in the exchange_calendars package, it will receive the correctly formatted regular_market_times
    dictionary in the for-loop below.

    The initialization of calendars from exchange_calendars, is bypassed until the `.ec` property is used,
    which returns the initialized exchange_calendar calendar, which is only initialized the first time.
    """

    # flag indicating that offset still needs to be checked.
    # A class attribute so we only do this once per class and not per instance
    _FINALIZE_TRADING_CALENDAR = True

    def __new__(cls, *args: Any, **kwargs: Any) -> Any:
        self = super().__new__(cls)
        self._ec = super().__new__(cls._ec_class)
        # flag indicating that mirrored class is not initialized yet, which we only want to do
        # once per instance, if and only if the public `.ec` property is used.
        self._EC_NOT_INITIALIZED = True

        # offsets of exchange_calendar_mirrors are only available through the instance
        if cls._FINALIZE_TRADING_CALENDAR:
            if self._ec.open_offset:
                cls.regular_market_times._set(
                    "market_open",
                    tuple((t[0], t[1], self._ec.open_offset) for t in cls.regular_market_times["market_open"]),
                )

            if self._ec.close_offset:
                cls.regular_market_times._set(
                    "market_close",
                    tuple((t[0], t[1], self._ec.close_offset) for t in cls.regular_market_times["market_close"]),
                )
            cls._FINALIZE_TRADING_CALENDAR = False

        self.__init__(*args, **kwargs)
        return self

    def __init__(self, open_time: Any | None = None, close_time: Any | None = None) -> None:
        super().__init__(open_time, close_time)

    @property
    def ec(self) -> Any:
        if self._EC_NOT_INITIALIZED:
            self._ec.__init__()
            self._EC_NOT_INITIALIZED = False

        return self._ec

    @property
    def name(self) -> str:
        return self._ec.name

    @property
    def full_name(self) -> str:
        return self._ec.name

    @property
    def tz(self) -> Any:
        return self._ec.tz

    @property
    def regular_holidays(self) -> Any:
        regular_holidays = self._ec.regular_holidays
        start_date = MIRROR_HOLIDAY_START_DATES.get(self.name)
        extra = MIRROR_HOLIDAY_RULES.get(self.name, [])
        if (start_date is None and not extra) or regular_holidays is None or not hasattr(regular_holidays, "rules"):
            return regular_holidays
        return HolidayCalendar(rules=[*regular_holidays.rules, *extra], start_date=start_date)

    @property
    def adhoc_holidays(self) -> list[Any]:
        adhoc_holidays = self._ec.adhoc_holidays
        extra = MIRROR_ADHOC_HOLIDAYS.get(self.name)
        if extra is None:
            return adhoc_holidays
        return list(adhoc_holidays) + extra

    @property
    def adhoc_sessions(self) -> list[Any]:
        return list(MIRROR_ADHOC_SESSIONS.get(self.name, []))

    @property
    def special_opens(self) -> list[Any]:
        return self._ec.special_opens

    @property
    def special_opens_adhoc(self) -> list[Any]:
        return [
            *self._ec.special_opens_adhoc,
            *self._special_offset_times("market_open", 0),
            *MIRROR_SPECIAL_OPENS_ADHOC.get(self.name, []),
        ]

    @property
    def special_closes(self) -> list[Any]:
        return self._ec.special_closes

    @property
    def special_closes_adhoc(self) -> list[Any]:
        return [
            *self._ec.special_closes_adhoc,
            *self._special_offset_times("market_close", 3),
            *MIRROR_SPECIAL_CLOSES_ADHOC.get(self.name, []),
        ]

    def _special_offset_times(self, market_time: str, column: int) -> list[Any]:
        """
        Special times that exchange_calendars stores as offsets from the regular times. Only XKRX has them: it opens
        late on the first trading day of the year, and opens and closes late on the day of the college entrance exam.

        :param market_time: market_time reference
        :param column: position of the market_time's offset in the exchange_calendars tuples
        :return: List of (time, DatetimeIndex) tuples
        """
        offsets = [(row[column], row[-1].holidays()) for row in getattr(self._ec, "special_offsets", [])]
        offsets += [(row[column], row[-1]) for row in getattr(self._ec, "special_offsets_adhoc", [])]

        special = []
        for offset, days in offsets:
            if offset is not None:
                times = (self.days_at_time(days, market_time) + offset).dt.tz_convert(self.tz).dt.time
                special += [(time_, group.index) for time_, group in times.groupby(times)]
        return special

    @property
    def weekmask(self) -> str:
        if hasattr(self._ec, "weekmask"):
            if "1" in self._ec.weekmask or "0" in self._ec.weekmask:
                # Convert 1s & 0s to Day Abbreviations
                return " ".join([DAYMASKS[i] for i, val in enumerate(self._ec.weekmask) if val == "1"])
            else:
                return self._ec.weekmask
        else:
            return "Mon Tue Wed Thu Fri"


calendars = exchange_calendars.calendar_utils._default_calendar_factories

time_props = {
    "open_times": "market_open",
    "close_times": "market_close",
    "break_start_times": "break_start",
    "break_end_times": "break_end",
}

for exchange in calendars:
    cal = calendars[exchange]
    if exchange in MarketCalendar._regmeta_class_registry:
        continue

    # this loop will set up the newly required regular_market_times dictionary
    regular_market_times = {}
    for prop, new in time_props.items():
        times = getattr(cal, prop)
        if isinstance(times, property):
            # Some calendars compute their times in a property (e.g. XSGO close_times), which only needs the
            # class, so read it from an uninitialized instance. Unset break times return None.
            times = times.fget(object.__new__(cal))
        if times is None:
            continue
        regular_market_times[new] = times

    cal = type(
        f"{exchange}ExchangeCalendar",
        (TradingCalendar,),
        {
            "__module__": __name__,
            "_ec_class": calendars[exchange],
            "aliases": [exchange],
            "regular_market_times": regular_market_times,
        },
    )
    locals()[cal.__name__] = cal


class XTAEExchangeCalendar(TradingCalendar):
    """
    Custom XTAE (Tel Aviv Stock Exchange) calendar that handles the weekmask transition.

    TASE changed its trading week from Sunday-Thursday to Monday-Friday on January 5, 2026
    to align with international markets. This calendar properly handles both schedules
    based on the requested date range.

    See: https://github.com/gerrymanoim/exchange_calendars/issues/518
    """

    _ec_class = calendars["XTAE"]
    aliases = ["XTAE"]  # Note: must be "aliases" (plural) for registry to pick it up

    # Get regular_market_times from the exchange_calendars XTAE
    regular_market_times = {}
    for prop, new in time_props.items():
        times = getattr(calendars["XTAE"], prop)
        if times is not None and not isinstance(times, property):
            regular_market_times[new] = times

    @property
    def weekmask(self) -> str:
        # Default to the new weekmask (Mon-Fri) for the base property
        # The actual date-dependent logic is in valid_days
        return XTAE_WEEKMASK_NEW

    def _get_holidays_for_weekmask(self, weekmask: str) -> CustomBusinessDay:
        """Create a CustomBusinessDay with the specified weekmask."""
        return CustomBusinessDay(
            holidays=self.adhoc_holidays,
            calendar=self.regular_holidays,
            weekmask=weekmask,
        )

    def _special_dates(self, calendars: Any, ad_hoc_dates: Any, start: Any, end: Any) -> pd.Series:
        """
        Keep only the earliest close of each day.

        The interim days of Passover and Sukkot close at 14:15. When one is a Sunday (15:40) or, from 2026, a Friday
        (13:50), exchange_calendars gives both closes for that day.

        See: https://www.tase.co.il/en/content/knowledge_center/trading_vacation_schedule
        """
        dates = super()._special_dates(calendars, ad_hoc_dates, start, end).sort_values()
        return dates[~dates.index.duplicated()]

    def valid_days(self, start_date: Any, end_date: Any, tz: Any = "UTC") -> pd.DatetimeIndex:
        """
        Get a DatetimeIndex of valid open business days, handling the XTAE weekmask transition.

        Before Jan 5, 2026: Sunday-Thursday
        From Jan 5, 2026: Monday-Friday

        :param start_date: start date
        :param end_date: end date
        :param tz: time zone in either string or pytz.timezone
        :return: DatetimeIndex of valid business days
        """
        start_date, end_date = self.clean_dates(start_date, end_date)

        # If entirely before transition, use old weekmask
        if end_date < XTAE_TRANSITION_DATE:
            holidays = self._get_holidays_for_weekmask(XTAE_WEEKMASK_OLD)
            return pd.date_range(start_date, end_date, freq=holidays, normalize=True, tz=tz)

        # If entirely after transition, use new weekmask
        if start_date >= XTAE_TRANSITION_DATE:
            holidays = self._get_holidays_for_weekmask(XTAE_WEEKMASK_NEW)
            return pd.date_range(start_date, end_date, freq=holidays, normalize=True, tz=tz)

        # Spans the transition - need to combine both
        holidays_old = self._get_holidays_for_weekmask(XTAE_WEEKMASK_OLD)
        holidays_new = self._get_holidays_for_weekmask(XTAE_WEEKMASK_NEW)

        # Get days before transition (up to and including last day before transition)
        days_before = pd.date_range(
            start_date,
            XTAE_TRANSITION_DATE - pd.Timedelta(days=1),
            freq=holidays_old,
            normalize=True,
            tz=tz,
        )

        # Get days from transition onwards
        days_after = pd.date_range(
            XTAE_TRANSITION_DATE,
            end_date,
            freq=holidays_new,
            normalize=True,
            tz=tz,
        )

        # Combine and return
        return days_before.union(days_after)
