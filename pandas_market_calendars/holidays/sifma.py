from typing import Any

from dateutil.relativedelta import MO, TH
from pandas import DateOffset, Timestamp
from pandas.tseries.holiday import (
    Easter,
    Holiday,
    nearest_workday,
    next_monday,
    previous_workday,
    sunday_to_monday,
)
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
# When Jan 1 is a Sunday, US markets observe the subsequent Monday.
# When Jan 1 is a Saturday (as in 2005 and 2011), no holiday is observed.
#####################################################
USNewYearsDay = Holiday(
    "New Years Day US",
    month=1,
    day=1,
    days_of_week=(
        MONDAY,
        TUESDAY,
        WEDNESDAY,
        THURSDAY,
        FRIDAY,
    ),
    observance=sunday_to_monday,
)

USNewYearsEve2pmEarlyClose = Holiday(
    "New Years Eve US",
    month=1,
    day=1,
    days_of_week=(
        MONDAY,
        TUESDAY,
        WEDNESDAY,
        THURSDAY,
        FRIDAY,
    ),
    observance=previous_workday,
)

#########################################################################
# Martin Luther King Jr
##########################################################################
MartinLutherKingJr = Holiday(
    "Dr. Martin Luther King Jr. Day",
    month=1,
    day=1,
    days_of_week=(
        MONDAY,
        TUESDAY,
        WEDNESDAY,
        THURSDAY,
        FRIDAY,
    ),
    offset=DateOffset(weekday=MO(3)),
)

#########################################################################
# US Presidents Day Feb
##########################################################################
USPresidentsDay = Holiday(
    "Presidents Day",
    start_date=Timestamp("1971-01-01"),
    month=2,
    day=1,
    days_of_week=(
        MONDAY,
        TUESDAY,
        WEDNESDAY,
        THURSDAY,
        FRIDAY,
    ),
    offset=DateOffset(weekday=MO(3)),
)

############################################################
# Good Friday
############################################################


def is_first_friday(dt: Any) -> bool:
    """Check if date is the first Friday of the month"""
    # The first Friday of any month must occur on or before the 7th.
    # This check is sufficient regardless of whether Good Friday is in March or April.
    return dt.weekday() == FRIDAY and dt.day <= 7


GoodFridayThru2020 = Holiday(
    "Good Friday Thru 2020",
    end_date=Timestamp("2020-12-31"),
    month=1,
    day=1,
    offset=[Easter(), Day(-2)],
)

# Generate potential Good Friday dates post 2020 (will be filtered in calendar class)
GoodFridayPotentialPost2020 = Holiday(
    "Good Friday Potential Post 2020",
    start_date=Timestamp("2021-01-01"),
    month=1,
    day=1,
    offset=[Easter(), Day(-2)],
)

DayBeforeGoodFriday2pmEarlyCloseThru2020 = Holiday(
    "Day Before Good Friday Thru 2020",
    end_date=Timestamp("2020-12-31"),
    month=1,
    day=1,
    offset=[Easter(), Day(-3)],
)

# Generate potential Thursday before Good Friday dates post 2020 (will be filtered in calendar class)
DayBeforeGoodFridayPotentialPost2020 = Holiday(
    "Day Before Good Friday Potential Post 2020",
    start_date=Timestamp("2021-01-01"),
    month=1,
    day=1,
    offset=[Easter(), Day(-3)],
)

# Exceptions to the Thru 2020 rules above, removed from them in the calendar class.
# Sources: SIFMA Holiday Recommendations 1996-2019 (December 2018), and the SIFMA press release of
# March 9, 2015 that confirmed a 12:00 PM early close on Friday, April 3, 2015.
# Good Friday early close instead of a full close
GoodFriday12pmEarlyCloseAdhoc = [
    Timestamp("1999-04-02"),
    Timestamp("2010-04-02"),
    Timestamp("2012-04-06"),
    Timestamp("2015-04-03"),
]
GoodFriday11amEarlyCloseAdhoc = [Timestamp("2007-04-06")]
# No early close on the Thursday before Good Friday
# The 2015-04-02 14:00 close follows the usual pre-Good-Friday rule, corroborated by this filing:
# https://www.sec.gov/Archives/edgar/data/1301123/000119312515065076/d846556d485bpos.htm
DayBeforeGoodFridayNoEarlyCloseAdhoc = [
    Timestamp("1996-04-04"),
    Timestamp("2007-04-05"),
    Timestamp("2010-04-01"),
    Timestamp("2012-04-05"),
]

