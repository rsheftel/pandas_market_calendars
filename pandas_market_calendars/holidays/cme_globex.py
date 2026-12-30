from dateutil.relativedelta import MO, TH
from pandas import DateOffset, Timestamp
from pandas.tseries.holiday import Easter, Holiday, nearest_workday, sunday_to_monday
from pandas.tseries.offsets import Day

from pandas_market_calendars.market_calendar import (
    FRIDAY,
    MONDAY,
    THURSDAY,
    TUESDAY,
    WEDNESDAY,
)


####################################################
# US New Years Day Jan 1
#####################################################
USNewYearsDay = Holiday(
    "New Years Day",
    month=1,
    day=1,
    start_date=Timestamp("1952-09-29"),
    observance=sunday_to_monday,
    days_of_week=(
        MONDAY,
        TUESDAY,
        WEDNESDAY,
        THURSDAY,
        FRIDAY,
    ),
)

#########################################################################
# Martin Luther King Jr.
#    Starting 1998
##########################################################################
USMartinLutherKingJrFrom2022 = Holiday(
    "Dr. Martin Luther King Jr. Day",
    month=1,
    day=1,
    start_date=Timestamp("2022-01-01"),
    days_of_week=(
        MONDAY,
        TUESDAY,
        WEDNESDAY,
        THURSDAY,
        FRIDAY,
    ),
    offset=DateOffset(weekday=MO(3)),
)

USMartinLutherKingJrPre2022 = Holiday(
    "Dr. Martin Luther King Jr. Day",
    month=1,
    day=1,
    start_date=Timestamp("1998-01-01"),
    end_date=Timestamp("2021-12-31"),
    offset=DateOffset(weekday=MO(3)),
)

#########################################################################
# US Presidents Day Feb
##########################################################################
USPresidentsDayFrom2022 = Holiday(
    "Presidents Day",
    start_date=Timestamp("2022-01-01"),
    month=2,
    day=1,
    offset=DateOffset(weekday=MO(3)),
)

USPresidentsDayPre2022 = Holiday(
    "Presidents Day",
    end_date=Timestamp("2021-12-31"),
    month=2,
    day=1,
    offset=DateOffset(weekday=MO(3)),
)

############################################################
# Good Friday
############################################################
GoodFriday = Holiday(
    "Good Friday 1908+",
    start_date=Timestamp("1908-01-01"),
    month=1,
    day=1,
    offset=[Easter(), Day(-2)],
)

##################################################
# US Memorial Day (Decoration Day) May 30
##################################################
USMemorialDayFrom2022 = Holiday(
    "Memorial Day",
    month=5,
    day=25,
    start_date=Timestamp("2022-01-01"),
    offset=DateOffset(weekday=MO(1)),
)

USMemorialDayPre2022 = Holiday(
    "Memorial Day",
    month=5,
    day=25,
    end_date=Timestamp("2021-12-31"),
    offset=DateOffset(weekday=MO(1)),
)

#######################################
# US Juneteenth (June 19th)
#######################################
USJuneteenthFrom2022 = Holiday(
    "Juneteenth Starting at 2022",
    start_date=Timestamp("2022-06-19"),
    month=6,
    day=19,
    observance=nearest_workday,
)

USJuneteenthFrom2022Through2025 = Holiday(
    "Juneteenth Starting at 2022",
    start_date=Timestamp("2022-06-19"),
    end_date=Timestamp("2025-12-31"),
    month=6,
    day=19,
    observance=nearest_workday,
)

USJuneteenthFrom2027 = Holiday(
    "Juneteenth Starting at 2027",
    start_date=Timestamp("2027-01-01"),
    month=6,
    day=19,
    observance=nearest_workday,
)

#######################################
# US Independence Day July 4
#######################################
USIndependenceDayFrom2022 = Holiday(
    "July 4th",
    month=7,
    day=4,
    start_date=Timestamp("2022-01-01"),
    observance=nearest_workday,
)
USIndependenceDayFrom2022Through2024 = Holiday(
    "July 4th",
    month=7,
    day=4,
    start_date=Timestamp("2022-01-01"),
    end_date=Timestamp("2024-12-31"),
    observance=nearest_workday,
)
USIndependenceDayFrom2027 = Holiday(
    "July 4th",
    month=7,
    day=4,
    start_date=Timestamp("2027-01-01"),
    observance=nearest_workday,
)
USIndependenceDayPre2022 = Holiday(
    "July 4th",
    month=7,
    day=4,
    end_date=Timestamp("2021-12-31"),
    observance=nearest_workday,
)

