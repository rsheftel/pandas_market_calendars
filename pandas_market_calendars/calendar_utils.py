"""
Utilities to use with market_calendars
"""

import itertools
import warnings
from collections.abc import Iterable
from math import ceil, floor
from re import finditer, split
from typing import TYPE_CHECKING, Any, Literal, cast

import numpy as np
import pandas as pd


if TYPE_CHECKING:
    from pandas.tseries.holiday import AbstractHolidayCalendar, Holiday
    from pandas.tseries.offsets import CustomBusinessDay

DEFAULT_LABEL_MAP = {
    "pre": "pre",
    "rth_pre_break": "rth",
    "rth": "rth",
    "break": "break",
    "rth_post_break": "rth",
    "post": "post",
    "closed": "closed",
}

DateRangeInput = str | pd.Timestamp | int | float
SessionPair = tuple[str, str]


def mark_session(
    schedule: pd.DataFrame,
    timestamps: pd.DatetimeIndex,
    label_map: dict[str, Any] | None = None,
    *,
    closed: Literal["left", "right"] = "right",
) -> pd.Series:
    """
    Return a Series that denotes the trading session of each timestamp in a DatetimeIndex.
    The returned Series's Index is the provided Datetime Index, the Series's values
    are the timestamps' corresponding session.

    PARAMETERS:

    :param schedule: The market schedule to check the timestamps against. This Schedule must include
        all of the trading days that are in the provided DatetimeIndex of timestamps.
        Note: The columns need to be sorted into ascending order, if not, then an error will be
        raised saying the bins must be in ascending order.

    :param timestamps: A DatetimeIndex of Timestamps to check. Must be sorted in ascending order.

    :param label_map: Optional mapping of Dict[str, Any] to change the values returned in the
        series. The keys of the given mapping should match the keys of the default dict, but the
        values can be anything. A subset of mappings may also be provided, e.g. {'closed':-1} will
        only change the label of the 'closed' session. All others will remain the default label.

        >>> Default Mapping == {
            "pre": "pre",
            "rth_pre_break": "rth",     # When the Schedule has a break
            "rth": "rth",               # When the Schedule doesn't have a break
            "break": "break",           # When the Schedule has a break
            "rth_post_break": "rth",    # When the Schedule has a break
            "post": "post",
            "closed": "closed",
        }

    :param closed: Which side of each interval should be closed (inclusive)
        left: == [start, end)
        right: == (start, end]
    """
    if label_map is None:
        label_map = {}

    # ---- ---- ---- Determine which columns need to be dropped ---- ---- ----
    session_labels = ["closed"]
    columns = set(schedule.columns)
    needed_cols = set()

    def _extend_statement(session: str, parts: set[str]) -> None:
        if parts.issubset(columns):
            needed_cols.update(parts)
            session_labels.append(session)

    _extend_statement("pre", {"pre", "market_open"})
    if {"break_start", "break_end"}.issubset(columns):
        _extend_statement("rth_pre_break", {"market_open", "break_start"})
        _extend_statement("break", {"break_start", "break_end"})
        _extend_statement("rth_post_break", {"break_end", "market_close"})
    else:
        _extend_statement("rth", {"market_open", "market_close"})
    _extend_statement("post", {"market_close", "post"})

    # ---- ---- ---- Error Check ---- ---- ----
    if len(extra_cols := columns - needed_cols) > 0:
        schedule = schedule.drop(columns=[*extra_cols])
        warnings.warn(
            f"Attempting to mark trading sessions and the schedule ({columns = }) contains the "
            f"extra columns: {extra_cols}. Returned sessions may not be labeled as desired."
        )

    start = timestamps[0]
    end = timestamps[-1]
    # The schedule index holds local dates. Midnight may be missing or ambiguous in the timezone.
    start_date = start.tz_localize(None).normalize()
    end_date = end.tz_localize(None).normalize()
    first_open = schedule.iloc[0, 0]
    if start < first_open:
        raise ValueError(f"Insufficient Schedule. Needed Start-Time: {start_date}. Schedule starts at: {first_open}")
    if end > schedule.iloc[-1, -1]:
        raise ValueError(
            f"Insufficient Schedule. Needed End-Time: {end_date}. Schedule ends at: {schedule.iloc[-1, -1]}"
        )

    lte_end = schedule.index <= end_date
    gte_start = schedule.index >= start_date

    # Shift both by 1 to keep an extra row on either end if available. Needed in some edge cases.
    gte_start = np.append(gte_start, True)[1:]  # Shifts gte_start by one to the left.
    lte_end = np.insert(lte_end, 0, True)[:-1]  # Shifts lte_end by one to the right.

    # Trim the schedule to match the timeframe covered by the given timeseries
    schedule = schedule[gte_start & lte_end]

    backfilled_map = DEFAULT_LABEL_MAP | label_map
    mapped_labels = [backfilled_map[label] for label in session_labels]
    labels = pd.Series([mapped_labels]).repeat(len(schedule)).explode()
    labels = pd.concat([labels, pd.Series([backfilled_map["closed"]])])

    # Append on additional Edge-Case Bins so result doesn't include NaNs
    bins = schedule.to_numpy().flatten()
    # Pad before the untrimmed schedule so the first timestamp is covered without localizing midnight.
    bins = np.insert(bins, 0, first_open - pd.Timedelta("1D"))
    bins = np.append(bins, bins[-1] + pd.Timedelta("1D"))

    bins, _ind, _counts = np.unique(bins, return_index=True, return_counts=True)

    if len(bins) - 1 != len(labels):
        # np.Unique Dropped some bins, need to drop the associated labels
        label_inds = (_ind + _counts - 1)[:-1]
        labels = labels.iloc[label_inds]

    return pd.Series(
        pd.cut(timestamps, bins, closed != "left", labels=labels, ordered=False),
        index=timestamps,
    )


_MERGE_TZ_COLUMNS = ("market_open", "market_close", "break_start", "break_end")


def _normalize_schedule_timezones(schedules: list[pd.DataFrame]) -> list[pd.DataFrame]:
    """
    Convert timezone-aware schedule time columns to UTC when inputs do not share a single timezone.

    :param schedules: Non-empty list of market schedule DataFrames.
    :return: Original schedules if all timezone-aware time columns share one timezone,
        otherwise copies with those columns converted to UTC.
    """
    tz_dtypes: list[pd.DatetimeTZDtype] = []
    for schedule in schedules:
        for col in _MERGE_TZ_COLUMNS:
            if col in schedule.columns and isinstance(schedule[col].dtype, pd.DatetimeTZDtype):
                tz_dtypes.append(pd.DatetimeTZDtype(tz=schedule[col].dtype.tz))

    if len(tz_dtypes) <= 1 or all(dtype == tz_dtypes[0] for dtype in tz_dtypes[1:]):
        return schedules

    normalized: list[pd.DataFrame] = []
    for schedule in schedules:
        updates = {
            col: schedule[col].dt.tz_convert("UTC")
            for col in _MERGE_TZ_COLUMNS
            if col in schedule.columns and isinstance(schedule[col].dtype, pd.DatetimeTZDtype)
        }
        normalized.append(schedule.assign(**updates) if updates else schedule)
    return normalized


