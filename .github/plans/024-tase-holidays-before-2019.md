# Add the TASE holidays from 2005 to 2018

1. Reproduce: `TASE` has no holidays before 2019, so Yom Kippur 2018 is a session. Complete.
2. Add the 210 closed days of exchange_calendars' `XTAE` to `TASEClosedDay` in `tase.py`, after checking each one against the Hebrew calendar. Complete.
3. Add the election days that have a source: 2013-01-22, 2015-03-17 and 2018-10-30. Complete.
4. Add `test_tase_holidays_before_2019` to `tests/test_tase_calendar.py`. Complete.
5. Run the TASE and full test suites, ruff format and check. Complete.

Result: from 2005 to 2018, `TASE` has the same closed days as `XTAE`, plus the three election days. The early closes on the interim days before 2019 are left for a follow-up.
