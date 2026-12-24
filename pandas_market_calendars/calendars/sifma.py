import functools
from datetime import time
from itertools import chain
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd
from pandas.tseries.holiday import AbstractHolidayCalendar

########################################################################################################################
# SIFMA Financial Markets Calendar for US, UK, JP
#
# https://www.sifma.com/
#
# US: SIFMAUSExchangeCalendar() ['SIFMAUS', 'SIFMA_US', "Capital_Markets_US", "Financial_Markets_US", "Bond_Markets_US"]
# UK: SIFMAUKExchangeCalendar() ['SIFMAUK', 'SIFMA_UK', "Capital_Markets_UK", "Financial_Markets_UK", "Bond_Markets_UK"]
# JP: SIFMAJPExchangeCalendar() ['SIFMAJP', 'SIFMA_JP', "Capital_Markets_JP", "Financial_Markets_JP", "Bond_Markets_JP"]
#
# Trading Hours:
# US: 7:00 to 17:30
# UK: 8:00 to 17:00
# JP: 8:30 to 18:30
########################################################################################################################
from pandas_market_calendars.holidays.sifma import (
    Christmas,
    ChristmasEve2pmEarlyClose,
    ChristmasEveThursday2pmEarlyClose,
    DayAfterThanksgiving2pmEarlyClose,
    DayBeforeGoodFriday2pmEarlyCloseThru2020,
    DayBeforeGoodFridayNoEarlyCloseAdhoc,
    DayBeforeGoodFridayPotentialPost2020,  # Potential dates, filtered later
    DayBeforeUSIndependenceDay2pmEarlyClose,
    # --- End Good Friday Rules --- #
    DayBeforeUSMemorialDay2pmEarlyClose,
    FridayChristmasEve,
    GoodFriday11amEarlyCloseAdhoc,
    GoodFriday12pmEarlyCloseAdhoc,
    GoodFridayPotentialPost2020,  # Potential dates, filtered later
    GoodFridayThru2020,
    JapanBankHolidayJan2,
    JapanBankHolidayJan3,
    MartinLutherKingJr,
    ThursdayBeforeUSIndependenceDay2pmEarlyClose,
    UKBoxingDay,
    UKChristmas,
    UKCoronation2023,
    UKEasterMonday,
    UKGoodFriday,
    UKMayDay2020,
    UKMayDayFrom2021,
    UKMayDayThru2019,
    # UK Specific Holidays
    UKNewYearsDay,  # Saturdays observed on Monday
    UKPlatinumJubilee2022,
    UKSpringBankAdHoc,  # Usually follows US Memorial Day but not always
    UKStateFuneral2022,
    UKSummerBank,
    UKWeekendBoxingDay,
    UKWeekendChristmas,  # Observed Tuesday when Boxing Day is on Monday
    USColumbusDay,
    USIndependenceDay,
    USJuneteenthAfter2022,
    USLaborDay,
    USMemorialDay,
    # US Holidays
    USNewYearsDay,  # Not observed if a Saturday
    USNewYearsEve2pmEarlyClose,
    USPresidentsDay,
    USThanksgivingDay,
    USUnscheduled2pmEarlyCloseAdhoc,
    USUnscheduled12pmEarlyCloseAdhoc,
    USUnscheduledFullCloseAdhoc,
    USVeteransDay,
    # --- Good Friday Rules --- #
    is_first_friday,
)
from pandas_market_calendars.market_calendar import MarketCalendar


########################################################################################################################
# SIFMA Financial Markets Calendar for US, UK, JP
#
# https://www.sifma.com/
#
# US: SIFMAUSExchangeCalendar() ['SIFMAUS', 'SIFMA_US', "Capital_Markets_US", "Financial_Markets_US", "Bond_Markets_US"]
# UK: SIFMAUKExchangeCalendar() ['SIFMAUK', 'SIFMA_UK', "Capital_Markets_UK", "Financial_Markets_UK", "Bond_Markets_UK"]
# JP: SIFMAJPExchangeCalendar() ['SIFMAJP', 'SIFMA_JP', "Capital_Markets_JP", "Financial_Markets_JP", "Bond_Markets_JP"]
#
# Trading Hours:
# US: 7:00 to 17:30
# UK: 8:00 to 17:00
# JP: 8:30 to 18:30
########################################################################################################################

# AbstractHolidayCalendar.start_date = '1998-01-01'

############################################################
# US
############################################################


