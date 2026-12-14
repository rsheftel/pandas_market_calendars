# Use pre-2012 HKEX trading hours

1. Reproduce: `HKEX` applies today's hours (09:30-12:00, 13:00-16:00) to every session, although the exchange changed them on 2011-03-07 and 2012-03-05. Complete.
2. Date `regular_market_times` in `hkex.py` the way `nyse.py` and `jpx.py` do: until 2011-03-04 open 10:00 with a 12:30-14:30 break; from 2011-03-07 open 09:30 with a 12:00-13:30 break; from 2012-03-05 a 12:00-13:00 break. Close stays 16:00. Fix the "12:00 AM" docstring typo. Complete.
3. Add `test_pre_2012_trading_hours` to `tests/test_hkex_calendar.py`. Complete.
4. Run the HKEX and full test suites, ruff format and check. Complete.

Result: sessions follow the HKEX news release of 3 March 2011. Pre-2011 Christmas Eve and New Year's Eve half days are left for a follow-up.