#################################################
# US Labor Day Starting 1887
#################################################
USLaborDayFrom2022 = Holiday(
    "Labor Day",
    month=9,
    day=1,
    start_date=Timestamp("2022-01-01"),
    offset=DateOffset(weekday=MO(1)),
)
USLaborDayPre2022 = Holiday(
    "Labor Day",
    month=9,
    day=1,
    end_date=Timestamp("2021-12-31"),
    offset=DateOffset(weekday=MO(1)),
)
USLaborDay = Holiday(
    "Labor Day",
    month=9,
    day=1,
    start_date=Timestamp("1887-01-01"),
    offset=DateOffset(weekday=MO(1)),
)

################################################
# US Thanksgiving Nov 30
################################################
USThanksgivingDayFrom2022 = Holiday(
    "Thanksgiving",
    start_date=Timestamp("2022-01-01"),
    month=11,
    day=1,
    offset=DateOffset(weekday=TH(4)),
)

USThanksgivingDayPre2022 = Holiday(
    "Thanksgiving",
    end_date=Timestamp("2021-12-31"),
    month=11,
    day=1,
    offset=DateOffset(weekday=TH(4)),
)

FridayAfterThanksgiving = Holiday(
    "Friday after Thanksgiving",
    month=11,
    day=1,
    offset=[DateOffset(weekday=TH(4)), Day(1)],
)

# CME Globex Energy, Metals, FX and Crypto moved their close on this day to 13:45 CT in 2024.
FridayAfterThanksgivingThrough2023 = Holiday(
    "Friday after Thanksgiving",
    month=11,
    day=1,
    end_date=Timestamp("2023-12-31"),
    offset=[DateOffset(weekday=TH(4)), Day(1)],
)

FridayAfterThanksgivingFrom2024 = Holiday(
    "Friday after Thanksgiving",
    month=11,
    day=1,
    start_date=Timestamp("2024-01-01"),
    offset=[DateOffset(weekday=TH(4)), Day(1)],
)

USThanksgivingFriday2021Through2023 = Holiday(
    "Thanksgiving Friday",
    month=11,
    day=1,
    offset=[DateOffset(weekday=TH(4)), Day(1)],
    start_date=Timestamp("2021-01-01"),
    end_date=Timestamp("2023-12-31"),
)

USThanksgivingFridayPre2021 = Holiday(
    "Thanksgiving Friday",
    month=11,
    day=1,
    offset=[DateOffset(weekday=TH(4)), Day(1)],
    end_date=Timestamp("2020-12-31"),
)

################################
# Christmas Dec 25
################################
ChristmasCME = Holiday(
    "Christmas",
    month=12,
    day=25,
    start_date=Timestamp("1999-01-01"),
    observance=nearest_workday,
)


################################
# Christmas Eve Dec 24
################################
# CME Globex FX and Crypto moved their close on this day from 12:15 to 12:45 CT in 2024. When Christmas is a
# Saturday, the 24th is a full holiday (ChristmasCME), hence Monday to Thursday only.
ChristmasEveThrough2023 = Holiday(
    "Christmas Eve",
    month=12,
    day=24,
    start_date=Timestamp("1993-01-01"),
    end_date=Timestamp("2023-12-31"),
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY),
)

ChristmasEveFrom2024 = Holiday(
    "Christmas Eve",
    month=12,
    day=24,
    start_date=Timestamp("2024-01-01"),
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY),
)

# CME Globex Grains and Oilseeds close at 12:05 CT on these days from 2015, when the regular close moved from
# 13:15 to 13:20.
FridayAfterThanksgivingFrom2015 = Holiday(
    "Friday after Thanksgiving",
    month=11,
    day=1,
    start_date=Timestamp("2015-01-01"),
    offset=[DateOffset(weekday=TH(4)), Day(1)],
)

ChristmasEveFrom2015 = Holiday(
    "Christmas Eve",
    month=12,
    day=24,
    start_date=Timestamp("2015-01-01"),
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY),
)

# Globex FX and rates closed at 15:15 on the Friday before Columbus Day.
# https://www.dormantrading.com/uploaded/docs/directory/2011-columbus-day.pdf
USColumbusDay2010To2012FridayBefore = Holiday(
    "Friday before Columbus Day",
    month=10,
    day=1,
    start_date=Timestamp("2010-01-01"),
    end_date=Timestamp("2012-12-31"),
    offset=[DateOffset(weekday=MO(2)), Day(-3)],
)