class SIFMAUSExchangeCalendar(MarketCalendar):
    """
    Exchange calendar for SIFMA United States

    https://www.sifma.org/resources/general/holiday-schedule/#US

    """

    aliases = [
        "SIFMAUS",
        "SIFMA_US",
        "Capital_Markets_US",
        "Financial_Markets_US",
        "Bond_Markets_US",
    ]

    regular_market_times = {
        "market_open": ((None, time(7)),),
        "market_close": ((None, time(17, 30)),),
    }

    @property
    def name(self) -> str:
        return "SIFMA_US"

    @property
    def full_name(self) -> str:
        return "Securities Industry and Financial Markets Association"

    @property
    def tz(self) -> Any:
        return ZoneInfo("America/New_York")

    # Helper method to calculate and cache dynamic dates
    @functools.lru_cache
    def _get_dynamic_gf_rules(self) -> Any:
        # Calculate rules for a wide fixed range to avoid arbitrary cutoffs
        # while preventing infinite generation. 1970-2100 is a reasonable range.
        calc_start = pd.Timestamp("1970-01-01")
        calc_end = pd.Timestamp("2100-12-31")

        # Filter potential dates based on the start_date of the underlying Holiday rules
        gf_rule_start = GoodFridayPotentialPost2020.start_date
        thurs_rule_start = DayBeforeGoodFridayPotentialPost2020.start_date

        # Ensure calculation range respects the rule start dates
        effective_gf_start = max(calc_start, gf_rule_start) if gf_rule_start else calc_start
        effective_thurs_start = max(calc_start, thurs_rule_start) if thurs_rule_start else calc_start

        potential_gf_dates = GoodFridayPotentialPost2020.dates(effective_gf_start, calc_end)
        gf_full_holidays = [d for d in potential_gf_dates if not is_first_friday(d)]
        gf_12pm_early_closes = [d for d in potential_gf_dates if is_first_friday(d)]

        potential_thurs_dates = DayBeforeGoodFridayPotentialPost2020.dates(effective_thurs_start, calc_end)
        thurs_before_gf_2pm_early_closes = [
            thurs for thurs in potential_thurs_dates if not is_first_friday(thurs + pd.Timedelta(days=1))
        ]

        # Thru 2020: full close with a 2pm early close the day before, except for the listed adhoc dates
        gf_early_closes_thru_2020 = GoodFriday12pmEarlyCloseAdhoc + GoodFriday11amEarlyCloseAdhoc
        gf_full_holidays += [
            d for d in GoodFridayThru2020.dates(calc_start, calc_end) if d not in gf_early_closes_thru_2020
        ]
        gf_12pm_early_closes += GoodFriday12pmEarlyCloseAdhoc
        thurs_before_gf_2pm_early_closes += [
            thurs
            for thurs in DayBeforeGoodFriday2pmEarlyCloseThru2020.dates(calc_start, calc_end)
            if thurs not in DayBeforeGoodFridayNoEarlyCloseAdhoc
        ]
        return gf_full_holidays, gf_12pm_early_closes, thurs_before_gf_2pm_early_closes

    @property
    def regular_holidays(self) -> Any:
        return AbstractHolidayCalendar(
            rules=[
                USNewYearsDay,
                MartinLutherKingJr,
                USPresidentsDay,
                USMemorialDay,
                USJuneteenthAfter2022,
                USIndependenceDay,
                USLaborDay,
                USColumbusDay,
                USVeteransDay,
                USThanksgivingDay,
                Christmas,
            ]
        )

    @property
    def adhoc_holidays(self) -> list[Any]:
        gf_full_holidays, _, _ = self._get_dynamic_gf_rules()
        return [*gf_full_holidays, *USUnscheduledFullCloseAdhoc]

    @property
    def special_closes(self) -> list[Any]:
        return [
            (
                time(14),
                AbstractHolidayCalendar(
                    rules=[
                        DayBeforeUSMemorialDay2pmEarlyClose,
                        DayBeforeUSIndependenceDay2pmEarlyClose,
                        ThursdayBeforeUSIndependenceDay2pmEarlyClose,
                        DayAfterThanksgiving2pmEarlyClose,
                        ChristmasEve2pmEarlyClose,
                        ChristmasEveThursday2pmEarlyClose,
                        USNewYearsEve2pmEarlyClose,
                    ]
                ),
            )
        ]

    @property
    def special_closes_adhoc(self) -> list[Any]:
        _, gf_12pm_early_closes, thurs_before_gf_2pm_early_closes = self._get_dynamic_gf_rules()
        return [
            (
                time(12),  # SIFMA rule specifies 12:00 PM ET
                [*gf_12pm_early_closes, *USUnscheduled12pmEarlyCloseAdhoc],
            ),
            (
                time(14),  # SIFMA rule specifies 2:00 PM ET
                [*thurs_before_gf_2pm_early_closes, *USUnscheduled2pmEarlyCloseAdhoc],
            ),
            (
                time(11),
                GoodFriday11amEarlyCloseAdhoc,
            ),
        ]


############################################################
# UK
############################################################