def merge_schedules(schedules: list[pd.DataFrame], how: Literal["outer", "inner"] = "outer") -> pd.DataFrame:
    """
    Given a list of schedules will return a merged schedule. The merge method (how) will either return the superset
    of any datetime when any schedule is open (outer) or only the datetime where all markets are open (inner)

    CAVEATS:
        * This does not work for schedules with breaks, the break information will be lost.
        * Only "market_open" and "market_close" are considered, other market times are not yet supported.
        * When input schedules do not share the same timezone, time columns are normalized to UTC.

    :param schedules: list of schedules
    :param how: outer or inner
    :return: schedule DataFrame
    :raises ValueError: if schedules is empty or how is not "inner" or "outer"
    """
    if not schedules:
        raise ValueError("schedules must not be empty")

    all_cols = [x.columns for x in schedules]
    all_cols = list(itertools.chain(*all_cols))
    if ("break_start" in all_cols) or ("break_end" in all_cols):
        warnings.warn("Merge schedules will drop the break_start and break_end from result.")

    schedules = _normalize_schedule_timezones(schedules)

    result = schedules[0]
    for schedule in schedules[1:]:
        result = result.merge(schedule, how=how, right_index=True, left_index=True)
        if how == "outer":
            result["market_open"] = result[["market_open_x", "market_open_y"]].min(axis=1)
            result["market_close"] = result[["market_close_x", "market_close_y"]].max(axis=1)
        elif how == "inner":
            result["market_open"] = result[["market_open_x", "market_open_y"]].max(axis=1)
            result["market_close"] = result[["market_close_x", "market_close_y"]].min(axis=1)
            result = result[result["market_open"] < result["market_close"]]
        else:
            raise ValueError('how argument must be "inner" or "outer"')
        result = result[["market_open", "market_close"]]
    return result


def is_single_observance(holiday: "Holiday") -> pd.Timestamp | None:
    "Returns the Date of the Holiday if it is only observed once, None otherwise."
    return holiday.start_date if holiday.start_date == holiday.end_date else None


def all_single_observance_rules(calendar: "AbstractHolidayCalendar") -> list[pd.Timestamp] | None:
    "Returns a list of timestamps if the Calendar's Rules are all single observance holidays, None Otherwise"
    observances = [is_single_observance(rule) for rule in calendar.rules]
    if all(observances):
        return cast(list[pd.Timestamp], observances)
    return None


def convert_freq(index: pd.DatetimeIndex, frequency: str) -> "pd.Index[Any]":
    """
    Converts a DateTimeIndex to a new lower frequency

    :param index: DateTimeIndex
    :param frequency: frequency string
    :return: DateTimeIndex
    """
    return pd.DataFrame(index=index).asfreq(frequency).index


SESSIONS = Literal[
    "pre",
    "post",
    "RTH",
    "pre_break",
    "post_break",
    "ETH",
    "break",
    "closed",
    "closed_masked",
]
MKT_TIMES = Literal["pre", "post", "market_open", "market_close", "break_start", "break_end"]


# region ---- ---- ---- Date Range Warning Types ---- ---- ----
class DateRangeWarning(UserWarning):
    "Super Class to all Date_range Warning Types"


class OverlappingSessionWarning(DateRangeWarning):
    """
    Warning thrown when date_range is called with a timedelta that is larger than the
    gap between two sessions leading to them overlapping.
    This is only an issue when closed='right'/'both'/None and force_close=None

    For Example, the following raises a warning because the 10:00 Timestamp that is from the 'pre'
    session comes after the start of the 9:30 'RTH' session, but belongs to the 'pre' session
        >>> date_range(NYSE, "2h", "right", None, {"pre", "RTH"}, merge_adjacent=False)
        >>> ['2020-01-02 06:00:00', '2020-01-02 08:00:00',
             '2020-01-02 10:00:00', '2020-01-02 11:30:00',
             '2020-01-02 13:30:00', '2020-01-02 15:30:00',
             '2020-01-02 17:30:00'],
    This is particularly convoluted when close='both'/None
        >>> date_range(NYSE, "2h", "both", None, {"pre", "RTH"}, merge_adjacent=False)
        >>> ['2020-01-02 04:00:00' (pre), '2020-01-02 06:00:00' (pre),
             '2020-01-02 08:00:00' (pre), '2020-01-02 09:30:00' (rth),
             '2020-01-02 10:00:00' (pre), '2020-01-02 11:30:00' (rth),
             '2020-01-02 13:30:00' (rth), '2020-01-02 15:30:00' (rth),
             '2020-01-02 17:30:00' (rth)],
    """


class DisappearingSessionWarning(DateRangeWarning):
    """
    Warning thrown when date_range is called with a timedelta that is larger than an entire session
    resulting in the session disappearing from the DatetimeIndex.

    Only an issue when closed='right' and force_close = False
    """


class MissingSessionWarning(DateRangeWarning):
    """
    Warning thrown when a date_range() call is made with a requested session,
    but lacks the necessary columns. When this warning is ignored the returned
    datetimeindex will simply lack the relevant sessions

    e.g. 'pre' Session requested and schedule lacks 'pre' and/or 'market_open' column
    """


class InsufficientScheduleWarning(DateRangeWarning):
    """
    Warning thrown when a date_range() call is made with a requested number of periods,
    or start-date / end-date that exceed what was provided in the given schedule.

    If a Schedule has an insufficient start and end date then this warning is thrown twice.

    If this warning is thrown when date_range is called with a number of desired periods, then
    the desired start/end date is an approximate value. This 'approximation' is biased to
    overestimate the needed start/end time by about 1 week. This is done to limit the edge
    cases where this warning could get thrown multiple times in a row.
    """


def filter_date_range_warnings(
    action: Literal["error", "ignore", "always", "default", "once"],
    source: Iterable[type[DateRangeWarning]] | type[DateRangeWarning] = DateRangeWarning,
) -> None:
    """
    Adjust the behavior of the date_range() warnings to the desired action.

    :param action: - The desired change to the warning behavior
        'error': Escalate Warnings into Errors
        'ignore': Silence Warning Messages
        'once': Only display a message of the given category once
        'default': Reset the behavior of the given warning category
        'always': Always show the Warning of a given category

    :param source: - The Category/Categories to apply the action to. Can be a single Warning or a list of warnings
        default: DateRangeWarning (All Warnings)
        Warning Types: MissingSessionWarning, OverlappingSessionWarning,
            DisappearingSessionWarning, InsufficientScheduleWarning
    """
    if not isinstance(source, Iterable):
        warnings.filterwarnings(action, category=source)
        return

    for src in source:
        warnings.filterwarnings(action, category=src)


