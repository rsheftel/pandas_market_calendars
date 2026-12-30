from typing import Any


"""
Bombay Stock Exchnage
"""

from datetime import time
from zoneinfo import ZoneInfo

from pandas import Timestamp

from pandas_market_calendars.market_calendar import MarketCalendar


BSEClosedDay = [
    Timestamp("1997-01-23", tz="UTC"),
    Timestamp("1997-03-07", tz="UTC"),
    Timestamp("1997-03-24", tz="UTC"),
    Timestamp("1997-04-08", tz="UTC"),
    Timestamp("1997-04-14", tz="UTC"),
    Timestamp("1997-04-16", tz="UTC"),
    Timestamp("1997-04-18", tz="UTC"),
    Timestamp("1997-05-01", tz="UTC"),
    Timestamp("1997-05-08", tz="UTC"),
    Timestamp("1997-08-15", tz="UTC"),
    Timestamp("1997-08-18", tz="UTC"),
    Timestamp("1997-08-25", tz="UTC"),
    Timestamp("1997-10-02", tz="UTC"),
    Timestamp("1997-10-28", tz="UTC"),
    Timestamp("1997-10-29", tz="UTC"),
    Timestamp("1997-10-31", tz="UTC"),
    Timestamp("1997-12-25", tz="UTC"),
    Timestamp("1998-04-09", tz="UTC"),
    Timestamp("1998-04-14", tz="UTC"),
    Timestamp("1998-04-28", tz="UTC"),
    Timestamp("1998-12-25", tz="UTC"),
    Timestamp("1999-01-01", tz="UTC"),
    Timestamp("1999-01-20", tz="UTC"),
    Timestamp("1999-01-26", tz="UTC"),
    Timestamp("1999-03-02", tz="UTC"),
    Timestamp("1999-03-18", tz="UTC"),
    Timestamp("1999-03-25", tz="UTC"),
    Timestamp("1999-03-29", tz="UTC"),
    Timestamp("1999-04-02", tz="UTC"),
    Timestamp("1999-04-14", tz="UTC"),
    Timestamp("1999-04-27", tz="UTC"),
    Timestamp("1999-04-30", tz="UTC"),
    Timestamp("1999-09-13", tz="UTC"),
    Timestamp("1999-10-19", tz="UTC"),
    Timestamp("1999-11-08", tz="UTC"),
    Timestamp("1999-11-10", tz="UTC"),
    Timestamp("1999-11-23", tz="UTC"),
    Timestamp("1999-12-31", tz="UTC"),
    Timestamp("2000-01-26", tz="UTC"),
    Timestamp("2000-03-17", tz="UTC"),
    Timestamp("2000-03-20", tz="UTC"),
    Timestamp("2000-04-14", tz="UTC"),
    Timestamp("2000-04-21", tz="UTC"),
    Timestamp("2000-05-01", tz="UTC"),
    Timestamp("2000-08-15", tz="UTC"),
    Timestamp("2000-09-01", tz="UTC"),
    Timestamp("2000-10-02", tz="UTC"),
    Timestamp("2000-12-25", tz="UTC"),
    Timestamp("2001-01-01", tz="UTC"),
    Timestamp("2001-01-26", tz="UTC"),
    Timestamp("2001-03-06", tz="UTC"),
    Timestamp("2001-04-05", tz="UTC"),
    Timestamp("2001-04-13", tz="UTC"),
    Timestamp("2001-05-01", tz="UTC"),
    Timestamp("2001-08-15", tz="UTC"),
    Timestamp("2001-08-22", tz="UTC"),
    Timestamp("2001-10-02", tz="UTC"),
    Timestamp("2001-10-26", tz="UTC"),
    Timestamp("2001-11-16", tz="UTC"),
    Timestamp("2001-11-30", tz="UTC"),
    Timestamp("2001-12-17", tz="UTC"),
    Timestamp("2001-12-25", tz="UTC"),
    Timestamp("2002-03-25", tz="UTC"),
    Timestamp("2002-03-29", tz="UTC"),
    Timestamp("2002-05-01", tz="UTC"),
    Timestamp("2002-08-15", tz="UTC"),
    Timestamp("2002-09-10", tz="UTC"),
    Timestamp("2002-10-02", tz="UTC"),
    Timestamp("2002-10-15", tz="UTC"),
    Timestamp("2002-11-06", tz="UTC"),
    Timestamp("2002-11-19", tz="UTC"),
    Timestamp("2002-12-25", tz="UTC"),
    Timestamp("2003-02-13", tz="UTC"),
    Timestamp("2003-03-14", tz="UTC"),
    Timestamp("2003-03-18", tz="UTC"),
    Timestamp("2003-04-14", tz="UTC"),
    Timestamp("2003-04-18", tz="UTC"),
    Timestamp("2003-05-01", tz="UTC"),
    Timestamp("2003-08-15", tz="UTC"),
    Timestamp("2003-10-02", tz="UTC"),
    Timestamp("2003-11-26", tz="UTC"),
    Timestamp("2003-12-25", tz="UTC"),
    Timestamp("2004-01-01", tz="UTC"),
    Timestamp("2004-01-26", tz="UTC"),
    Timestamp("2004-02-02", tz="UTC"),
    Timestamp("2004-03-02", tz="UTC"),
    Timestamp("2004-04-09", tz="UTC"),
    Timestamp("2004-04-14", tz="UTC"),
    Timestamp("2004-04-26", tz="UTC"),
    Timestamp("2004-10-13", tz="UTC"),
    Timestamp("2004-10-22", tz="UTC"),
    Timestamp("2004-11-15", tz="UTC"),
    Timestamp("2004-11-26", tz="UTC"),
    Timestamp("2005-01-21", tz="UTC"),
    Timestamp("2005-01-26", tz="UTC"),
    Timestamp("2005-03-25", tz="UTC"),
    Timestamp("2005-04-14", tz="UTC"),
    Timestamp("2005-07-28", tz="UTC"),
    Timestamp("2005-08-15", tz="UTC"),
    Timestamp("2005-09-07", tz="UTC"),
    Timestamp("2005-10-12", tz="UTC"),
    Timestamp("2005-11-03", tz="UTC"),
    Timestamp("2005-11-04", tz="UTC"),
    Timestamp("2005-11-15", tz="UTC"),
    Timestamp("2006-01-11", tz="UTC"),
    Timestamp("2006-01-26", tz="UTC"),
    Timestamp("2006-02-09", tz="UTC"),
    Timestamp("2006-03-15", tz="UTC"),
    Timestamp("2006-04-06", tz="UTC"),
    Timestamp("2006-04-11", tz="UTC"),
    Timestamp("2006-04-14", tz="UTC"),
    Timestamp("2006-05-01", tz="UTC"),
    Timestamp("2006-08-15", tz="UTC"),
    Timestamp("2006-10-02", tz="UTC"),
    Timestamp("2006-10-24", tz="UTC"),
    Timestamp("2006-10-25", tz="UTC"),
    Timestamp("2006-12-25", tz="UTC"),
    Timestamp("2007-01-01", tz="UTC"),
    Timestamp("2007-01-26", tz="UTC"),
    Timestamp("2007-01-30", tz="UTC"),
    Timestamp("2007-02-16", tz="UTC"),
    Timestamp("2007-03-27", tz="UTC"),
    Timestamp("2007-04-06", tz="UTC"),
    Timestamp("2007-05-01", tz="UTC"),
    Timestamp("2007-05-02", tz="UTC"),
    Timestamp("2007-08-15", tz="UTC"),
    Timestamp("2007-10-02", tz="UTC"),
    Timestamp("2007-12-21", tz="UTC"),
    Timestamp("2007-12-25", tz="UTC"),
    Timestamp("2008-03-06", tz="UTC"),
    Timestamp("2008-03-20", tz="UTC"),
    Timestamp("2008-03-21", tz="UTC"),
    Timestamp("2008-04-14", tz="UTC"),
    Timestamp("2008-04-18", tz="UTC"),
    Timestamp("2008-05-01", tz="UTC"),
    Timestamp("2008-05-19", tz="UTC"),
    Timestamp("2008-08-15", tz="UTC"),
    Timestamp("2008-09-03", tz="UTC"),
    Timestamp("2008-10-02", tz="UTC"),
    Timestamp("2008-10-09", tz="UTC"),
    Timestamp("2008-10-30", tz="UTC"),
    Timestamp("2008-11-13", tz="UTC"),
    Timestamp("2008-11-27", tz="UTC"),
    Timestamp("2008-12-09", tz="UTC"),
    Timestamp("2008-12-25", tz="UTC"),
    Timestamp("2009-01-08", tz="UTC"),
    Timestamp("2009-01-26", tz="UTC"),
    Timestamp("2009-02-23", tz="UTC"),
    Timestamp("2009-03-10", tz="UTC"),
    Timestamp("2009-03-11", tz="UTC"),
    Timestamp("2009-04-03", tz="UTC"),
    Timestamp("2009-04-07", tz="UTC"),
    Timestamp("2009-04-10", tz="UTC"),
    Timestamp("2009-04-14", tz="UTC"),
    Timestamp("2009-04-30", tz="UTC"),
    Timestamp("2009-05-01", tz="UTC"),
    Timestamp("2009-09-21", tz="UTC"),
    Timestamp("2009-09-28", tz="UTC"),
    Timestamp("2009-10-02", tz="UTC"),
    Timestamp("2009-10-13", tz="UTC"),
    Timestamp("2009-10-19", tz="UTC"),
    Timestamp("2009-11-02", tz="UTC"),
    Timestamp("2009-12-25", tz="UTC"),
    Timestamp("2009-12-28", tz="UTC"),
    Timestamp("2010-01-01", tz="UTC"),
    Timestamp("2010-01-26", tz="UTC"),
    Timestamp("2010-02-12", tz="UTC"),
    Timestamp("2010-03-01", tz="UTC"),
    Timestamp("2010-03-24", tz="UTC"),
    Timestamp("2010-04-02", tz="UTC"),
    Timestamp("2010-04-14", tz="UTC"),
    Timestamp("2010-09-10", tz="UTC"),
    Timestamp("2010-11-17", tz="UTC"),
    Timestamp("2010-12-17", tz="UTC"),
    Timestamp("2011-01-26", tz="UTC"),
    Timestamp("2011-03-02", tz="UTC"),
    Timestamp("2011-04-12", tz="UTC"),
    Timestamp("2011-04-14", tz="UTC"),
    Timestamp("2011-04-22", tz="UTC"),
    Timestamp("2011-08-15", tz="UTC"),
    Timestamp("2011-08-31", tz="UTC"),
    Timestamp("2011-09-01", tz="UTC"),
    Timestamp("2011-10-06", tz="UTC"),
    Timestamp("2011-10-27", tz="UTC"),
    Timestamp("2011-11-07", tz="UTC"),
    Timestamp("2011-11-10", tz="UTC"),
    Timestamp("2011-12-06", tz="UTC"),
    Timestamp("2012-01-26", tz="UTC"),
    Timestamp("2012-02-20", tz="UTC"),
    Timestamp("2012-03-08", tz="UTC"),
    Timestamp("2012-04-05", tz="UTC"),
    Timestamp("2012-04-06", tz="UTC"),
    Timestamp("2012-05-01", tz="UTC"),
    Timestamp("2012-08-15", tz="UTC"),
    Timestamp("2012-08-20", tz="UTC"),
    Timestamp("2012-09-19", tz="UTC"),
    Timestamp("2012-10-02", tz="UTC"),
    Timestamp("2012-10-24", tz="UTC"),
    Timestamp("2012-11-14", tz="UTC"),
    Timestamp("2012-11-28", tz="UTC"),
    Timestamp("2012-12-25", tz="UTC"),
    Timestamp("2013-03-27", tz="UTC"),
    Timestamp("2013-03-29", tz="UTC"),
    Timestamp("2013-04-19", tz="UTC"),
    Timestamp("2013-04-24", tz="UTC"),
    Timestamp("2013-05-01", tz="UTC"),
    Timestamp("2013-08-09", tz="UTC"),
    Timestamp("2013-08-15", tz="UTC"),
    Timestamp("2013-09-09", tz="UTC"),
    Timestamp("2013-10-02", tz="UTC"),
    Timestamp("2013-10-16", tz="UTC"),
    Timestamp("2013-11-04", tz="UTC"),
    Timestamp("2013-11-15", tz="UTC"),
    Timestamp("2013-12-25", tz="UTC"),
    Timestamp("2014-02-27", tz="UTC"),
    Timestamp("2014-03-17", tz="UTC"),
    Timestamp("2014-04-08", tz="UTC"),
    Timestamp("2014-04-14", tz="UTC"),
    Timestamp("2014-04-18", tz="UTC"),
    Timestamp("2014-04-24", tz="UTC"),
    Timestamp("2014-05-01", tz="UTC"),
    Timestamp("2014-07-29", tz="UTC"),
    Timestamp("2014-08-15", tz="UTC"),
    Timestamp("2014-08-29", tz="UTC"),
    Timestamp("2014-10-02", tz="UTC"),
    Timestamp("2014-10-03", tz="UTC"),
    Timestamp("2014-10-06", tz="UTC"),
    Timestamp("2014-10-15", tz="UTC"),
    Timestamp("2014-10-23", tz="UTC"),  # Thu, Diwali/Laxmi Puja. muhurat trading day
    Timestamp("2014-10-24", tz="UTC"),
    Timestamp("2014-11-04", tz="UTC"),
    Timestamp("2014-11-06", tz="UTC"),
    Timestamp("2014-12-25", tz="UTC"),
    Timestamp("2015-01-26", tz="UTC"),
    Timestamp("2015-02-17", tz="UTC"),
    Timestamp("2015-03-06", tz="UTC"),
    Timestamp("2015-04-02", tz="UTC"),
    Timestamp("2015-04-03", tz="UTC"),
    Timestamp("2015-04-14", tz="UTC"),
    Timestamp("2015-05-01", tz="UTC"),
    Timestamp("2015-09-17", tz="UTC"),
    Timestamp("2015-09-25", tz="UTC"),
    Timestamp("2015-10-02", tz="UTC"),
    Timestamp("2015-10-22", tz="UTC"),
    Timestamp("2015-11-11", tz="UTC"),  # Wed, Diwali/Laxmi Puja. muhurat trading day
    Timestamp("2015-11-12", tz="UTC"),
    Timestamp("2015-11-25", tz="UTC"),
    Timestamp("2015-12-25", tz="UTC"),
    Timestamp("2016-01-26", tz="UTC"),
    Timestamp("2016-03-07", tz="UTC"),
    Timestamp("2016-03-24", tz="UTC"),
    Timestamp("2016-03-25", tz="UTC"),
    Timestamp("2016-04-14", tz="UTC"),
    Timestamp("2016-04-15", tz="UTC"),
    Timestamp("2016-04-19", tz="UTC"),
    Timestamp("2016-07-06", tz="UTC"),
    Timestamp("2016-08-15", tz="UTC"),
    Timestamp("2016-09-05", tz="UTC"),
    Timestamp("2016-09-13", tz="UTC"),
    Timestamp("2016-10-11", tz="UTC"),
    Timestamp("2016-10-12", tz="UTC"),
    Timestamp("2016-10-31", tz="UTC"),
    Timestamp("2016-11-14", tz="UTC"),
    Timestamp("2017-01-26", tz="UTC"),
    Timestamp("2017-02-24", tz="UTC"),
    Timestamp("2017-03-13", tz="UTC"),
    Timestamp("2017-04-04", tz="UTC"),
    Timestamp("2017-04-14", tz="UTC"),
    Timestamp("2017-05-01", tz="UTC"),
    Timestamp("2017-06-26", tz="UTC"),
    Timestamp("2017-08-15", tz="UTC"),
    Timestamp("2017-08-25", tz="UTC"),
    Timestamp("2017-10-02", tz="UTC"),
    Timestamp("2017-10-19", tz="UTC"),  # Thu, Diwali/Laxmi Puja. muhurat trading day
    Timestamp("2017-10-20", tz="UTC"),
    Timestamp("2017-12-25", tz="UTC"),
    Timestamp("2018-01-26", tz="UTC"),
    Timestamp("2018-02-13", tz="UTC"),
    Timestamp("2018-03-02", tz="UTC"),
    Timestamp("2018-03-29", tz="UTC"),
    Timestamp("2018-03-30", tz="UTC"),
    Timestamp("2018-05-01", tz="UTC"),
    Timestamp("2018-08-15", tz="UTC"),
    Timestamp("2018-08-22", tz="UTC"),
    Timestamp("2018-09-13", tz="UTC"),
    Timestamp("2018-09-20", tz="UTC"),
    Timestamp("2018-10-02", tz="UTC"),
    Timestamp("2018-10-18", tz="UTC"),
    Timestamp("2018-11-07", tz="UTC"),  # Wed, Diwali/Laxmi Puja. muhurat trading day
    Timestamp("2018-11-08", tz="UTC"),
    Timestamp("2018-11-23", tz="UTC"),
    Timestamp("2018-12-25", tz="UTC"),
    Timestamp("2019-01-26", tz="UTC"),
    Timestamp("2019-03-02", tz="UTC"),
    Timestamp("2019-03-04", tz="UTC"),
    Timestamp("2019-03-21", tz="UTC"),
    Timestamp("2019-04-17", tz="UTC"),
    Timestamp("2019-04-19", tz="UTC"),
    Timestamp("2019-04-29", tz="UTC"),
    Timestamp("2019-05-01", tz="UTC"),
    Timestamp("2019-06-05", tz="UTC"),
    Timestamp("2019-08-12", tz="UTC"),
    Timestamp("2019-08-15", tz="UTC"),
    Timestamp("2019-09-02", tz="UTC"),
    Timestamp("2019-09-10", tz="UTC"),
    Timestamp("2019-10-02", tz="UTC"),
    Timestamp("2019-10-08", tz="UTC"),
    Timestamp("2019-10-21", tz="UTC"),
    Timestamp("2019-10-28", tz="UTC"),
    Timestamp("2019-11-12", tz="UTC"),
    Timestamp("2019-12-25", tz="UTC"),
    Timestamp("2020-02-21", tz="UTC"),
    Timestamp("2020-03-10", tz="UTC"),
    Timestamp("2020-04-02", tz="UTC"),
    Timestamp("2020-04-06", tz="UTC"),
    Timestamp("2020-04-10", tz="UTC"),
    Timestamp("2020-04-14", tz="UTC"),
    Timestamp("2020-05-01", tz="UTC"),
    Timestamp("2020-05-25", tz="UTC"),
    Timestamp("2020-10-02", tz="UTC"),
    Timestamp("2020-11-16", tz="UTC"),
    Timestamp("2020-11-30", tz="UTC"),
    Timestamp("2020-12-25", tz="UTC"),
    Timestamp("2021-01-26", tz="UTC"),  # Republic Day
    Timestamp("2021-03-11", tz="UTC"),  # Maha Shivaratri
    Timestamp("2021-03-29", tz="UTC"),  # Holi
    Timestamp("2021-04-02", tz="UTC"),  # Good Friday
    Timestamp("2021-04-14", tz="UTC"),  # Dr.Baba Saheb Ambedkar Jayanti
    Timestamp("2021-04-21", tz="UTC"),  # Ram Navami
    Timestamp("2021-05-13", tz="UTC"),  # Id-ul-Fitr
    Timestamp("2021-07-21", tz="UTC"),  # Id-al-Adha
    Timestamp("2021-08-19", tz="UTC"),  # Ashura
    Timestamp("2021-09-10", tz="UTC"),  # Ganesh Chaturthi
    Timestamp("2021-10-15", tz="UTC"),  # Vijaya Dashami
    Timestamp("2021-11-04", tz="UTC"),  # Diwali/Laxmi Puja. muhurat trading day
    Timestamp("2021-11-05", tz="UTC"),  # Diwali/Laxmi Puja
    Timestamp("2021-11-19", tz="UTC"),  # Guru Nanak Jayanti
    Timestamp("2022-01-26", tz="UTC"),  # Republic Day
    Timestamp("2022-03-01", tz="UTC"),  # Maha Shivaratri
    Timestamp("2022-03-18", tz="UTC"),  # Holi
    Timestamp("2022-04-14", tz="UTC"),  # Dr.Baba Saheb Ambedkar Jayanti
    Timestamp("2022-04-15", tz="UTC"),  # Good Friday
    Timestamp("2022-05-03", tz="UTC"),  # Id-ul-Fitr
    Timestamp("2022-08-09", tz="UTC"),  # Moharram
    Timestamp("2022-08-15", tz="UTC"),  # Independence Day
    Timestamp("2022-08-31", tz="UTC"),  # Ganesh Chaturthi
    Timestamp("2022-10-05", tz="UTC"),  # Vijaya Dashami
    Timestamp("2022-10-24", tz="UTC"),  # Diwali/Laxmi Puja. muhurat trading day
    Timestamp("2022-10-26", tz="UTC"),  # Diwali-Balipratipada
    Timestamp("2022-11-08", tz="UTC"),  # Guru Nanak Jayanti
    Timestamp("2023-01-26", tz="UTC"),  # Thu, Republic Day
    Timestamp("2023-03-07", tz="UTC"),  # Wed, Holi
    Timestamp("2023-03-18", tz="UTC"),  # Sat, Maha Shivaratri
    Timestamp("2023-03-30", tz="UTC"),  # Thu, Ramanavami
    Timestamp("2023-04-04", tz="UTC"),  # Tue, Mahavir Jayanthi
    Timestamp("2023-04-07", tz="UTC"),  # Fri, Good Friday
    Timestamp("2023-04-14", tz="UTC"),  # Fri, Ambedkar Jayanti
    Timestamp("2023-04-22", tz="UTC"),  # Sat, EID AL FITR
    Timestamp("2023-05-01", tz="UTC"),  # Mon, Maharashtra Din
    Timestamp("2023-06-29", tz="UTC"),  # Wed, Bakri Id / Eid ul-Adha
    Timestamp("2023-08-15", tz="UTC"),  # Tue, Independence Day
    Timestamp("2023-09-19", tz="UTC"),  # Tue, Ganesh Chaturthi
    Timestamp("2023-10-02", tz="UTC"),  # Mon, Gandhi Jayanti
    Timestamp("2023-10-24", tz="UTC"),  # Tue, Dussehra
    Timestamp("2023-11-12", tz="UTC"),  # Sun, Diwali
    Timestamp("2023-11-14", tz="UTC"),  # Tue, Diwali
    Timestamp("2023-11-27", tz="UTC"),  # Mon, Guru Nanak's Birthday
    Timestamp("2023-12-25", tz="UTC"),  # Mon, Christmas
    Timestamp("2024-01-22", tz="UTC"),  # Mon, Ram Mandir Pran Pratishtha ceremony
    Timestamp("2024-01-26", tz="UTC"),  # Fri, Republic Day
    Timestamp("2024-03-08", tz="UTC"),  # Fri, Mahashivratri
    Timestamp("2024-03-25", tz="UTC"),  # Mon, Holi
    Timestamp("2024-03-29", tz="UTC"),  # Fri, Good Friday
    Timestamp("2024-04-11", tz="UTC"),  # Thu, Id-Ul-Fitr (Ramadan Eid)
    Timestamp("2024-04-17", tz="UTC"),  # Wed, Shri Ram Navmi
    Timestamp("2024-05-01", tz="UTC"),  # Wed, Maharashtra Din
    Timestamp("2024-05-20", tz="UTC"),  # Mon, General Parliamentary Elections
    Timestamp("2024-06-17", tz="UTC"),  # Mon, Bakri Id / Eid ul-Adha
    Timestamp("2024-07-17", tz="UTC"),  # Wed, Moharram
    Timestamp("2024-08-15", tz="UTC"),  # Thu, Independence Day
    Timestamp("2024-10-02", tz="UTC"),  # Wed, Mahatma Gandhi Jayanti
    Timestamp("2024-11-01", tz="UTC"),  # Fri, Diwali
    Timestamp("2024-11-15", tz="UTC"),  # Fri, Guru Nanak's Birthday
    Timestamp("2024-11-20", tz="UTC"),  # Wed, Maharashtra Assembly Elections
    Timestamp("2024-12-25", tz="UTC"),  # Wed, Christmas
    Timestamp("2025-02-26", tz="UTC"),  # Wed, Mahashivratri
    Timestamp("2025-03-14", tz="UTC"),  # Fri, Holi
    Timestamp("2025-03-31", tz="UTC"),  # Mon, Id-Ul-Fitr (Ramadan Eid)
    Timestamp("2025-04-10", tz="UTC"),  # Thu, Shri Mahavir Jayanti
    Timestamp("2025-04-14", tz="UTC"),  # Mon, Dr. Baba Saheb Ambedkar Jayanti
    Timestamp("2025-04-18", tz="UTC"),  # Fri, Good Friday
    Timestamp("2025-05-01", tz="UTC"),  # Thu, Maharashtra Day
    Timestamp("2025-08-15", tz="UTC"),  # Fri, Independence Day / Parsi New Year
    Timestamp("2025-08-27", tz="UTC"),  # Wed, Shri Ganesh Chaturthi
    Timestamp("2025-10-02", tz="UTC"),  # Thu, Mahatma Gandhi Jayanti / Dussehra
    Timestamp("2025-10-21", tz="UTC"),  # Tue, Diwali Laxmi Pujan
    Timestamp("2025-10-22", tz="UTC"),  # Wed, Balipratipada
    Timestamp("2025-11-05", tz="UTC"),  # Wed, Prakash Gurpurb Sri Guru Nanak Dev
    Timestamp("2025-12-25", tz="UTC"),  # Thu, Christmas
    Timestamp("2026-01-15", tz="UTC"),  # Thu, Maharashtra Municipal Elections
    Timestamp("2026-01-26", tz="UTC"),  # Mon, Republic Day
    Timestamp("2026-03-03", tz="UTC"),  # Tue, Holi
    Timestamp("2026-03-26", tz="UTC"),  # Thu, Shri Ram Navami
    Timestamp("2026-03-31", tz="UTC"),  # Tue, Shri Mahavir Jayanti
    Timestamp("2026-04-03", tz="UTC"),  # Fri, Good Friday
    Timestamp("2026-04-14", tz="UTC"),  # Tue, Dr. Baba Saheb Ambedkar Jayanti
    Timestamp("2026-05-01", tz="UTC"),  # Fri, Maharashtra Day
    Timestamp("2026-05-28", tz="UTC"),  # Thu, Bakri Id
    Timestamp("2026-06-26", tz="UTC"),  # Fri, Muharram
    Timestamp("2026-09-14", tz="UTC"),  # Mon, Ganesh Chaturthi
    Timestamp("2026-10-02", tz="UTC"),  # Fri, Mahatma Gandhi Jayanti
    Timestamp("2026-10-20", tz="UTC"),  # Tue, Dussehra
    Timestamp("2026-11-10", tz="UTC"),  # Tue, Diwali-Balipratipada
    Timestamp("2026-11-24", tz="UTC"),  # Tue, Prakash Gurpurb Sri Guru Nanak Dev
    Timestamp("2026-12-25", tz="UTC"),  # Fri, Christmas
    Timestamp("2027-01-26", tz="UTC"),  # Tue, Republic Day
    Timestamp("2027-03-10", tz="UTC"),  # Wed, Id-Ul-Fitr (Ramadan Eid)
    Timestamp("2027-03-22", tz="UTC"),  # Mon, Holi
    Timestamp("2027-03-26", tz="UTC"),  # Fri, Good Friday
    Timestamp("2027-04-14", tz="UTC"),  # Wed, Dr. Baba Saheb Ambedkar Jayanti
    Timestamp("2027-04-15", tz="UTC"),  # Thu, Shri Ram Navami
    Timestamp("2027-04-19", tz="UTC"),  # Mon, Shri Mahavir Jayanti
    Timestamp("2027-05-17", tz="UTC"),  # Mon, Bakri Id
    Timestamp("2027-06-16", tz="UTC"),  # Wed, Muharram
    Timestamp("2027-10-29", tz="UTC"),  # Fri, Diwali Laxmi Pujan
]


