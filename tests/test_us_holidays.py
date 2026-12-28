from itertools import chain

import pandas as pd
from pandas.tseries.holiday import Holiday
from pandas.tseries.offsets import CustomBusinessDay

from pandas_market_calendars.holidays import us


def test_battle_of_gettysburg_dates():
    expected = pd.date_range("1863-07-01", "1863-07-03", tz="UTC")

    pd.testing.assert_index_equal(us.BattleOfGettysburg, expected)

    # Works as adhoc holiday input to CustomBusinessDay directly and when chained
    bday = CustomBusinessDay(holidays=us.BattleOfGettysburg)
    valid_days = pd.date_range("1863-06-29", "1863-07-07", freq=bday, normalize=True, tz="UTC")
    expected_valid = pd.DatetimeIndex(
        ["1863-06-29", "1863-06-30", "1863-07-06", "1863-07-07"],
        tz="UTC",
    )
    pd.testing.assert_index_equal(valid_days, expected_valid, check_freq=False)

    chained_bday = CustomBusinessDay(holidays=list(chain(us.BattleOfGettysburg, us.August45VictoryOverJapan)))
    chained_valid = pd.date_range("1863-06-29", "1863-07-07", freq=chained_bday, normalize=True, tz="UTC")
    pd.testing.assert_index_equal(chained_valid, expected_valid, check_freq=False)


def test_all_us_holiday_rules_evaluate():
    holiday_rules = [
        (name, value) for name, value in vars(us).items() if not name.startswith("_") and isinstance(value, Holiday)
    ]

    assert holiday_rules
    for name, rule in holiday_rules:
        dates = rule.dates("1848-01-01", "2030-12-31")
        assert isinstance(dates, pd.DatetimeIndex), f"{name} did not return a DatetimeIndex"
        assert len(dates) > 0, f"{name} produced no dates"
