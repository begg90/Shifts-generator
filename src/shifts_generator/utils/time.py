"""A module to handle all things concerning time.

It contains the class CalendarManager.

Usage example:
c = CalendarManager(2026,9)
"""

import calendar
import datetime
from dataclasses import dataclass, field
from typing import Literal

import holidays
import pandas as pd


@dataclass(frozen=True)
class CalendarManager:
    """
    A class that provides
    a calendar and a collection of holiday days for given
    year and month.

    Args:
        year: integer representing the year, e.g. 2026
        month: integer representing the month, e.g. 9
        dates: calendar where each day is a pandas.DateStamp, e.g. '2026-09-01'
        weeks: an IntervalIndex, each interval spanning Monday-Saturday (inclusive) for weeks
            whose Monday falls in this month
        is_a_holiday: mask where 1 is a holiday and 0 is a weekday
    """

    year: int
    month: int
    dates: pd.DatetimeIndex = field(init=False, repr=False, compare=False)
    weeks: pd.IntervalIndex[pd.Interval[pd.Timestamp]] = field(init=False, repr=False, compare=False)
    is_a_holiday: dict[pd.Timestamp, Literal[1, 0]] = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        """Validate year and month, create calendar and holidays mask."""

        self._validate()
        self._build_dates()
        self._build_weeks()
        self._build_is_a_holiday()

    def position(self, day: pd.Timestamp) -> int:
        """Return index of day. Raise KeyError if it isn't in the calendar."""
        p = self.dates.get_loc(day)
        assert isinstance(p, int), "calendar dates are unique"
        return p

    def _validate(self):
        if not self.year:
            raise ValueError("Year cannot be empty")
        if not self.month:
            raise ValueError("Month cannot be empty")

    def _build_dates(self):
        _, num_days = calendar.monthrange(self.year, self.month)
        dates = pd.to_datetime([datetime.date(self.year, self.month, d) for d in range(1, num_days + 1)])
        object.__setattr__(self, "dates", dates)

    def _build_weeks(self):
        cal = calendar.Calendar(firstweekday=0)
        bounds = [
            (pd.to_datetime(w[calendar.MONDAY]), pd.to_datetime(w[calendar.SATURDAY]))
            for w in cal.monthdatescalendar(self.year, self.month)
            if w[0].month == self.month
        ]
        weeks = pd.IntervalIndex.from_tuples(bounds, closed="both")
        object.__setattr__(self, "weeks", weeks)

    def _build_is_a_holiday(self):
        h = holidays.country_holidays("IT", subdiv="VR", years=self.year)
        is_a_holiday = dict([(d, 1) if d.weekday() == calendar.SUNDAY or d.date() in h else (d, 0) for d in self.dates])
        object.__setattr__(self, "is_a_holiday", is_a_holiday)