def parse_missing_session_warning(
    err: MissingSessionWarning,
) -> tuple[set[str], set[str]]:
    """
    Parses a Missing Session Warning's Error Message.
    :returns Tuple[set[str], set[str]]:
        Set #1: The Missing Sessions
        Set #2: The Missing Schedule Columns
    """
    splits = split(r"[{|}]", err.args[0].replace("'", ""))
    return (set(splits[1].split(", ")), set(splits[3].split(", ")))


def parse_insufficient_schedule_warning(
    err: InsufficientScheduleWarning,
) -> tuple[bool, pd.Timestamp, pd.Timestamp]:
    """
    Parses the information from an Insufficient Schedule Warning.
    :returns Tuple[bool, pd.Timestamp, pd.Timestamp]:
        bool: True == Range is missing from the start, False == Range missing from the end
        Timestamp 1: Start of missing range
        Timestamp 2: End of the missing range.
        Note: The Timestamps are always ordered (t1 <= t2) and do not overlap with the original schedule.
        If a supplemental schedule is generated it can be concatenated on without any overlapping indices.
        data
    """
    matcher = finditer(r"\d{4}-\d{2}-\d{2}", err.args[0])
    b = "Start-Time" in err.args[0]
    t1 = pd.Timestamp(next(matcher).group())
    t2 = pd.Timestamp(next(matcher).group())

    if b:
        t2 -= pd.Timedelta("1D")
    else:
        t2 += pd.Timedelta("1D")

    return (b, t1, t2) if t1 <= t2 else (b, t2, t1)


# endregion


def date_range(
    schedule: pd.DataFrame,
    frequency: str | pd.Timedelta | int | float,
    closed: Literal["left", "right", "both"] | None = "right",
    force_close: bool | None = True,
    session: SESSIONS | Iterable[SESSIONS] | None = None,
    merge_adjacent: bool = True,
    start: str | pd.Timestamp | int | float | None = None,
    end: str | pd.Timestamp | int | float | None = None,
    periods: int | None = None,
) -> pd.DatetimeIndex:
    """
    Interpolates a Market's Schedule at the desired frequency and returns the result as a DatetimeIndex.
    This function is only valid for periods less than 1 Day, for longer periods use date_range_htf().

    Note: The slowest part of this function is by far generating the necessary schedule (which in
    turn is limited by pandas' date_range() function). If speed is a concern, store and update the
    schedule as needed instead of generating it every time.

    WARNINGS SYSTEM:
        *There are multiple edge-case warnings that are thrown by this function. See the Docstrings
        of each warning for more info. (DateRangeWarning, InsufficientScheduleWarning,
        MissingSessionWarning, OverlappingSessionWarning, DisappearingSessionWarning)

        *The thrown warnings can be ignored or escalated into catchable errors by using the
        filter_date_range_warnings() function.

        parse_missing_session_warning() & parse_insufficient_schedule_warning() exist to easily
        process the warnings those warnings if they are escalated into errors.

    PARAMETERS:

    :param schedule: Schedule of a calendar which includes all the columns necessary
        for the desired sessions.

    :param frequency: String, Int/float (seconds) or pd.Timedelta that represents the desired
        interval of the date_range. Intervals larger than 1D are not supported.

    :param closed: the way the intervals are labeled
        'right': use the end of the interval
        'left': use the start of the interval
        None / 'both': use the end of the interval but include the start of the first interval

    :param force_close: How the last value of a trading session is handled
        True: guarantee that the close of the trading session is the last value
        False: guarantee that there is no value greater than the close of the trading session
        None: leave the last value as it is calculated based on the closed parameter

    :param session: A str representing a single session or an Iterable of the following Sessions.
        RTH: The Default Option. This is [Market_open, Market_close], if the schedule includes a
            break then the break is excluded from the returned datetime index.
        ETH: [pre, market_open] & [market_close, post]
        pre: [pre, market_open]
        post: [market_close, post]
        break: [break_start, break_end]
        pre_break: [market_open, break_start]
        post_break: [break_end, market_close]
        closed: [market_close, market_open (of the next day)] If ETH market times are given then
            this will be [post, pre (of the next day)] instead. The last session will end at
            Midnight of the timezone the schedule is given in.
        closed_masked: Same as closed, but Weekends & Holidays are ignored. Instead, the Datetime
            index stops at Midnight on the trading day before the break and resumes at midnight
            prior to the next trading day. **Note: This is Midnight of the Timezone the schedule is
            given in, not Midnight of the exchange's tz since the exchange's tz is not known.

    :param merge_adjacent: Bool representing if adjacent sessions should be merged into a single session.
        For Example, NYSE w/ session={'RTH', 'ETH'}, frequency=2h, closed=left, force_close=False
        merge_adjacent == True => [pre, post]
            >>> ['2020-01-02 04:00:00', '2020-01-02 06:00:00',
                 '2020-01-02 08:00:00', '2020-01-02 10:00:00',
                 '2020-01-02 12:00:00', '2020-01-02 14:00:00',
                 '2020-01-02 16:00:00', '2020-01-02 18:00:00']
        merge_adjacent == False => [pre, market_open] & [market_open, market_close] & [market_close, post]
            >>> ['2020-01-02 04:00:00', '2020-01-02 06:00:00',
                 '2020-01-02 08:00:00', '2020-01-02 09:30:00',
                 '2020-01-02 11:30:00', '2020-01-02 13:30:00',
                 '2020-01-02 15:30:00', '2020-01-02 16:00:00',
                 '2020-01-02 18:00:00']
        merge_adjacent=False re-aligns the timestamps to the session, but this results in
        the difference between timestamps not always equaling the desired frequency.

    :param start: Optional [String, Int/float (POSIX seconds) or pd.Timestamp] of the desired start time.
        :If left as None then the start-time of the the Schedule is used.
        :Timezone-naive strings and timestamps use the first schedule column's timezone.
        Numeric POSIX seconds are absolute UTC instants.
        :Start can be a Day and Time, but the returned index will still be aligned to the underlying
        schedule. e.g. Session = [9:30am, 12pm], frequency=7min, start=9:45am. Underlying session
         = [9:30, 9:37, 9:44, 9:51, ...] => returned DatetimeIndex = [9:51, ...]

    :param end: Optional [String, Int/float (POSIX seconds) or pd.Timestamp] of the desired end time.
        :If left as None then the end-time of the the Schedule is used.
        :Timezone-naive strings and timestamps use the first schedule column's timezone.
        Numeric POSIX seconds are absolute UTC instants.
        **Note: The time given is an absolute value. i.e. end="2020-01-01" == "2020-01-01 00:00"
        returning times prior to Midnight of "2019-12-31", not to the EOD of "2020-01-01"

    :param periods: Optional Integer number of periods to return. If a Period count, Start time,
        and End time are given the period count is ignored.
        None: Period count is ignored. Returned index is all periods in [Start, End]
        Int: # of periods to return. By default, this is the first N periods following the start.
            If an end time is given then this is the N periods prior to the End Time (inclusive).
        CAVEAT: When Force_close == False & closed == 'right'/'both' the number of periods returned
            may be less than the parameter given.

    :return: pd.DatetimeIndex of datetime64[ns, TZ-Aware]
    """
    # ---- ---- Error Check Inputs ---- ----
    if closed not in ("left", "right", "both", None):
        raise ValueError("closed must be 'left', 'right', 'both' or None.")
    if force_close not in (True, False, None):
        raise ValueError("force_close must be True, False or None.")
    if merge_adjacent not in (True, False):
        raise ValueError("merge_adjacent must be True or False")

    if session is None:
        session = {"RTH"}

    # ---- ---- Standardize Frequency Param ---- ----
    if isinstance(frequency, (int, float)):
        frequency = int(frequency * 1_000_000_000)
    try:
        frequency = pd.Timedelta(frequency)
    except ValueError as e:
        raise ValueError(f"Market Calendar Date_range Timeframe Error: {e}") from e
    if frequency <= pd.Timedelta("0s"):
        raise ValueError("Market Calendar Date_Range Frequency must be Positive.")
    if frequency > pd.Timedelta("1D"):
        raise ValueError("Market Calendar Date_Range Frequency Cannot Be longer than '1D'.")

    session_list, mask = _make_session_list(set(schedule.columns), session, merge_adjacent)
    if len(session_list) == 0:
        return pd.DatetimeIndex([], dtype="datetime64[ns, UTC]")

    dtype = schedule[session_list[0][0]].dtype
    if schedule.empty:
        # Weekend-only schedules have untyped columns. Empty slices retain their original timezone.
        return pd.DatetimeIndex([], dtype=dtype if isinstance(dtype, pd.DatetimeTZDtype) else "datetime64[ns, UTC]")

    session_times = _reconfigure_schedule(schedule, session_list, mask)
    # Trim off all 0 length sessions
    session_times = session_times[session_times.start.ne(session_times.end)]
    _error_check_sessions(session_times, frequency, closed, force_close)

    tz = schedule[session_list[0][0]].dt.tz  # copy tz info from schedule
    start, end, periods = _standardize_times(schedule, start, end, periods, tz)

    time_series = _calc_time_series(session_times, frequency, closed, force_close, start, end, periods)
    time_series.name = None

    return pd.DatetimeIndex(time_series, tz=tz, dtype=dtype)


