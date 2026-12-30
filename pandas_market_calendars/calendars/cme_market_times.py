from datetime import time


# CME extended the equity index session in 2012 and moved the close
# 15 minutes earlier in 2015. Both changes took effect by trade date.
# https://www.cmegroup.com/rulebook/files/ser-6465_Equity_Index_Futures_Options_on_Equity_Index_Futures_20121114.pdf
# https://www.cmegroup.com/tools-information/lookups/advisories/electronic-trading/20150817.html
CME_EQUITY_MODERN_HOURS_START = "2012-11-19"
EQUITY_CLOSE_TIMES_FROM_2012 = (
    (CME_EQUITY_MODERN_HOURS_START, time(16, 15)),
    ("2015-09-21", time(16)),
)


GRAINS_AND_OILSEEDS_MARKET_TIMES = {
    "market_open": ((None, time(19), -1),),  # offset by -1 day
    "market_close": ((None, time(13, 20)),),
    "break_start": ((None, time(7, 45)),),
    "break_end": ((None, time(8, 30)),),
}
