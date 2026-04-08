import calendar
import datetime
import re
from dataclasses import dataclass
from typing import ClassVar, List

import dateutil

from rocketry.core.time.anchor import AnchoredInterval
from rocketry.core.time.base import TimeInterval
from rocketry.pybox.time import datetime_to_dict, to_microseconds
from rocketry.pybox.time.interval import Interval

@dataclass(frozen=True, init=False)
class TimeOfSecond(AnchoredInterval):
    """Time interval anchored to second cycle of a clock

    min: 0 microsecond
    max: 999999 microsecond

    """

    _scope: ClassVar[str] = "second"

    _scope_max: ClassVar[int] = to_microseconds(second=1)
    _unit_resolution: ClassVar[int] = to_microseconds(millisecond=1)
    _unit_names: ClassVar[List[str]] = [str(i) for i in range(1000)] # 00, 01 etc. till 59

    def anchor_float(self, i, **kwargs):
        pass

    def anchor_int(self, i, **kwargs):
        pass

    def anchor_str(self, s, **kwargs):
        # ie. 30.123
        pass

@dataclass(frozen=True, init=False)
class TimeOfMinute(AnchoredInterval):
    """Time interval anchored to minute cycle of a clock

    min: 0 seconds, 0 microsecond
    max: 59 seconds, 999999 microsecond
    """

    _scope: ClassVar[str] = "minute"

    _scope_max: ClassVar[int] = to_microseconds(minute=1)
    _unit_resolution: ClassVar[int] = to_microseconds(second=1)
    _unit_names: ClassVar[List[str]] = [f"{i:02d}" for i in range(60)] # 00, 01 etc. till 59

    def anchor_float(self, i, **kwargs):
        pass

    def anchor_int(self, i, **kwargs):
        pass

    def anchor_str(self, s, **kwargs):
        # ie. 30.123
        pass


@dataclass(frozen=True, init=False)
class TimeOfHour(AnchoredInterval):
    """Time interval anchored to hour cycle of a clock

    min: 0 minutes, 0 seconds, 0 microsecond
    max: 59 minutes, 59 seconds, 999999 microsecond

    Example:
        # From 15 past to half past
        TimeOfHour("15:00", "30:00")
    """
    _scope: ClassVar[str] = "hour"
    _scope_max: ClassVar[int] = to_microseconds(hour=1)
    _unit_resolution: ClassVar[int] = to_microseconds(minute=1)
    _unit_names: ClassVar[List[str]] = [f"{i:02d}:00" for i in range(60)] # 00:00, 01:00 etc. till 59:00

    def anchor_int(self, i, **kwargs):
        pass

    def anchor_str(self, s, **kwargs):
        # ie. 12:30.123
        pass

@dataclass(frozen=True, init=False)
class TimeOfDay(AnchoredInterval):
    """Time interval anchored to day cycle of a clock

    min: 0 hours, 0 minutes, 0 seconds, 0 microsecond
    max: 23 hours, 59 minutes, 59 seconds, 999999 microsecond

    Example:
        # From 10 o'clock to 15 o'clock
        TimeOfDay("10:00", "15:00")
    """
    _scope: ClassVar[str] = "day"
    _scope_max: ClassVar[int] = to_microseconds(day=1)
    _unit_resolution: ClassVar[int] = to_microseconds(hour=1)
    _unit_names: ClassVar[List[str]] = [f"{i:02d}:00" for i in range(24)] # 00:00, 01:00, 02:00 etc. till 23:00

    def anchor_int(self, i, **kwargs):
        pass

    def anchor_str(self, s, **kwargs):
        # ie. "10:00:15"
        pass

    def anchor_dt(self, dt, **kwargs):
        "Turn datetime to microseconds according to the scope (by removing higher time elements)"
        pass

@dataclass(frozen=True, init=False)
class TimeOfWeek(AnchoredInterval):
    """Time interval anchored to week cycle

    min: Monday, 0 hours, 0 minutes, 0 seconds, 0 microsecond
    max: Sunday, 23 hours, 59 minutes, 59 seconds, 999999 microsecond

    Example:
        # From Monday 3 PM to Wednesday 4 PM
        TimeOfWeek("Mon 15:00", "Wed 16:00")
    """
    _scope: ClassVar[str] = "week"
    _scope_max: ClassVar[int] = to_microseconds(day=7) # Sun day end of day
    _unit_resolution: ClassVar[int] = to_microseconds(day=1)
    _unit_names: ClassVar[List[str]] = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

    _unit_mapping = {
        **dict(zip(range(1, 8), range(7))),

        # English
        **{
            day: i
            for i, day in enumerate(['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'])
        },
        **{
            day: i
            for i, day in enumerate(['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'])
        },
    }

    def anchor_int(self, i, **kwargs):
        # The axis is from 0 to 6 times microseconds per day
        # but if start/end is passed as int, it's considered from 1-7
        # (Monday is 1)
        pass

    def anchor_str(self, s, side=None, **kwargs):
        # Allowed:
        #   "Mon", "Monday", "Mon 10:00:00"
        pass

    def anchor_dt(self, dt, **kwargs):
        "Turn datetime to microseconds according to the scope (by removing higher time elements)"
        pass