# region ------------------ Date Range LTF Subroutines ------------------


def _make_session_list(
    columns: set[str], sessions: str | Iterable[str], merge_adjacent: bool
) -> tuple[list[SessionPair], bool]:
    "Create a list of (Session Start, Session End) Tuples"
    session_times = []
    missing_cols = set()
    missing_sess = set()
    sessions = {sessions} if isinstance(sessions, str) else set(sessions)

    if len(extras := sessions.difference(set(SESSIONS.__args__))) > 0:
        raise ValueError(f"Unknown Date_Range Market Session: {extras}")

    if "ETH" in sessions:  # Standardize ETH to 'pre' and 'post'
        sessions = sessions - {"ETH"} | {"pre", "post"}
    if "closed_masked" in sessions:  # closed_masked == 'closed' for this step
        sessions |= {"closed"}
    if "pre" in columns:  # Add wrap-around sessions
        columns |= {"pre_wrap"}
    if "market_open" in columns:
        columns |= {"market_open_wrap"}

    def _extend_statement(session: str, parts: SessionPair) -> None:
        if session not in sessions:
            return
        if columns.issuperset(parts):
            session_times.extend(parts)
        else:
            missing_sess.update({session})
            missing_cols.update(set(parts) - columns)

    # Append session_start, session_end for each desired session *in session order*
    _extend_statement("pre", ("pre", "market_open"))
    if {"break_start", "break_end"}.issubset(columns):
        # If the schedule has breaks then sub-divide RTH into pre & post break sessions
        if "RTH" in sessions:
            sessions = sessions - {"RTH"} | {"pre_break", "post_break"}
        _extend_statement("pre_break", ("market_open", "break_start"))
        _extend_statement("break", ("break_start", "break_end"))
        _extend_statement("post_break", ("break_end", "market_close"))
    else:
        _extend_statement("RTH", ("market_open", "market_close"))
    _extend_statement("post", ("market_close", "post"))

    # Closed can mean [close, open], [close, pre], [pre, post], or [post, open] Adjust accordingly
    s_start = "post" if "post" in columns else "market_close"
    s_end = "pre_wrap" if "pre" in columns else "market_open_wrap"
    _extend_statement("closed", (s_start, s_end))

    if len(missing_sess) > 0:
        warnings.warn(
            f"Requested Sessions: {missing_sess}, but schedule is missing columns: {missing_cols}."
            "\nResulting DatetimeIndex will lack those sessions. ",
            category=MissingSessionWarning,
        )

    if merge_adjacent:
        drop_set = set()
        for i in range(1, len(session_times) - 1, 2):
            if session_times[i] == session_times[i + 1]:
                drop_set |= {session_times[i]}

        # Guaranteed to drop in pairs => no check needed before zipping
        session_times = [t for t in session_times if t not in drop_set]

    # Zip the flat list into a list of pairs
    session_pairs = list(zip(*(iter(session_times),) * 2, strict=True))

    return session_pairs, "closed_masked" in sessions


def _standardize_times(
    schedule: pd.DataFrame, start: DateRangeInput | None, end: DateRangeInput | None, periods: int | None, tz: Any
) -> tuple[pd.Timestamp | None, pd.Timestamp | None, int | None]:
    "Standardize start and end into a timestamp of the relevant timezone"

    def as_timestamp(bound: DateRangeInput) -> pd.Timestamp:
        if isinstance(bound, (int, float)):
            # POSIX timestamps measure elapsed seconds from the UTC epoch.
            return pd.Timestamp(bound, unit="s", tz="UTC").tz_convert(tz)
        timestamp = pd.Timestamp(bound)
        return timestamp.tz_localize(tz) if timestamp.tz is None else timestamp

    if start is not None and end is not None and periods is not None:
        periods = None  # Ignore Periods if all 3 params are given.

    if start is not None:
        try:
            start = as_timestamp(start)
        except ValueError as e:
            raise ValueError(f"Invalid Time ({start = }) given to date_range()") from e

        if start < schedule.index[0].tz_localize(tz):
            warnings.warn(
                f"Insufficient Schedule. Requested Start-Time: {start.normalize().tz_localize(None)}. "
                f"Schedule starts at: {schedule.index[0].normalize().tz_localize(None)}",
                category=InsufficientScheduleWarning,
            )

    if end is not None:
        try:
            end = as_timestamp(end)
        except ValueError as e:
            raise ValueError(f"Invalid Time ({end = }) given to date_range()") from e

        if end > schedule.index[-1].tz_localize(tz) + pd.Timedelta("1D"):
            # Checking against the day and not the specific session since so requesting a time
            # after the last session's close but before the next day doesn't throw a warning.
            requested_end = end.normalize().tz_localize(None) - pd.Timedelta("1D")
            warnings.warn(
                f"Insufficient Schedule. Requested End-Time: {requested_end}. "
                f"Schedule ends at: {schedule.index[-1].normalize().tz_localize(None)}",
                category=InsufficientScheduleWarning,
            )

    if start is not None and end is not None and start > end:
        raise ValueError(f"Date_range() given a start-date that occurs after the given end-date. {start = }, {end = }")

    return start, end, periods


