# Apply ASX regular holidays before 2011

1. Reproduce: `ASX` reports Christmas 2008 and Good Friday 2009/2010 as sessions because `regular_holidays` starts at 2011-01-01. Complete.
2. Move the `start_date` cutoff of `ASXExchangeCalendar.regular_holidays` back to 1994-01-01 (Australia Day has been fixed on 26 January nationally since 1994; earlier years used other observance rules), and add the two remaining ASX closes to `UniqueCloses`. Complete.
3. Add `test_pre_2011_holidays` to `tests/test_asx_calendar.py`. Complete.
4. Compare 1994-2010 against exchange_calendars XASX; run the ASX and full test suites, ruff format and check. Complete.

Result: 1994-2010 now matches exchange_calendars XASX once 1999-12-31 (Y2K) and 2010-04-26 (ANZAC Day) are added as ASX-sourced one-off closes.