@dataclass(frozen=True, init=False)
class TimeOfMonth(AnchoredInterval):
    """Time interval anchored to day cycle of a clock

    min: first day of month, 0 hours, 0 minutes, 0 seconds, 0 microsecond
    max: last day of month, 23 hours, 59 minutes, 59 seconds, 999999 microsecond

    Example:
        # From 10 o'clock to 15 o'clock
        TimeOfMonth("1st", "5th")
    """
    # TODO: Support for month end (ie. last 5th day of month to last 2nd)
    # Could be implemented by allowing minus _start and minus _end
    #   rollforward/rollback/contains would need slight changes

    _scope: ClassVar[str] = "year"
    _scope_max: ClassVar[int] = to_microseconds(day=31) # 31st end of day
    _unit_resolution: ClassVar[int] = to_microseconds(day=1)
    _unit_names: ClassVar[List[str]] = ["1st", "2nd", "3rd"] + [f"{i}th" for i in range(4, 32)]
     # NOTE: Floating
    # TODO: ceil end and implement reversion (last 5th day)

    def anchor_int(self, i, **kwargs):
        pass

    def anchor_str(self, s, side=None, **kwargs):
        # Allowed:
        #   "5th", "1st", "5", "3rd 12:30:00"
        #   TODO: "first 5th", "last 5th", "last 3rd 10:00:00"
        pass

    def anchor_dt(self, dt, **kwargs):
        "Turn datetime to microseconds according to the scope (by removing higher time elements)"
        pass

    def get_scope_forward(self, dt):
        pass

    def get_scope_back(self, dt):
        pass

@dataclass(frozen=True, init=False)
class TimeOfYear(AnchoredInterval):
    """Time interval anchored to day cycle of a clock

    min: 1st Jan, 0 hours, 0 minutes, 0 seconds, 0 microsecond
    max: 31st Dec, 23 hours, 59 minutes, 59 seconds, 999999 microsecond

    Example:
        # From 10 o'clock to 15 o'clock
        TimeOfYear("Jan", "Feb")
    """

    # We take the longest year there is and translate all years to that
    # using first the month and then the day of month

    _scope: ClassVar[str] = "year"
    _scope_max: ClassVar[int] = to_microseconds(day=1) * 366
    _unit_names: ClassVar[List[str]] = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    _unit_mapping: ClassVar = {
        **dict(zip(range(12), range(12))),

        # English
        **{day.lower(): i for i, day in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'])},
        **{day.lower(): i for i, day in enumerate(_unit_names)},
    }

    _month_start_mapping: ClassVar = {
        0: 0, # January
        1: to_microseconds(day=31), # February (31 days from year start)
        2: to_microseconds(day=60), # March (31 + 29, leap year has 29 days in February)
        3: to_microseconds(day=91), # April (31 + 29 + 31)
        4: to_microseconds(day=121), # May (31 + 29 + 31 + 30)
        5: to_microseconds(day=152), # June
        6: to_microseconds(day=182), # July
        7: to_microseconds(day=213), # August

        8: to_microseconds(day=244), # September
        9: to_microseconds(day=274), # October
        10: to_microseconds(day=305), # November
        11: to_microseconds(day=335), # December
        12: to_microseconds(day=366), # End of the year (on leap years)
    }
    # Reverse the _month_start_mapping to microseconds to month num
    _year_start_mapping: ClassVar = dict((v, k) for k, v in _month_start_mapping.items())

    # NOTE: Floating

    def anchor_str(self, s, side=None, **kwargs):
        # Allowed:
        #   "January", "Dec", "12", "Dec last 5th 10:00:00"
        pass

    def to_timepoint(self, ms:int):
        "Turn microseconds to the period's timepoint"
        pass

    def anchor_int(self, i, side=None, **kwargs):
        # i is the month (Jan = 1)
        # The axis is from 0 to 365 * microseconds per day
        pass

    def anchor_dt(self, dt, **kwargs):
        "Turn datetime to microseconds according to the scope (by removing higher time elements)"
        pass


@dataclass(frozen=True, init=False)
class RelativeDay(TimeInterval):
    """Specific day

    Examples:
    ---------
        Day("today")
        Day("yesterday")
        Day("yesterday")
    """

    offsets: ClassVar = {
        "today": datetime.timedelta(),
        "yesterday": datetime.timedelta(days=1),
        "the_day_before":datetime.timedelta(days=2),
        #"first_day_of_year": get_first_day_of_year,
    }

    min_time: ClassVar[datetime.time] = datetime.time.min
    max_time: ClassVar[datetime.time] = datetime.time.max

    def __init__(self, day, *, start_time=None, end_time=None):
        object.__setattr__(self, "day", day)
        object.__setattr__(self, "start_time", self.min_time if start_time is None else start_time)
        object.__setattr__(self, "end_time", self.max_time if end_time is None else end_time)

    def rollback(self, dt):
        pass

    def rollforward(self, dt):
        raise AttributeError("RelativeDay has no next day")

    def __repr__(self):
        args_str = str(self.day)
        if self.start_time != self.min.date():
            args_str += f', start_time={self.start_time}'
        if self.end_time != self.max.date():
            args_str += f', end_time={self.end_time}'

        return f"RelativeDay({args_str})"