def _local_midnight(days: pd.Series, tz: Any) -> pd.Series:
    # Pick the first occurrence of a repeated midnight.
    midnight = days.dt.tz_localize(tz, ambiguous=True, nonexistent="NaT")
    if midnight.hasnans:
        # When the clock skips midnight, advance from the last second before the jump.
        # Pandas shift_forward can round to the next hour even for a 15-minute change.
        second = pd.Timedelta(seconds=1)
        before = (days[midnight.isna()] - second).dt.tz_localize(tz, ambiguous=False)
        midnight = midnight.fillna(before + second)
    return midnight


def _reconfigure_schedule(schedule: pd.DataFrame, session_list: list[SessionPair], mask_close: bool) -> pd.DataFrame:
    "Reconfigure a schedule into a sorted dataframe of [start, end] times for each session"

    sessions = []

    for start, end in session_list:
        if not end.endswith("_wrap"):
            # Simple Session where 'start' occurs before 'end'
            sessions.append(
                schedule[[start, end]].rename(columns={start: "start", end: "end"}).set_index("start", drop=False)
            )
            continue

        # 'closed' Session that wraps around midnight. Shift the 'end' col by 1 Day
        end = end.rstrip("_wrap")
        tmp = pd.DataFrame(
            {
                "start": schedule[start],
                "end": schedule[end].shift(-1),
            }
        ).set_index("start", drop=False)

        # Shift(-1) leaves last index of 'end' as 'NaT'
        # Set the [-1, 'end' ('end' === 1)] cell to Midnight of the 'start' time of that row.
        # A calendar day, not 24 hours, so the 23 and 25 hour days of a DST change still end at midnight.
        tmp.iloc[-1, 1] = tmp.iloc[-1, 0].normalize() + pd.DateOffset(days=1)

        if mask_close:
            # Split only when there is a gap between local day boundaries.
            start_day = tmp["start"].dt.tz_localize(None).dt.normalize()
            end_day = tmp["end"].dt.tz_localize(None).dt.normalize()
            tz = tmp["start"].dt.tz
            stop = _local_midnight(start_day + pd.Timedelta("1D"), tz)
            resume = _local_midnight(end_day, tz)
            sessions_to_split = stop < resume

            split_strt = tmp[sessions_to_split]["start"]
            split_end = tmp[sessions_to_split]["end"]

            sessions.append(
                pd.DataFrame(  # From start of the long close to Midnight
                    {
                        "start": split_strt,
                        "end": stop[sessions_to_split],
                    }
                ).set_index("start", drop=False)
            )
            sessions.append(
                pd.DataFrame(  # From Midnight to the end of the long close
                    {
                        "start": resume[sessions_to_split],
                        "end": split_end,
                    }
                ).set_index("start", drop=False)
            )

            # leave tmp as all the sessions that were not split
            tmp = tmp[~sessions_to_split]

        sessions.append(tmp)

    return pd.concat(sessions).sort_index()


def _error_check_sessions(
    session_times: pd.DataFrame,
    timestep: pd.Timedelta,
    closed: Literal["left", "right", "both"] | None,
    force_close: bool | None,
) -> None:
    if session_times.start.gt(session_times.end).any():
        raise ValueError(
            "Desired Sessions from the Schedule contain rows where session start < session end, "
            "please correct the schedule"
        )

    # Disappearing Session
    if force_close is False and closed == "right":
        # only check if needed
        if (session_times.end - session_times.start).lt(timestep).any():
            warnings.warn(
                "An interval of the chosen frequency is larger than some of the trading sessions, "
                "while closed='right' and force_close=False. This will make those trading sessions "
                "disappear. Use a higher frequency or change the values of closed/force_close, to "
                "keep this from happening.",
                category=DisappearingSessionWarning,
            )

    # Overlapping Session
    if force_close is None and closed != "left":
        num_bars = _num_bars_ltf(session_times, timestep, closed)
        end_times = session_times.start + num_bars * timestep

        if end_times.gt(session_times.start.shift(-1)).any():
            warnings.warn(
                "The desired frequency results in date_range() generating overlapping sessions. "
                "This can happen when the timestep is larger than a session, or when "
                "merge_session = False and a session is not evenly divisible by the timestep. "
                "The overlapping timestep can be deleted with force_close = True or False",
                category=OverlappingSessionWarning,
            )


def _num_bars_ltf(
    session_times: pd.DataFrame, timestep: pd.Timedelta, closed: Literal["left", "right", "both"] | None
) -> pd.Series:
    "Calculate the number of timestamps needed for each trading session."
    if closed in ("both", None):
        return np.ceil((session_times.end - session_times.start) / timestep) + 1
    else:
        return np.ceil((session_times.end - session_times.start) / timestep)