############################################################
# Additional closes recommended by the Bond Market Association (BMA) or SIFMA
############################################################
USUnscheduledFullCloseAdhoc = [
    # September 11 attacks
    # https://web.archive.org/web/20011005082216/http://www.bondmarkets.com:80/pr/2001/greenstatementon914.shtml
    Timestamp("2001-09-11"),
    Timestamp("2001-09-12"),
    # National Day of Mourning for President Reagan; ISDA guidance quoting the BMA recommendation
    # https://www.isda.org/a/7ViDE/statementfinaljune112004.pdf
    Timestamp("2004-06-11"),
    # Hurricane Sandy
    # https://www.sifma.org/wp-content/uploads/2017/08/Misc-US-Historical-Holiday-Market-Recommendations-SIFMA.pdf
    Timestamp("2012-10-30"),
    # National Day of Mourning for President George H.W. Bush
    # https://www.sifma.org/news/press-releases/sifma-recommends-full-market-close-wednesday-december-5-in-honor-of-former-president-george-h-w-bush
    Timestamp("2018-12-05"),
]

USUnscheduled12pmEarlyCloseAdhoc = [
    # Hurricane Sandy
    # https://www.sifma.org/news/press-releases/sifma-early-market-close-recommendations-for-hurricane-sandy-in-the-us-markets
    Timestamp("2012-10-29"),
]

USUnscheduled2pmEarlyCloseAdhoc = [
    # Extra Friday early closes after Thursday holidays (SIFMA Holiday Recommendations, pp. 2, 3 and 10).
    # https://www.sifma.org/wp-content/uploads/2017/08/Misc-US-Historical-Holiday-Market-Recommendations-SIFMA.pdf
    Timestamp("1996-07-05"),  # Independence Day
    Timestamp("1997-12-26"),  # Christmas
    Timestamp("2004-01-02"),  # New Year's Day
    # Shortened sessions after the September 11 attacks. The BMA made no early close recommendation
    # from 2001-09-20 onward.
    # https://web.archive.org/web/20010918224250/http://www.bondmarkets.com:80/pr/2001/september13.shtml
    Timestamp("2001-09-13"),
    # No BMA release found for the 14th; a news report attributes the 2:00 pm close to the BMA
    # https://archives.starbulletin.com/2001/09/14/business/market.html
    Timestamp("2001-09-14"),
    # https://web.archive.org/web/20010919102724/http://www.bondmarkets.com:80/pr/2001/september17.shtml
    Timestamp("2001-09-17"),
    # https://web.archive.org/web/20010920103803/http://www.bondmarkets.com:80/pr/2001/september18.shtml
    Timestamp("2001-09-18"),
    Timestamp("2001-09-19"),
    # National Day of Mourning for President Ford
    # https://mondovisione.com/news/sifma-recommends-early-market-close-on-tuesday-january-2-2007-for-trading-of-us--2011124
    Timestamp("2007-01-02"),
    # National Day of Mourning for President Carter
    # https://www.sifma.org/news/press-releases/sifma-recommends-early-market-close-on-january-9-2025-for-the-national-day-of-mourning-in-honor-of-former-president-carter
    Timestamp("2025-01-09"),
]

##################################################
# US Memorial Day (Decoration Day) May 30
#    Closed every year since 1873
#    Observed on Monday since 1971
##################################################
USMemorialDay = Holiday(
    "Memorial Day",
    month=5,
    day=25,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
    offset=DateOffset(weekday=MO(1)),
)

DayBeforeUSMemorialDay2pmEarlyClose = Holiday(
    "Day Before Memorial Day",
    month=5,
    day=25,
    offset=[DateOffset(weekday=MO(1)), Day(-3)],
)

#######################################
# US Juneteenth (June 19th)
#######################################
USJuneteenthAfter2022 = Holiday(
    "Juneteenth Starting at 2022",
    start_date=Timestamp("2022-06-19"),
    month=6,
    day=19,
    observance=nearest_workday,
)

#######################################
# US Independence Day July 4
#######################################
USIndependenceDay = Holiday(
    "July 4th",
    month=7,
    day=4,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
    observance=nearest_workday,
)

# Day before Independence Day
DayBeforeUSIndependenceDay2pmEarlyClose = Holiday(
    "Day Before Independence Day",
    month=7,
    day=4,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
    observance=previous_workday,
)

# When July 4th is a Saturday, the previous Friday is a holiday
# and the previous Thursday is an early close
ThursdayBeforeUSIndependenceDay2pmEarlyClose = Holiday(
    "Thursday Before Independence Day",
    month=7,
    day=2,
    days_of_week=(THURSDAY,),
)

#################################################
# US Labor Day
#################################################
USLaborDay = Holiday("Labor Day", month=9, day=1, offset=DateOffset(weekday=MO(1)))

#################################################
# Columbus Day
#################################################
USColumbusDay = Holiday(
    "Columbus Day",
    month=10,
    day=1,
    offset=DateOffset(weekday=MO(2)),
)

##########################################################
# Armistice/Veterans day
# When falls on Saturday, no holiday is observed.
# When falls on Sunday, the Monday following is a holiday.
##########################################################
USVeteransDay = Holiday(
    "Veterans Day",
    month=11,
    day=11,
    # SIFMA guidance for observing only Mon-Fri or Sunday->Monday
    # appears consistent for many years. This rule doesn't specify
    # a start_date, letting it apply further back if needed by other logic,
    # while effectively covering 2023+ due to the days_of_week filter.
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
    observance=sunday_to_monday,
)

