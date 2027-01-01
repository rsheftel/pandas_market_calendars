Change Log
==========

Unreleased
~~~~~~~~~~
- Keep individual break and session time lookups within special opening and closing hours, while preserving explicit overrides for the requested time.

5.7.4 (12/25/2026)
~~~~~~~~~~~~~~~~~~
- Closed XPHS on eight days without trading: 2020-01-13 (Taal Volcano ash), 2020-03-17 and 2020-03-18 (start of the COVID-19 quarantine), 2020-11-12, 2022-09-26 and 2024-07-24 (typhoons), 2022-12-26 (additional special day) and 2026-11-02 (All Souls' Day), and fixed the Riga and Vilnius holiday checks in the Nasdaq Baltic tests that pandas 3 skipped (PR #655)
- Fixed the JPX lunch break before November 21, 2011, which used today's 11:30 to 12:30 break for every year: the morning session now ends at 11:00, and the afternoon session follows the JPX trading hours history back to September 11, 1950, such as 13:00 to 15:00 in 1990 (PR #653)
- Closed CFE at 15:00 instead of 15:15 Chicago time on regular days from December 6, 2021, when Cboe moved the end of regular trading hours for VX futures (PR #652)
- Restored the 14:00 early close of SIFMA_US on Thursday, April 2, 2015, the day before Good Friday, which PR #548 had made a regular session (PR #651)
- Added the 23 make-up Saturday sessions of XTAI, TAIFEX and TAIFEX_Day from 2006-10-14 to 2018-12-22 as ad hoc sessions, with the Friday after-hours session counting toward the Saturday on TAIFEX since the after-hours launch (PR #648)
- Fixed HKEX using the Asia/Shanghai time zone instead of Asia/Hong_Kong, which put its sessions an hour off in UTC in the summers of 1986 to 1991, when only mainland China was on daylight saving time, and in the years before 1980 when only Hong Kong was (PR #614)
- Restored the historical night closes of the DCE and CZCE futures calendars, which had applied the current 23:00 close to their whole history: DCE closes at 02:30 before 2015-05-11 and at 23:30 until 2019-04-01, and CZCE closes at 23:30 until 2019-12-12 (PR #609)
- Fixed the first night session of the China futures calendars (SHFE, DCE, CZCE and INE) opening on the evening before night trading began, by moving each night session start date to the first trading date it applies to, such as 2013-12-23 for SHFE base metals (PR #608)
- Restored the historical CFFEX futures regular trading hours: CFFEX_IF (and the other index futures) opens at 9:15 and closes at 15:15 before 2016-01-01, and CFFEX_T opens at 9:15 before 2020-07-20 (PR #605)
- Added the 2027 holidays of XSHG, from the Shanghai Stock Exchange notice of 23 December 2026, and of XSES, from the Singapore Ministry of Manpower, which exchange_calendars does not have yet (PR #598)
- Closed the Nasdaq Baltic calendars XTAL, XRIS and XLIT on Christmas Day, which exchange_calendars only had for 2023, and added the other weekday closures of Riga and Vilnius since 2006 that were missing (PR #597)
- Updated the API reference to the current calendars and holidays module paths, so Sphinx can import them, and fixed old import lines in the usage and new market docs and the usage notebook (PR #596)
- Added the Ho Chi Minh City Stock Exchange (HOSE, alias XSTC), open 9:00 to 14:45 Asia/Ho_Chi_Minh with a break from 11:30 to 13:00, with the holidays from 2015 to 2026 (PR #594)
- Fixed CME_Equity closing at 12:00 instead of 12:15 on Black Friday, Christmas Eve and July 3 (when July 4th is a Tuesday to Friday), and showing no session on the National Days of Mourning of 2004-06-11, 2007-01-02, 2018-12-05 and 2025-01-09, and fixed CME_Rate having no early close at 12:00 on Juneteenth from 2022 and no session on 2025-01-09, when it closed at 12:15 (PR #592)
- Opened TASE at 9:45 before 2020-02-02, when the open moved to 10:00 (PR #589)
- Added the TASE holidays from 2005 to 2018, including the Knesset election days of 2013-01-22 and 2015-03-17 and the municipal election day of 2018-10-30 (PR #590)

5.7.3 (12/25/2026)
~~~~~~~~~~~~~~~~~~
- Fixed week, month, quarter and year date_range_htf returning the same day twice when a whole period is closed, such as Golden Week on XTKS, and keeping `periods` counted in distinct days (PR #563)
- Closed ICE early at 13:00 on Juneteenth from 2022, matching ICE's stock index and mortgage index futures (PR #564)
- Fixed date_range raising AttributeError or IndexError on schedules with no trading days, such as a weekend-only range, by returning an empty DatetimeIndex (PR #565)
- Closed SIFMA JP on Marine Day, Mountain Day, Sports Day and the Emperor's Birthday before 2022, including the 2020 and 2021 Olympic moves, matching the JPX rules (PR #566)
- Fixed date_range with session="closed_masked" to mask only gaps between local day boundaries, excluding skipped dates and avoiding grid resets across adjacent dates when intervals exceed 24 hours (PR #567)
- Fixed mark_session raising on valid timestamps when local midnight was skipped or repeated, such as in Cairo or Amman (PR #568)
- Closed XKRX on Constitution Day (July 17) from 2026, moved to the following Monday when it falls on a weekend (PR #569)
- Fixed empty schedules (a range with no valid days, or schedule_from_days on an empty index) returning object-dtype market_open/market_close columns, so they keep the tz-aware datetime dtypes of a non-empty schedule (PR #571)
- Closed BMF at 18:00 instead of 17:00 on days from November 4, 2019 while New York is on standard time (PR #572)
- Fixed XKRX showing regular hours on the first trading day of the year and on college entrance exam days, when it opens late (and on exam days also closes late), and added the 2026-11-19 exam day (PR #573)
- Fixed CME Globex Crypto having a duplicate special close on 2025-07-04, which caused close_time_on("2025-07-04") and cal["market_close", "2025-07-04"] to raise TypeError, while keeping the 12:00 close on 2025-07-04 and 16:00 close on 2026-07-03 (PR #574)
- Closed SIFMA UK on the one-off UK bank holidays of 2020-05-08 (VE Day, moved from May 4, which is now open), 2022-09-19 (state funeral of Queen Elizabeth II) and 2023-05-08 (coronation of King Charles III) (PR #575)
- Fixed TASE closing at 15:59 instead of 17:14 Monday to Thursday, with the earlier Sunday, pre-2013 and pre-2020 closes and 14:14 closes on the interim days of Passover and Sukkot from 2019 to 2027 (PR #581)
- Added the 2027 NSE and BSE holidays from the exchange circulars of 2026-12-22; the Diwali Muhurat day (2027-10-29) is closed on NSE until its session times are announced (PR #579)
- Closed HKEX at 12:30 on the half days before March 2011: Christmas Eve and New Year's Eve in 2009 and 2010, and Lunar New Year's Eve 2011 (PR #582)
- Fixed valid_days raising TypeError on NYSE, TASE and XTAE (and calendars inheriting from them) when a range crosses a change in the trading week with a time zone other than UTC, or for XTAE when the dates have a time zone (PR #576)
- Fixed date_range raising "negative dimensions are not allowed" or returning a timestamp before start or after end when start and end fall between the timestamps of the same session, by dropping a session that trimming leaves without timestamps (PR #577)
- Fixed open_at_time and is_open_now raising IndexError instead of ValueError for schedules with no trading days, such as a weekend-only range (PR #578)
- Fixed XTAE having two closes on interim days of Passover and Sukkot that are also Sundays or, from 2026, Fridays, so close_time_on raised TypeError and the schedule close depended on the requested range; these days now use the earlier close (PR #583)
- Closed BSE on Diwali Laxmi Pujan in 2014, 2015, 2017 and 2018 (2014-10-23, 2015-11-11, 2017-10-19 and 2018-11-07), when only the evening Muhurat session was held (PR #580)
- Added an adhoc_sessions property to MarketCalendar, empty by default, whose dates valid_days includes even when they fall outside the weekmask, such as weekend special sessions (PR #552)

5.7.2 (12/14/2026)
~~~~~~~~~~~~~~~~~~
- Closed TASE on 2021-03-23 (Knesset election), 2022-05-04 (Memorial Day) and 2024-02-27 (municipal elections), and opened it on 2023-03-08, 2023-10-31 and 2024-03-25 (PR #553)
- Fixed date_range and date_range_htf not ignoring periods=0 when start and end are both given (PR #554)
- Fixed the mirrored XSGO calendar having no market close by reading exchange_calendars close times defined as a property (17:00, 16:00 from March, 12:30 on December 24) (PR #555)
- Used the pre-2012 HKEX trading hours: 10:00 open with a 12:30-14:30 break until 2011-03-04, a 12:00-13:30 break from 2011-03-07, and the current 12:00-13:00 break from 2012-03-05 (PR #556)
- Fixed weekly date_range_htf with periods and the default closed="right" returning a week before start or an anchor day after end (PR #557)
- Added the 2027 mainland China holidays from the State Council arrangements to SSE and the mainland futures calendars, with fallback holiday rules starting in 2028 (PR #558)
- Fixed mark_session returning NaN instead of closed for a timestamp at the first market open when that open falls exactly on midnight of the schedule's timezone (PR #559)
- Fixed daily-stride date_range_htf raising OutOfBoundsDatetime near the 2262 timestamp limit and dropping sessions on seven-day business calendars (PR #560)
- Removed the unused internal _days_per_week helper and its tests, no longer needed after PR #560
- Fixed date_range with session="closed" and session="closed_masked" ending the wrap-around session an hour off midnight on daylight saving change days (PR #561)

5.7.1 (11/26/2026)
~~~~~~~~~~~~~~~~~~
- Added Taiwan Futures Exchange calendars: TAIFEX (aliases XTAF, TAIFEX_TX), whose trading day starts with the after-hours session at 15:00 on the previous trading day, and the regular-session TAIFEX_Day (PR #536)
- Treated the UK Summer Bank Holiday as a 15:00 JST early close rather than a full close on SIFMA JP (PR #537)
- Opened NSE on 33 days between 1996 and 2005 that were wrongly listed as closed (PR #539)
- Closed SIFMA JP on the Jan 2 and Jan 3 bank holidays when they fall Tuesday to Friday (PR #540)
- Treated five pre-2021 Good Fridays on SIFMA US as early closes rather than full closes, matching SIFMA recommendations (PR #541)
- Fixed weekly date_range_htf dropping the final complete week when end falls on its last trading day or the following weekend (PR #543)
- Fixed date_range treating numeric start and end bounds as exchange-local times; they are now read as POSIX seconds in UTC and converted to the schedule timezone (PR #545)
- Fixed mark_session labeling the end of a session as closed on daylight saving fall-back days when the session closes late in the day (PR #542)
- Fixed date_range aligning an end inside the last session of a multi-day schedule to the first session's frequency grid instead of the last session's, which could add an off-grid bar or drop a valid one (PR #544)
- Applied ASX regular holidays from 1994 instead of 2011, and closed ASX on 1999-12-31 (Y2K) and 2010-04-26 (ANZAC Day observed) (PR #546)
- Closed BMF on 2014-06-12 for the World Cup opening match in Sao Paulo (PR #547)
- Added unscheduled SIFMA US full closes (2001-09-11, 2001-09-12, 2004-06-11, 2012-10-30, 2018-12-05) and early closes for one-off events such as the September 11 reopening, Hurricane Sandy and presidential days of mourning (PR #548)
- Made the release workflow skip tag creation when the version tag already exists, so a failed publish can be retried

5.7.0 (11/25/2026)
~~~~~~~~~~~~~~~~~~
- Added HKEX half-day closes at 12:00 on the eves of Christmas, New Year and Lunar New Year (PR #528)
- Closed TASE on 2026-10-27 (Knesset election day) (PR #532)
- Fixed date_range_htf dropping the aligned end date for multi-day strides (PR #529)
- Added NASDAQ_23_5 and NYSE_Arca calendars with the 23/5 overnight session starting 2026-12-07; Nasdaq's night session ends at 03:55 ET, NYSE Arca runs to 04:00 (PR #531)
- Closed SIFMA JP on Japanese substitute and bridge holidays, including 2026-05-06 (Constitution Day observed) and 2026-09-22 (Silver Week bridge holiday) (PR #533)

5.6.1 (11/13/2026)
~~~~~~~~~~~~~~~~~~
- Closed CME Globex Grains on Juneteenth and restored CME Agriculture trading on 2018-12-05 (PR #518)
- Added Cursor Cloud agent setup notes to AGENTS.md (PR #519)
- Made schedule_from_days return an empty schedule when given no days, matching schedule() (PR #520)
- Made IEX valid_days accept tz-aware start dates (PR #521)
- Fixed binary weekmasks so only open days are counted when estimating business-day ranges (PR #523)
- Fixed BSE 2020 holidays: closed on 2020-05-25 (Id-ul-Fitr) and open on 2020-07-31 (PR #524)
- Fixed EUREX_Bond open times that were swapped around 2018-12-10 (PR #526)

5.6.0 (10/30/2026)
~~~~~~~~~~~~~~~~~~
- Fixed test assertion helpers for pandas 3.1 index frequency compatibility (PR #512)
- Fixed the ASX 2011 Easter Tuesday closure and weekend-eve early closes (PR #511)
- Treated the 2025-01-09 Carter National Day of Mourning as an early close on CME Agriculture (PR #493)
- Corrected CME Globex holiday closes across product calendars based on traded bars (PR #494)
- Added missing HKEX closures: the 2021-04-06 Easter Monday / Ching Ming overlap and typhoon closures on 2020-10-13, 2021-10-13 and 2024-09-06 (PR #495)
- Corrected historical TSX session dates (PR #496)
- Made IEX inherit NYSE holidays and early closes (PR #497)
- Kept the FX calendar closed over the weekend until Sunday evening (PR #501)
- Made EUREX close on 24 and 31 December and stopped rolling weekend Christmas holidays (PR #502)
- Treated UK Easter Monday and Boxing Day as early closes rather than full closes on SIFMA JP (PR #503)
- Added mainland China futures exchange calendars (SHFE, INE, DCE, CZCE, GFEX, CFFEX) (PR #505)
- Normalized schedule input dates at every datetime resolution, not just nanoseconds (PR #504)
- Restored Cboe Christmas Eve early closes (PR #513)
- Closed XTKS on 14 national holidays between 1990 and 1996 (PR #514)
- Raised the minimum pandas version to 2.3 (PR #515)
- Added Python 3.15 support (PR #515)
- Removed pandas 3.1 deprecation warnings from the library and tests (PR #515)
- Removed legacy pandas and Python compatibility code and resolved Ruff findings (PR #516)

5.5.0 (10/04/2026)
~~~~~~~~~~~~~~~~~~
- Added 2026-04-07 as an HKEX compensatory holiday for the Easter Monday / Ching Ming overlap (PR #472)
- Fixed the 2022 LSE spring bank holiday, keeping May 30 open after the holiday was moved for the Platinum Jubilee; corrected Jubilee holiday assertions (PR #473)
- Added missing 2024 and 2026 special trading holidays to the BSE/NSE calendars (PR #474)
- Fixed cloudpickle serialization of mirrored calendar classes to preserve the calendar registry (PR #476)
- Fixed CME equity schedules to remove the obsolete 15:15–15:30 CT pause from trade date 2021-06-28 while preserving historical breaks (PR #478)
- Overhauled the NSE calendar with curated holidays, era-dependent trading hours, weekday Muhurat sessions, and the 2021 outage interruption; retained backward-compatible imports (PR #479)
- Fixed SIX New Year's Eve weekend handling so it does not close the preceding Friday (PR #482)
- Updated the TASE calendar for its Monday-Friday trading week from 2026-01-05, including the transition, 2026-2027 holidays, and Friday early close (PR #485)

5.4.0 (05/25/2026)
~~~~~~~~~~~~~~~~~~
- PR #462 to fix numerous issues
  - remove global pandas holiday-calendar start-date mutations while preserving local historical holiday bounds
  - fix schedule merges that create non-overlapping inner intervals
  - fix CME calendar regressions for Globex holidays, fixed-income hours, agriculture hours, and historical equity hours
  - add explicit CME_TradeDate support for CME settlement/trade-date users while keeping CME_Equity schedule-day semantics intact
  - fix NYSE early-close post-market handling, BSE/NSE aliases and 2024 election holiday, NYSE rollback behavior, and EUREX regular open/close hours
  - add EUREX_PrePost / EUREX_Extended for the EUREX pre/post UTC session endpoints requested in Pre and Post schedule for EUREX #184 while keeping generic EUREX regular-hours-only
  - document that calendars are package-shipped code, not live server-provided data
  - harden date-specific market-time helpers so they use the same cutover/offset resolver as generated schedules
  Fixes #207
  Fixes #242
  Fixes #244
  Fixes #301
  Fixes #340
  Fixes #344
  Fixes #355
  Fixes #356
  Fixes #382
  Fixes #387
  Fixes #441

  Related #184
  Related #343

- Add type hints to all public methods and functions, and to internal methods where it improves readability

5.3.2 (04/04/2026)
~~~~~~~~~~~~~~~~~~
- PR #456 to fix issue on CME calendars

5.3.1 (03/03/2026)
~~~~~~~~~~~~~~~~~~
- PR #443 to fix issue #343 on CME calendars
- PR #444 to fix issues with SIFMA calendars

5.3.0 (01/25/2026)
~~~~~~~~~~~~~~~~~~
- Major refactoring from PR #439 to improve code maintainability and performance
    - Replace Black and isort with Ruff for faster, unified formatting and linting
    - Add ty type checker (Astral) to dev dependencies
    - Enable comprehensive linting rules with sensible defaults for this codebase
    - Fix mutable default argument bugs in calendar_utils.py
    - Fix pandas 3.0 compatibility - All datetime64 dtype issues resolved
    - Fix XTAE calendar - Correct weekmask for Tel Aviv Stock Exchange
    - Fix date_range_htf - Period boundary calculation fixes
    - Add calendar source references - Closes Add reference/source for calendars informations #392
- Added BSE holidays for 2026 and 2027 #438
- Added NSE holidays for 2026 and 2027 #437
- Added CN holidays for 2026 and 2027 #436
- Added JPX holidays for 2026 and 2027 #435

5.2.4 (01/07/2026)
~~~~~~~~~~~~~~~~~~
- removed caching of holidays
- fix: TSX calendar not respecting early close on Christmas Eve #433
- Update list of BSE holidays for 2025 and 2026 #430

5.2.3 (12/27/2025)
~~~~~~~~~~~~~~~~~~
- Fixed missing early close for Independence Day in CBOE calendars (CFE, CBOE_Index_Options, CBOE_Equity_Options)
- Fixed #260
- Fixed #230
- Fixed #407
- Multiple fixes to the build process and to incorporate more AI capabilities

5.2.0 (12/17/2025)
~~~~~~~~~~~~~~~~~~
- Added AGENTS.md as instructions file for agentic AI agents
- Added Chinese holidays for 2026 #413

5.1.3 (11/01/2025)
~~~~~~~~~~~~~~~~~~
- Added items to pyproject.toml for using uv for development
- Better merge_schedules outer join handling #406
- Use pandas min/max to account for NaT #410
- Added early closes for ASX (#399)
- Added USIndependenceDayBefore2022PreviousDay for CME Equity Calendar (#400)

5.1.1 (06/22/2025)
~~~~~~~~~~~~~~~~~~
- Fix the close time for BMF (#391 #393)
- Bring backward compatability to python 3.8, lower min version to that

5.1.0 (04/22/2025)
~~~~~~~~~~~~~~~~~~
- Implement robust SIFMA Good Friday logic #385

5.0.0 (04/07/2025)
~~~~~~~~~~~~~~~~~~
- Add human readable names from PR #380
- Replace all usage of pytz with the new zoneinfo standard
- Bump min python version to 3.9

4.6.1 (01/23/2025)
~~~~~~~~~~~~~~~~~~
- patch to fix the regression error in #376

4.6.0 (01/16/2025)
~~~~~~~~~~~~~~~~~~
- Updated usage.ipynb with information on added features
- Added mark_session() Util Function
- Added MarketCalendar.date_range_htf() Method
- Added MarketCalendar.schedule_from_days() Method
- Split NYSE Holiday Calendar into Two Calendars to support Date_Range_HTF()
  - NYSE.weekmask now returns "Mon Tue Wed Thur Fri" instead of "Mon Tue Wed Thur Fri Sat"
- Start, End, Periods, and Session Arguments added to Date_Range() from PR #358
- Speed enhancements from PR #358 and #372
Added mark_session() Util Function
Added MarketCalendar.date_range_htf() Method
Added MarketCalendar.schedule_from_days() Method
The only thing of note that may not be backwards compatible with every user's implementation is the following change:
Split NYSE Holiday Calendar into Two Calendars to support Date_Range_HTF()
NYSE.weekmask now returns "Mon Tue Wed Thur Fri" instead of "Mon Tue Wed Thur Fri Sat"
This was needed to make Date_Range_HTF() Work properly. In theory it should also make nyse schedule generation faster, but the difference is likely negligible. ** This doesn't effect the schedule. NYSE still produces Saturdays pre-1952, it just does so using a different implementation.
For Information on the features added see the updates to the Usage Notebook.
mark_session(): Helpers > Mark Session
MarketCalendar.date_range_htf(): Basic Usage > Exchange open valid business days: Date_Range_HTF()
MarketCalendar.schedule_from_days(): Basic Usage > Schedule_From_Days
date_range(): Helpers > date_range - (These were actually updates in PR #358)

4.5.1 (01/01/2025)
~~~~~~~~~~~~~~~~~~
- Update Chinese holidays from PR #362

4.5.0 (12/20/2024)
~~~~~~~~~~~~~~~~~~
- Speed up improvement from PR #357
- Add Jimmy Carter NYSE close PR #361

4.4.2 (06/17/2024)
~~~~~~~~~~~~~~~~~~
- Update close time on JPX to 15:30 from PR #351

4.4.1 (06/17/2024)
~~~~~~~~~~~~~~~~~~
- Added CME Grains calendar (CMEGlobexGrainsExchangeCalendar) from PR #333
- Removed the Black format check from pre-commit, was causing too many errors
- 24/7 and XTAE Calendar Fixes from PR #346
- Changes the required python to be only 3.8 or greater, but tests will only be run for 3.9+
- CME updated to include Juneteenth PR #337

4.4.0 (02/10/2024)
~~~~~~~~~~~~~~~~~~
- Verified to work on pandas 2.2.0, max version changed in pyproject.toml
- Updated minimum version of Python to 3.9
- Corrected 2024 us sifma holidays & early closes #326
- Added national holiday for BMF calendar (Black Awareness Day, Nov 20th) #321
- Added BMF calendar holiday for New Year's Eve on Sunday #318
- BSE/NSE trading holidays 2024 updated #316

4.3.3 (12/30/2023)
~~~~~~~~~~~~~~~~~~
- PR #310 to add EUREX Fixed Income calendars
- PR #311 to add good friday special closes for CME Globex

4.3.2 (12/09/2023)
~~~~~~~~~~~~~~~~~~
- Reformat all code using Black and make black a standard PR #290
- Add XNSE as a name for BSE calendar
- Update holidays for BSE # 277
- Update holidays for CN # 305
- Add IEX to list of exchanges

4.3.1 (09/06/2023)
~~~~~~~~~~~~~~~~~~
- Fixed broken build PR #292

4.3.0 (09/05/2023)
~~~~~~~~~~~~~~~~~~
- Fixed for pandas 2.0 so all tests pass PR #282
- Move exchange_calendar*.py files to pandas_market_calendar/exchange_calendars/ PR #284
- Move holidays_*.py to pandas_market_calendar/holidays/ PR #284
- Major cleanup including unused imports PR #284

4.2.1 (08/21/2023)
~~~~~~~~~~~~~~~~~~
- Fix the pyproject.toml to properly generate sdist PR #267
- Remove .travis.yml file as Travis-CI is no longer used
- Merge .coveragerc into pyproject.toml

4.2.0 (08/20/2023)
~~~~~~~~~~~~~~~~~~
- CBOE GoodFriday special close is broken, reverted back to standard GoodFriday logic PR #265
- Fixed BSE Holiday PR #248 Issue #245
- Updated TASE Holidays 2022-2025 PR #263
- King Charles III's Coronation Day holiday to LSE calendar PR #255
- Added NYSE tests for 2024 and 2025 PR #259
- Deleted setup.cfg that was only used for flake8. Will move to Black in a future release
- Moved all setuptools build workflows to pyproject.toml and deleted setup.py

4.1.4 (02/04/2023)
~~~~~~~~~~~~~~~~~~
- Updated TASE Holidays 2022-2025

4.1.3 (12/26/2022)
~~~~~~~~~~~~~~~~~~
- Added Chinese 2023 holidays

4.1.2 (12/08/2022)
~~~~~~~~~~~~~~~~~~
- Added 2023 holidays to BSE calendar

4.1.1 (10/31/2022)
~~~~~~~~~~~~~~~~~~
- Fix for bug in NYSEExchangeCalendar.valid_days

4.1.0 (10/08/2022)
~~~~~~~~~~~~~~~~~~
- Added UK and Australia holidays for Queen Elizabeth II's State Funeral

4.0.3 (10/08/2022)
~~~~~~~~~~~~~~~~~~
- Enabled tests that failed before PR #215

4.0.2 (10/08/2022)
~~~~~~~~~~~~~~~~~~
- Implemented new release management

4.0.1 (09/03/22)
~~~~~~~~~~~~~~~~~~
- Fix duplicates bug in special_dates
- Fix tz=None bug in NYSEExchangeCalendar.valid_days

4.0 (08/02/22)
~~~~~~~~~~~~~~
- Added interruptions support
- Updated MarketCalendar.open_at_time to respect interruptions
- Special times can be set with offsets
- MarketCalendar.days_at_time returns a pandas.Series
- calendar_utils.date_range supports schedules of any timezone

3.5 (06/25/22)
~~~~~~~~~~~~~~
- Updated BMF
- New CME calendar setup
- New CME calendars for equities, fixed income, ags, energies, metals, and FX

3.4 (03/05/22)
~~~~~~~~~~~~~~
- Update to work with pandas 1.4.0
- Fix boxing day for Australia
- Add SIFMA US, UK and JP calendars
- Add IEX calendar
- Add NSE calendar

3.3 (01/30/22)
~~~~~~~~~~~~~~
- `PR #166 <https://github.com/rsheftel/pandas_market_calendars/pull/166>`_ to solve the issue raised in
  `#164 <https://github.com/rsheftel/pandas_market_calendars/issues/164>`_
- Add Juneteenth to NYSE calendar
- Fixed CN holidays
- Make MarketCalendars pickleable

3.2 (10/10/21)
~~~~~~~~~~~~~~
- Major refactoring of the underlying code from `PR #150 <https://github.com/rsheftel/pandas_market_calendars/pull/150>`_
  thanks to https://github.com/Stryder-Git
- Fixed 12/24/1999 early close on NYSE

3.1 (08/29/21)
~~~~~~~~~~~~~~
- Added September 11 holidays to TSX calendar
- Made the minimum version for exchange_calendars >= 3.3 to resolve problem with newer versions of pandas

3.0 (8/17/21)
~~~~~~~~~~~~~
- Major update to the date_range() functionality. This new behavior is more complete and consistent, but changes
  behavior in some cases, so a new major version is warranted. For more discussion on the topic refer to
  `PR #142 <https://github.com/rsheftel/pandas_market_calendars/pull/142>`_ and
  `Issue #138 <https://github.com/rsheftel/pandas_market_calendars/issues/138>`_

2.1 (8/16/21)
~~~~~~~~~~~~~
- Updated to work with pandas 1.3
- Raise minimum python to 3.7
- NYSE calendar valid from 1885 to present. Includes all full day closes, early closes, and late opens. PR #141

2.0.1 (5/20/21)
~~~~~~~~~~~~~~~
- Fixed the TSE calendar for Christmas falling on a Saturday

2.0 (5/8/21)
~~~~~~~~~~~~
This version replaces the trading_calendars integration with exchange_calendars, closing out #120. `exchange_calendars <https://github.com/gerrymanoim/exchange_calendars>`_
is the fork of trading_calendars that is currently actively maintained. trading_calendars is now abandoned because
it's corporate sponsor is out of business and gone.

1.7 (5/6/21)
~~~~~~~~~~~~
This version eliminated the generic CMEExchangeCalendar. This calendar did not represent a specific market and thus
was not appropriate for any use. With the addition of the specific calendars for product types this is no longer
needed and is removed. To see the product specific calendars here: https://pandas-market-calendars.readthedocs.io/en/latest/calendars.html#futures-calendars

For the CMEEquityExchangeCalendar, this no longer is a mirror of the NYSE calendar as some of the holidays for the NYSE
are an open day with early close for CME. This calendar now has its own set of holiday assumptions. This may cause
some holidays missing until this calendar is fully tested and vetted.

1.6.2 (5/6/21)
~~~~~~~~~~~~~~
- Fix UK Holidays for #130
- Fix CME Bond calendar for Good Friday #132

1.6.1 (11/3/20)
~~~~~~~~~~~~~~~
- Add trading breaks to the trading_calendars import mirror
- Fix the CFE calendar for Good Friday #116
- Renamed XBOM to BSE to avoid conflict with trading_calendars

1.6 (9/14/20)
~~~~~~~~~~~~~
This is the first version of the merge of this project with the quantopian trading-calendars.

- Added the trading_calendars.py module that brings in all current and future calendars from the quantopian project
- All calendars from trading-calendars are now available in pandas_market_calendars

1.5 (8/30/20)
~~~~~~~~~~~~~
- Add the is_open_now() function
- Add TASE calendar from #114
- Holiday calendar is now cached to improve performance #117

1.4.2 (8/11/20)
~~~~~~~~~~~~~~~
- Fixed for changes to pandas 1.1.0

1.4.1 (7/22/20)
~~~~~~~~~~~~~~~
- Added CME_Bond calendar for bond and interest rate futures
- Added futures specific items to the documentations along with examples with breaks

1.4 (7/11/20)
~~~~~~~~~~~~~
- Add the concept of a break during the trading day. For example this can accommodate Asian markets that have a lunch
  break, or futures markets that are open 24 hours with a break in the day for trade processing.
- Added product specific contract calendars for CME futures exchange. First calendars are the CME Agricultural and
  CME Equity calendars
- Add ability to set time zone on schedule() function #42
- Add the Bombay exchange (XBOM) from #96
- Fixed Christmas holidays in SIX #100

1.3 (4/23/20)
~~~~~~~~~~~~~
- Fixes to support Pandas v1.0
- Remove support for Python 3.4 based on underlying packages removing support for v3.4
- Added ASXExchangeCalendar from PR #85
- Fixes to UK holidays in #84

1.2 (10/22/19)
~~~~~~~~~~~~~~
- Support calendars with valid business days on the weekend (PR #75)
- Fixed SSE 2019 labour's day holidays (PR #74)
- Better JPX calendar support for the time period 1949-2099 (PR #72)
- Reformat Japan's Ascension days, removed duplicate days (PR #68)
- Added German national holidays (PR #77)

1.1 (5/3/19)
~~~~~~~~~~~~
- add JPX Ascension Day holidays for 2019 from PR #64

1.0 (3/26/19)
~~~~~~~~~~~~~
- Official move to Python3 only support
- Version moved to 1.0 as the package has been around and stable long enough to warrant a 1.0

0.22 (3/25/19)
~~~~~~~~~~~~~~
- Added Shanghai Stock Exchange (SSE) calendar from PR #58
- Added HKEX calendar from PR #61
- Fixed tests for pandas v0.24 and higher

0.21 (12/2/18)
~~~~~~~~~~~~~~
- Added Oslo Stock Exchange (OSE) calendar
- Added GW Bush Holiday to NYSE calendar from PR #53 and #54

0.20 (7/2/18)
~~~~~~~~~~~~~~
- Improvements in the internals for how calendars are registered and aliased thanks for PR #45

0.19 (7/2/18)
~~~~~~~~~~~~~~
- schedule() method no longer raises exception if there are no valid trading days between start_date and end_date,
  will now return an empty DataFrame

0.18 (6/8/18)
~~~~~~~~~~~~~~
- Changed NYSE holiday calendar to start 1/1/1900 (was previously 1/1/1970).
- Fixed an error that schedule() method would fail if the end date was prior to 1993

0.17 (5/24/18)
~~~~~~~~~~~~~~
- Added SIX (Swiss Exchange) calendar, Pull Request #36

0.16 (5/12/18)
~~~~~~~~~~~~~~
- Fixed the equinox for Japanese calendar, Pull Request #33
- Fixed Victoria Day for TSX, issue #34

0.15 (2/23/18)
~~~~~~~~~~~~~~
- Removed toolz as a required package and removed from the one test that required it
- Added daily closes on NYSE back to 1928 from PR #30 thanks to @pldrouin

0.14 (1/7/18)
~~~~~~~~~~~~~
- Made default open and close times time-zone aware

0.13 (1/5/18)
~~~~~~~~~~~~~
- Corrected JPX calendar for issue #22

0.12 (12/10/17)
~~~~~~~~~~~~~~~
- Added new JPX calendar thanks to gabalese from PR #21

0.11 (10/30/17)
~~~~~~~~~~~~~~~
- Corrected the NYSE calendar for Independence Day on Thursday post 2013 to fix #20
- Added new convert_freq() function to convert a date_range to a lower frequency to fix #19

0.10 (9/12/17)
~~~~~~~~~~~~~~
- Added open_time_default and close_time_default as abstract property methods to fix #17

0.9 (9/12/17)
~~~~~~~~~~~~~
- Fix #12 to Eurex calendar

0.8 (8/24/17)
~~~~~~~~~~~~~
- Fix #10 to make merge_schedules work properly for more than 2 markets

0.7 (5/30/17)
~~~~~~~~~~~~~
- Fix a couple deprecated imports

0.6 (3/31/17)
~~~~~~~~~~~~~
- Added coveralls.io test coverage

0.5 (3/27/17)
~~~~~~~~~~~~~
- Added Python2.7 support

0.4
~~~
- Fixed bug #5

0.3
~~~
- Added Eurex calendar

0.2
~~~
- Fix to allow start_date and end_date to be the same in schedule()

0.1
~~~
- Initial version