def _course_trim_to_period_count(num_bars: pd.Series, periods: int, reverse: bool) -> pd.Series:
    """
    Course Trim the Session times to the desired period count.
    Large enough of a sub-routine to merit its own function call.
    """
    if reverse:
        # If end-date is given calculate sum in reverse order
        num_bars = num_bars[::-1]

    _sum = num_bars.cumsum()

    if _sum.iloc[-1] < periods:
        # Insufficient Number of Periods. Try to estimate an ending time from the data given.
        # delta = (end_date - start_date) / (cumulative # of periods) * (periods still needed) * fudge factor
        delta = abs(
            # (end_date - start_date) / (cumulative # of periods)
            ((_sum.index[-1] - _sum.index[0]) / _sum.iloc[-1])
            * (periods - _sum.iloc[-1])  # (periods still needed)
            * 1.05  # (Fudge Factor for weekends/holidays)
        )
        # delta = math.ceil(delta) + '1W'
        delta = (delta // pd.Timedelta("1D") + 8) * pd.Timedelta("1D")
        # The 1.05 Factor handles when the schedule is short by a few months, the + '1W' handles
        # when the schedule is short by only a few periods. While 1 Week is absolute overkill,
        # generating the extra few days is very little extra cost compared to throwing this error
        # a second or even third time.

        if reverse:
            approx_start = _sum.index[-1] - delta
            warnings.warn(
                f"Insufficient Schedule. Requested Approx Start-Time: {approx_start}. "
                f"Schedule starts at: {_sum.index[-1].normalize().tz_localize(None)}",
                category=InsufficientScheduleWarning,
            )
        else:
            approx_end = _sum.index[-1] + delta
            warnings.warn(
                f"Insufficient Schedule. Requested Approx End-Time: {approx_end}. "
                f"Schedule ends at: {_sum.index[-1].normalize().tz_localize(None)}",
                category=InsufficientScheduleWarning,
            )

    sessions_to_keep = _sum < periods
    # Shifting Ensures the number of needed periods are generated, but no more.
    sessions_to_keep = sessions_to_keep.shift(1, fill_value=True)

    if reverse:
        # If end-date is given calculate un-reverse the order of the series
        sessions_to_keep = sessions_to_keep[::-1]

    return sessions_to_keep


def _calc_time_series(
    session_times: pd.DataFrame,
    timestep: pd.Timedelta,
    closed: Literal["left", "right", "both"] | None,
    force_close: bool | None,
    start: pd.Timestamp | None,
    end: pd.Timestamp | None,
    periods: int | None,
) -> pd.Series:
    "Interpolate each session into a datetime series at the desired frequency."
    # region ---- ---- ---- Trim the Sessions ---- ---- ----
    # Compare 'start' to the session end times so that if 'start' is in the middle of a session
    # that session remains in session_times. Vise-vera for End
    if start is not None:
        session_times = session_times[session_times.end > start]
    if end is not None:
        session_times = session_times[session_times.start < end]
    if len(session_times) == 0:
        return pd.Series([])

    # Override the First Session's Start and Last Session's End times if needed
    if start is not None and start > session_times.loc[session_times.index[0], "start"]:
        # Align the start to a multiple of the timestep after the session's beginning.
        # This is to make the returned DTIndex consistent across all start/end/period settings.
        session_start = session_times.loc[session_times.index[0], "start"]
        start_aligned = session_start + (ceil((start - session_start) / timestep) * timestep)
        session_times.loc[session_times.index[0], "start"] = start_aligned
    if end is not None and end < session_times.loc[session_times.index[-1], "end"]:
        # Align the end to the timestep grid of the last session, the one being trimmed.
        session_start = session_times.loc[session_times.index[-1], "start"]
        end_aligned = session_start + (floor((end - session_start) / timestep) * timestep)
        session_times.loc[session_times.index[-1], "end"] = end_aligned
        # Drop the last session if none of its timestamps are left. The index still holds the untrimmed session starts.
        if end_aligned < session_start or (closed == "right" and end_aligned == session_times.index[-1]):
            session_times = session_times.iloc[:-1]
            if len(session_times) == 0:
                return pd.Series([])

    num_bars = _num_bars_ltf(session_times, timestep, closed)

    if periods is not None:
        sessions_to_keep = _course_trim_to_period_count(num_bars, periods, end is not None)
        num_bars = num_bars[sessions_to_keep]
        session_times = session_times[sessions_to_keep]

    # endregion

    starts = session_times.start.repeat(num_bars)

    # Optimized: Replace groupby().cumcount() with vectorized range generation
    # This is significantly faster than pandas groupby operations
    num_bars_arr = num_bars.astype(int).values
    cumcount = np.concatenate([np.arange(n) for n in num_bars_arr])

    if closed == "right":
        # Right side of addition is cumulative time since session start in multiples of timestep
        time_series = starts + (cumcount + 1) * timestep
    else:
        time_series = starts + cumcount * timestep

    if force_close is not None:
        # Trim off all timestamps that stretched beyond their intended session
        time_series = time_series[time_series.le(session_times.end.repeat(num_bars))]

        if force_close:
            time_series = pd.concat([time_series, session_times.end])

    # Optimized: use sort_values first only if force_close appended values, otherwise data is already sorted
    if force_close:
        time_series = time_series.sort_values().drop_duplicates()
    else:
        time_series = time_series.drop_duplicates()

    if periods is not None and len(time_series) > 0:
        # Although likely redundant, Fine Trim to desired period count.
        if end is not None:
            s_len = len(time_series)
            time_series = time_series[max(s_len - periods, 0) : s_len]
        else:
            time_series = time_series[0:periods]

    return time_series


# endregion


PeriodCode = Literal["D", "W", "M", "Q", "Y"]
Day_Anchor = Literal["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
Month_Anchor = Literal["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

# These needed because the pandas Period Object is stupid and not consistant w/ date_range.
# pd.date_range(s,e, freq = 'W-SUN') == [DatetimeIndex of all sundays] (as Expected)
# but, pd.Timestamp([A Sunday]).to_period('W-SUN').start_time == [The Monday Prior???]
days_rolled = list(Day_Anchor.__args__)
days_rolled.insert(0, days_rolled.pop())
weekly_roll_map = dict(zip(Day_Anchor.__args__, days_rolled, strict=True))

months_rolled = list(Month_Anchor.__args__)
months_rolled.insert(0, months_rolled.pop())
yearly_roll_map = dict(zip(Month_Anchor.__args__, months_rolled, strict=True))


def date_range_htf(
    cal: "CustomBusinessDay",
    frequency: str | pd.Timedelta | int | float,
    start: str | pd.Timestamp | int | float | None = None,
    end: str | pd.Timestamp | int | float | None = None,
    periods: int | None = None,
    closed: Literal["left", "right"] | None = "right",
    *,
    day_anchor: Day_Anchor = "SUN",
    month_anchor: Month_Anchor = "JAN",
) -> pd.DatetimeIndex:
    """
    Returns a Normalized DatetimeIndex from the start-date to End-Date for Time periods of 1D and Higher.

    Unless using a custom calendar, it is advised to call the date_range_htf() method of the desired calendar.
    This is because default_anchors may change, or a single calendar may not be sufficient to model a market.

    For example, NYSE has two calendars: The first covers pre-1952 where saturdays were trading days. The second
    covers post-1952 where saturdays are closed.

    PARAMETERS:

    :param cal: CustomBusinessDay Calendar associated with a MarketCalendar. This can be retrieved by
        calling the holidays() method of a MarketCalendar.

    :param frequency: String, Int/float (POSIX seconds) or pd.Timedelta of the desired frequency.
        :Must be Greater than '1D' and an integer multiple of the base frequency (D, W, M, Q, or Y)
        :Important Note: Ints/Floats & Timedeltas are always considered as 'Open Business Days',
            '2D' == Every Other business Day, '3D' == Every 3rd B.Day, '7D' == Every 7th B.Day
        :Higher periods (passed as strings) align to the beginning or end of the relevant period
        :i.e. '1W' == First/[Last] Trading Day of each Week, '1Q' == First/[Last] Day of every Quarter

    :param start: String, Int/float (POSIX seconds) or pd.Timestamp of the desired start time.
        :The Time & Timezone information is ignored. Only the Normalized Day is considered.

    :param end: String, Int/float (POSIX seconds) or pd.Timestamp of the desired start time.
        :The Time & Timezone information is ignored. Only the Normalized Day is considered.

    :param periods: Optional Integer number of periods to return. If a Period count, Start time,
        and End time are given the period count is ignored.

    :param closed: Literal['left', 'right']. Method used to close each range.
        :Left: First open trading day of the Session is returned (e.g. First Open Day of The Month)
        :right: Last open trading day of the Session is returned (e.g. Last Open Day of The Month)
        :Note, This has no effect when the desired frequency is a number of days.

    :param day_anchor: Day to Anchor the start of the Weekly timeframes to. Default 'SUN'.
        : To get the First/Last Days of the trading Week then the Anchor needs to be on a day the relevant
            market is closed.
        : This can be set so that a specific day each week is returned.
        : freq='1W' & day_anchor='WED' Will return Every 'WED' when the market is open, and nearest day
            to the left or right (based on 'closed') when the market is closed.
        Options: ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]

    :param month_anchor: Month to Anchor the start of the year to for Quarter and yearly timeframes.
        : Default 'JAN' for Calendar Quarters/Years. Can be set to 'JUL' to return Fiscal Years
        Options: ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    """

    start, end, periods = _error_check_htf_range(start, end, periods)
    mult, _period_code = _standardize_htf_freq(frequency)

    if _period_code == "D":
        if mult == 1 and start is not None and end is not None:
            # When desiring a frequency of '1D' with explicit start and end dates,
            # default to pd.date_range. It will give the same answer but is more performant.
            # Note: pd.date_range has issues when using periods with end date that needs
            # rollback (it loses one period), so we only use it for the start+end case.
            return pd.date_range(start, end, periods, freq=cal)
        else:
            return _cal_day_range(cal, start, end, periods, mult)

    elif _period_code == "W":
        freq = str(mult) + "W-" + day_anchor.upper()
        grouping_period = "W-" + weekly_roll_map[day_anchor.upper()]

        return _cal_WMQY_range(cal, start, end, periods, freq, grouping_period, closed)

    elif _period_code == "M":
        freq = str(mult) + "M" + ("S" if closed == "left" else "E")
        return _cal_WMQY_range(cal, start, end, periods, freq, "M", closed)

    else:  # Yearly & Quarterly Period
        freq = str(mult) + _period_code
        freq += (
            "S-" + month_anchor.upper()
            if closed == "left"  # *Insert Angry Tom Meme Here*
            else "E-" + yearly_roll_map[month_anchor.upper()]
        )
        grouping_period = _period_code + "-" + yearly_roll_map[month_anchor.upper()]

        return _cal_WMQY_range(cal, start, end, periods, freq, grouping_period, closed)


# region ---- ---- ---- Date Range HTF Subroutines ---- ---- ----


def _error_check_htf_range(
    start: DateRangeInput | None, end: DateRangeInput | None, periods: int | None
) -> tuple[pd.Timestamp | None, pd.Timestamp | None, int | None]:
    "Standardize and Error Check Start, End, and period params"
    if periods is not None:
        if not isinstance(periods, int):
            raise ValueError(f"Date_Range_HTF Must be either an int or None. Given {type(periods)}")
        if periods < 0:
            raise ValueError("Date_range_HTF Periods must be Positive.")

    if isinstance(start, (int, float)):
        start = int(start * 1_000_000_000)
    if isinstance(end, (int, float)):
        end = int(end * 1_000_000_000)

    if start is not None:
        start = pd.Timestamp(start).normalize().tz_localize(None)
    if end is not None:
        end = pd.Timestamp(end).normalize().tz_localize(None)

    if start is not None and end is not None and periods is not None:
        periods = None  # Ignore Periods if passed too many params
    if len([param for param in (start, end, periods) if param is not None]) < 2:
        raise ValueError("Date_Range_HTF must be given two of the three following params: (start, end, periods)")

    if start is not None and end is not None and end < start:
        raise ValueError("Date_Range_HTF() Start-Date must be before the End-Date")

    return start, end, periods


def _standardize_htf_freq(frequency: str | pd.Timedelta | int | float) -> tuple[int, PeriodCode]:
    "Standardize the frequency multiplier and Code, throwing errors as needed."
    if isinstance(frequency, str):
        if len(frequency) == 0:
            raise ValueError("Date_Range_HTF Frequency is an empty string.")
        if len(frequency) == 1:
            frequency = "1" + frequency  # Turn 'D' into '1D' for all period codes
        if frequency[-1].upper() in {"W", "M", "Q", "Y"}:
            try:
                if (mult := int(frequency[0:-1])) <= 0:
                    raise ValueError()
                return mult, frequency[-1].upper()  # type: ignore
            except ValueError as e:
                raise ValueError(
                    "Date_Range_HTF() Week, Month, Quarter and Year frequency must have a positive integer multiplier"
                ) from e

    # All remaining frequencies (int, float, strs, & Timedeltas) are parsed as business days.
    if isinstance(frequency, (int, float)):  # Convert To Seconds
        frequency = int(frequency * 1_000_000_000)

    frequency = pd.Timedelta(frequency)
    if frequency < pd.Timedelta("1D"):
        raise ValueError("Date_Range_HTF() Frequency must be '1D' or Higher.")
    if frequency % pd.Timedelta("1D") != pd.Timedelta(0):
        raise ValueError("Date_Range_HTF() Week and Day frequency must be an integer multiple of Days")

    return frequency.days, "D"


def _cal_day_range(cb_day: "CustomBusinessDay", start: Any, end: Any, periods: Any, mult: Any) -> pd.DatetimeIndex:
    """
    Returns a Normalized DateTimeIndex of Open Business Days.
    Exactly two of the (start, end, periods) arguments must be given.

    ** Arguments should be Type/Error Checked before calling this function **

    :param cb_day: CustomBusinessDay Object from the respective calendar
    :param start: Optional Start-Date. Must be a Normalized, TZ-Naive pd.Timestamp
    :param end: Optional End-Date. Must be a Normalized, TZ-Naive pd.Timestamp
    :param periods: Optional Number of periods to return
    :param mult: Integer Multiple of business days between data-points.
        e.g: 1 == Every Business Day, 2 == Every Other B.Day, 3 == Every Third B.Day, etc.
    :returns: DateRangeIndex[datetime64[ns]]
    """

    # Ensure Start and End are open Business days in the desired range
    if start is not None:
        start = cb_day.rollforward(start)
    if end is not None:
        end = cb_day.rollback(end)

    # ---- Start-Date to End-Date ----
    if isinstance(start, pd.Timestamp) and isinstance(end, pd.Timestamp):
        # Both bounds are rolled to sessions. Count offsets through the end
        # before constructing timestamps so an extra step cannot overflow.
        distance = np.busday_count(start.date(), end.date(), busdaycal=cb_day.calendar)
        offsets = pd.RangeIndex(0, distance + 1, mult * cb_day.n)
        return pd.DatetimeIndex(start + offsets * cb_day.base, dtype="datetime64[ns]")

    # ---- Periods from Start-Date ----
    elif isinstance(start, pd.Timestamp):
        _range = pd.RangeIndex(0, periods * mult, mult)
        return pd.DatetimeIndex(start + _range * cb_day, dtype="datetime64[ns]")

    # ---- Periods from End-Date ----
    else:
        # Ensure the end-date is the first valid Trading Day <= given end-date
        end = cb_day.rollback(end)
        _range = pd.RangeIndex(0, -1 * periods * mult, -1 * mult)

        return pd.DatetimeIndex(end + _range * cb_day, dtype="datetime64[ns]")[::-1]


def _cal_WMQY_range(
    cb_day: "CustomBusinessDay",
    start: pd.Timestamp | None,
    end: pd.Timestamp | None,
    periods: int | None,
    freq: str,
    grouping_period: str,
    closed: Literal["left", "right"] | None = "right",
) -> pd.DatetimeIndex:
    """
    Return A DateRangeIndex of the Weekdays that mark either the start or end of each
    business week based on the 'closed' parameter.

    ** Arguments should be Type/Error Checked before calling this function **

    :param cb_day: CustomBusinessDay Object from the respective calendar
    :param start: Optional Start-Date. Must be a Normalized, TZ-Naive pd.Timestamp
    :param end: Optional End-Date. Must be a Normalized, TZ-Naive pd.Timestamp
    :param periods: Optional Number of periods to return
    :param freq: Formatted frequency of '1W' and Higher with desired multiple, S/E Chars,
        and Anchoring code.
    :param grouping_period: Period_Code with anchor that matches the given period Code.
        i.e. 'W-[DAY]', 'M', 'Q-[MONTH]', 'Y-[MONTH]'
    :param closed: Union['left', Any].
        'left': The normalized start-day of the relative period is returned
        Everything else: The normalized last-day of the relative period is returned
    :returns: DateRangeIndex[datetime64[ns]]
    """

    # Need to Adjust the Start/End Dates given to pandas since Rolling forward or backward can shift
    # the calculated date range out of the desired [start, end] range adding or ignoring desired values.

    # For Example, say we want NYSE-Month-Starts between [2020-01-02, 2020-02-02]. W/O Adjusting dates
    # we call pd.date_range('2020-01-02, '2020-02-02', 'MS') => ['2020-02-01'] Rolled to ['2020-02-03'].
    # '02-03' date is then trimmed off returning an empty Index. despite '2020-01-02' being a valid Month Start
    # By Adjusting the Dates we call pd.date_range('2020-01-01, '2020-02-02') => ['2020-01-01, '2020-02-01']
    # That's then Rolled into [2020-01-02, 2020-02-03] & Trimmed to [2020-01-02] as desired.

    _dr_start, _dr_end = None, None

    if closed == "left":
        roll_func = cb_day.rollforward
        if start is not None:
            normalized_start = start.to_period(grouping_period).start_time
            _dr_start = normalized_start if start <= roll_func(normalized_start) else start

        if end is not None:
            if periods is not None and start is None:
                # When computing periods from end, we need to ensure the end date aligns
                # with the frequency boundary. If end is before the first trading day of
                # its period, use the previous period's start to get correct period count.
                normalized_end = end.to_period(grouping_period).start_time
                _dr_end = (
                    (end.to_period(grouping_period) - 1).start_time
                    if end < roll_func(normalized_end)
                    else normalized_end
                )
                # For weekly frequency, the grouping_period boundary (e.g., Sunday for W-SAT start)
                # already aligns with the freq boundary (W-SUN), so no adjustment needed here.
            elif periods is not None:
                normalized_end = end.to_period(grouping_period).start_time
                _dr_end = (
                    normalized_end - pd.Timedelta("1D")  # Shift into preceding group
                    if end < roll_func(normalized_end)
                    else cb_day.rollback(end)
                )
            else:
                _dr_end = cb_day.rollback(end)

    else:
        roll_func = cb_day.rollback
        # A weekly anchor (e.g. Sunday for W-SUN) is the day after its grouping period ends (e.g. Saturday for W-SAT)
        # and may be an open day, so the period count checks compare against the anchor day, not the period end.
        anchor_shift = pd.Timedelta("1D") if "W-" in freq else pd.Timedelta(0)
        if start is not None:
            if periods is not None:
                normalized_start = start.to_period(grouping_period).end_time.normalize() + anchor_shift
                _dr_start = (
                    normalized_start + pd.Timedelta("1D")  # Shift into trailing group
                    if start > roll_func(normalized_start)
                    else cb_day.rollforward(start)
                )
            else:
                _dr_start = cb_day.rollforward(start)

        if end is not None:
            normalized_end = end.to_period(grouping_period).end_time.normalize()
            if periods is not None and start is None:
                # When computing periods from end, we need to ensure the end date aligns
                # with the frequency boundary. If end is before the last trading day of
                # its period, use the previous period's end to get correct period count.
                _dr_end = (
                    (end.to_period(grouping_period) - 1).end_time.normalize()
                    if end < roll_func(normalized_end + anchor_shift)
                    else normalized_end
                )
                # For weekly frequency, the grouping_period boundary (e.g., Saturday for W-SAT)
                # differs from the freq boundary (e.g., Sunday for W-SUN) by 1 day.
                # Adjust _dr_end to align with the freq boundary.
                if "W-" in freq:
                    _dr_end = _dr_end + pd.Timedelta("1D")
            else:
                _dr_end = normalized_end if end >= roll_func(normalized_end) else end
                # The weekly anchor day is the day after the period ends (e.g. Sunday after a Saturday),
                # so include it here, otherwise the final week is dropped when end is its last trading day.
                # Anchors rolled back past end are trimmed below.
                if "W-" in freq and _dr_end == normalized_end:
                    _dr_end = _dr_end + pd.Timedelta("1D")

    def _rolled_unique(count: int | None) -> pd.Series:
        # A period without any open day rolls onto the neighbouring period's day, so keep each day once
        return pd.date_range(_dr_start, _dr_end, count, freq).to_series().apply(roll_func).drop_duplicates()

    _range = _rolled_unique(periods)
    if periods is not None:
        # Collapsed periods leave fewer than `periods` days, so request more until the count is met
        requested = periods
        while len(_range) < periods and requested < 4 * periods + 52:
            requested += periods - len(_range)
            _range = _rolled_unique(requested)
        _range = _range.iloc[:periods] if start is not None else _range.iloc[-periods:]

    # Ensure that Rolled Timestamps are in the desired range When given both Start and End
    if start is not None and end is not None:
        if len(_range) > 0 and _range.iloc[0] < start:
            # Trims off the first 'WMQY End' that might have been Rolled before start
            _range = _range[1:]
        if len(_range) > 0 and _range.iloc[-1] > end:
            # Trims off the last 'WMQY Start' the might have been Rolled after end
            _range = _range[0:-1]

    return pd.DatetimeIndex(_range, dtype="datetime64[ns]")


# endregion