class BSEExchangeCalendar(MarketCalendar):
    """
    Exchange calendar for the Bombay Stock Exchange (BSE).
    Open Time: 9:15 AM, Asia/Calcutta
    Close Time: 3:30 PM, Asia/Calcutta

    Due to the complexity around the BSE holidays, we are hardcoding a list
    of holidays back to 1997, and forward through 2027.

    Weekend sessions since 2006 are listed in adhoc_sessions: union budget
    sessions at regular hours, and special live sessions held to test systems.
    Each has a BSE bhavcopy whose closes are the PREVCLOSE of the next session.
    Muhurat sessions are not included, on weekends or on weekdays.

    The sessions on 2024-03-02 and 2024-05-18 were held in two parts, modeled
    as interruptions from 10:00 AM to 11:30 AM.
    """

    aliases = ["BSE", "XBOM"]
    regular_market_times = {
        "market_open": ((None, time(9, 15)),),
        "market_close": ((None, time(15, 30)),),
    }

    @property
    def name(self) -> str:
        return "BSE"

    @property
    def full_name(self) -> str:
        return "Bombay Stock Exchange"

    @property
    def tz(self) -> Any:
        return ZoneInfo("Asia/Calcutta")

    @property
    def adhoc_holidays(self) -> list[Any]:
        return BSEClosedDay

    @property
    def adhoc_sessions(self) -> list[Any]:
        return [
            "2006-04-29",
            "2006-06-25",
            "2010-02-06",
            "2012-01-07",
            "2012-03-03",
            "2012-04-28",
            "2012-09-08",
            "2013-05-11",
            "2014-03-22",
            "2015-02-28",  # Union budget
            "2020-02-01",  # Union budget
            "2024-01-20",  # Regular hours, before the closure on 2024-01-22
            "2024-03-02",
            "2024-05-18",
            "2025-02-01",  # Union budget
            "2026-02-01",  # Union budget
        ]

    @property
    def special_opens_adhoc(self) -> list[Any]:
        return [
            (time(10, 30), ["2006-04-29", "2006-06-25"]),
            (time(11, 0), ["2010-02-06"]),
            (
                time(11, 15),
                ["2012-01-07", "2012-03-03", "2012-04-28", "2012-09-08", "2013-05-11", "2014-03-22"],
            ),
        ]

    @property
    def special_closes_adhoc(self) -> list[Any]:
        return [
            (time(11, 30), ["2006-06-25"]),
            (time(12, 30), ["2010-02-06", "2024-03-02", "2024-05-18"]),
            (
                time(12, 45),
                ["2012-01-07", "2012-03-03", "2012-04-28", "2012-09-08", "2013-05-11", "2014-03-22"],
            ),
            (time(13, 30), ["2006-04-29"]),
        ]

    @property
    def interruptions(self) -> list[Any]:
        return [
            ("2024-03-02", time(10, 0), time(11, 30)),
            ("2024-05-18", time(10, 0), time(11, 30)),
        ]


# Re-exported for backward compatibility; NSE lives in calendars/nse.py.
from pandas_market_calendars.calendars.nse import NSEExchangeCalendar  # noqa: F401
from pandas_market_calendars.holidays.nse import NSEClosedDay  # noqa: F401