class SIFMAUKExchangeCalendar(MarketCalendar):
    """
    Exchange calendar for SIFMA United Kingdom

    https://www.sifma.org/resources/general/holiday-schedule/#UK

    """

    aliases = [
        "SIFMAUK",
        "SIFMA_UK",
        "Capital_Markets_UK",
        "Financial_Markets_UK",
        "Bond_Markets_UK",
    ]

    regular_market_times = {
        "market_open": ((None, time(8)),),
        "market_close": ((None, time(17)),),
    }

    @property
    def name(self) -> str:
        return "SIFMA_UK"

    @property
    def tz(self) -> Any:
        return ZoneInfo("Europe/London")

    @property
    def regular_holidays(self) -> Any:
        return AbstractHolidayCalendar(
            rules=[
                UKNewYearsDay,
                MartinLutherKingJr,
                USPresidentsDay,
                UKGoodFriday,
                UKEasterMonday,
                UKMayDayThru2019,
                UKMayDayFrom2021,
                USMemorialDay,
                USJuneteenthAfter2022,
                USIndependenceDay,
                UKSummerBank,
                USLaborDay,
                USColumbusDay,
                USVeteransDay,
                USThanksgivingDay,
                FridayChristmasEve,
                UKChristmas,
                UKWeekendChristmas,
                UKBoxingDay,
                UKWeekendBoxingDay,
            ]
        )

    @property
    def adhoc_holidays(self) -> list[Any]:
        return list(
            chain(
                UKMayDay2020,
                UKSpringBankAdHoc,
                UKPlatinumJubilee2022,
                UKStateFuneral2022,
                UKCoronation2023,
            )
        )


############################################################
# Japan
############################################################
from pandas_market_calendars.holidays.jp import (
    AutumnalCitizenDates,
    JapanAutumnalEquinox,
    JapanChildrensDay,
    JapanComingOfAgeDay,
    JapanConstitutionMemorialDay,
    JapanCultureDay,
    JapanEmperorAkahitosBirthday,
    JapanEmperorsBirthday,
    JapanGoldenWeekBonusDay,
    JapanGreeneryDay,
    JapanHealthAndSportsDay2000To2019,
    JapanLaborThanksgivingDay,
    JapanMarineDay,
    JapanMarineDay2003To2019,
    JapanMarineDay2020,
    JapanMarineDay2021,
    JapanMountainDay,
    JapanMountainDay2016to2019,
    JapanMountainDay2020,
    JapanMountainDay2021,
    JapanMountainDay2021NextDay,
    JapanNationalFoundationDay,
    JapanRespectForTheAgedDay,
    JapanShowaDay,
    JapanSportsDay,
    JapanSportsDay2020,
    JapanSportsDay2021,
    JapanVernalEquinox,
)


class SIFMAJPExchangeCalendar(MarketCalendar):
    """
    Exchange calendar for SIFMA Japan

    https://www.sifma.org/resources/general/holiday-schedule/#JP

    """

    aliases = [
        "SIFMAJP",
        "SIFMA_JP",
        "Capital_Markets_JP",
        "Financial_Markets_JP",
        "Bond_Markets_JP",
    ]

    regular_market_times = {
        "market_open": ((None, time(8, 30)),),
        "market_close": ((None, time(18, 30)),),
    }

    @property
    def name(self) -> str:
        return "SIFMA_JP"

    @property
    def tz(self) -> Any:
        return ZoneInfo("Asia/Tokyo")

    @property
    def regular_holidays(self) -> Any:
        return AbstractHolidayCalendar(
            rules=[
                UKNewYearsDay,
                JapanBankHolidayJan2,
                JapanBankHolidayJan3,
                JapanComingOfAgeDay,
                MartinLutherKingJr,
                JapanNationalFoundationDay,
                USPresidentsDay,
                JapanEmperorsBirthday,
                JapanVernalEquinox,
                UKGoodFriday,
                JapanShowaDay,
                JapanConstitutionMemorialDay,
                JapanGreeneryDay,
                JapanChildrensDay,
                JapanGoldenWeekBonusDay,
                USMemorialDay,
                USJuneteenthAfter2022,
                USIndependenceDay,
                JapanMarineDay2003To2019,
                JapanMarineDay2020,
                JapanMarineDay2021,
                JapanMarineDay,
                JapanMountainDay2016to2019,
                JapanMountainDay2020,
                JapanMountainDay2021,
                JapanMountainDay2021NextDay,
                JapanMountainDay,
                USLaborDay,
                JapanRespectForTheAgedDay,
                JapanAutumnalEquinox,
                JapanSportsDay,
                JapanSportsDay2020,
                JapanSportsDay2021,
                JapanHealthAndSportsDay2000To2019,
                JapanCultureDay,
                USVeteransDay,
                JapanLaborThanksgivingDay,
                USThanksgivingDay,
                JapanEmperorAkahitosBirthday,
                Christmas,
            ]
        )

    @property
    def adhoc_holidays(self) -> list[Any]:
        return list(
            chain(
                UKSpringBankAdHoc,
                UKPlatinumJubilee2022,
                AutumnalCitizenDates,
            )
        )

    @property
    def special_closes(self) -> list[Any]:
        return [
            (
                time(15),
                AbstractHolidayCalendar(
                    rules=[
                        UKEasterMonday,
                        UKMayDayThru2019,
                        UKMayDayFrom2021,
                        UKSummerBank,
                        UKWeekendChristmas,
                        UKBoxingDay,
                        UKWeekendBoxingDay,
                    ]
                ),
            )
        ]