################################################
# US Thanksgiving Nov 30
################################################
USThanksgivingDay = Holiday("Thanksgiving", month=11, day=1, offset=DateOffset(weekday=TH(4)))

DayAfterThanksgiving2pmEarlyClose = Holiday(
    "Black Friday",
    month=11,
    day=1,
    offset=[DateOffset(weekday=TH(4)), Day(1)],
)

################################
# Christmas Dec 25
################################
Christmas = Holiday(
    "Christmas",
    month=12,
    day=25,
    observance=nearest_workday,
)

ChristmasEve2pmEarlyClose = Holiday(
    "Christmas Eve",
    month=12,
    day=25,
    observance=previous_workday,
)

# When Christmas is on a Saturday it is observed on Friday the 24th
# Early close on Thursday 23rd
ChristmasEveThursday2pmEarlyClose = Holiday(
    "Christmas Eve on Thursday",
    month=12,
    day=23,
    days_of_week=(THURSDAY,),
)

############################################################################
# UK Specific Holidays
############################################################################

# Remarkably, in 2022 SIFMA recommended NO new year's day observance in the US (Saturday)
#             but in the UK it was observed on Monday requiring a different rule
UKNewYearsDay = Holiday(
    "New Years Day",
    month=1,
    day=1,
    observance=next_monday,
)

UKGoodFriday = Holiday("Good Friday", month=1, day=1, offset=[Easter(), Day(-2)])

UKEasterMonday = Holiday("Easter Monday", month=1, day=1, offset=[Easter(), Day(+1)])

# Observed first Monday in May
# In 2020 it was moved to Friday May 8 for the 75th anniversary of VE Day
UKMayDayThru2019 = Holiday(
    "May Day",
    month=5,
    day=1,
    offset=DateOffset(weekday=MO(1)),
    end_date=Timestamp("2019-12-31"),
)

UKMayDayFrom2021 = Holiday(
    "May Day",
    month=5,
    day=1,
    offset=DateOffset(weekday=MO(1)),
    start_date=Timestamp("2021-01-01"),
)

UKMayDay2020 = [
    Timestamp("2020-05-08", tz="UTC"),
]

# Almost always follows US Memorial Day except for
UKSpringBankAdHoc = [
    Timestamp("2022-06-02", tz="UTC"),
]

UKPlatinumJubilee2022 = [
    Timestamp("2022-06-03", tz="UTC"),
]

# State Funeral of Queen Elizabeth II
UKStateFuneral2022 = [
    Timestamp("2022-09-19", tz="UTC"),
]

# Coronation of King Charles III
UKCoronation2023 = [
    Timestamp("2023-05-08", tz="UTC"),
]

# Observed last Monday in August in England, Wales, and Northern Ireland
# Observed first Monday in August in Scotland
# Coded as last Monday
# https://www.timeanddate.com/holidays/uk/summer-bank-holiday
UKSummerBank = Holiday(
    "Summer Bank Holiday",
    month=8,
    day=31,
    offset=DateOffset(weekday=MO(-1)),
)

# UK observes Christmas on Tuesday when Boxing Day is on Monday
# UK observes Christmas on Monday when Christmas is on Saturday
FridayChristmasEve = Holiday(
    "Friday Christmas Eve",
    month=12,
    day=24,
    days_of_week=(FRIDAY,),
)

UKChristmas = Holiday(
    "Christmas",
    month=12,
    day=25,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)

# If christmas day is Saturday Monday 27th is a holiday
# If christmas day is sunday the Tuesday 27th is a holiday
UKWeekendChristmas = Holiday(
    "Weekend Christmas",
    month=12,
    day=27,
    days_of_week=(MONDAY, TUESDAY),
)

# Boxing day
UKBoxingDay = Holiday(
    "Boxing Day",
    month=12,
    day=26,
    days_of_week=(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)

# If boxing day is saturday then Monday 28th is a holiday
# If boxing day is sunday then Tuesday 28th is a holiday
UKWeekendBoxingDay = Holiday(
    "Weekend Boxing Day",
    month=12,
    day=28,
    days_of_week=(MONDAY, TUESDAY),
)


############################################################################
# Japan Specific Holidays
############################################################################

# Japanese banks close on Jan 2 and Jan 3. When either is a Monday it is
# already closed as the UK New Year's Day observance.
JapanBankHolidayJan2 = Holiday(
    "Bank Holiday",
    month=1,
    day=2,
    days_of_week=(TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)

JapanBankHolidayJan3 = Holiday(
    "Bank Holiday",
    month=1,
    day=3,
    days_of_week=(TUESDAY, WEDNESDAY, THURSDAY, FRIDAY),
)
