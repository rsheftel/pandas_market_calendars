# Add the BMF 2014-06-12 World Cup closure

1. Reproduce: `BMF` lists 2014-06-12 as a full session although BM&FBovespa had no equities or derivatives trading that day (Sao Paulo municipal holiday for the World Cup opener). Complete.
2. Add `CopaDoMundo2014` to the BMF `adhoc_holidays`, with the source in a comment. Complete.
3. Add `test_2014_world_cup_opening_day` to `tests/test_bmf_calendar.py`. Complete.
4. Compare 2014 against exchange_calendars BVMF; run the BMF and full test suites, ruff format and check. Complete.

Result: BMF has no session on 2014-06-12. The shortened sessions on 17 and 23 June are left out, since they differ by market segment.
