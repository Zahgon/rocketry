import datetime
from functools import reduce
import time
from abc import abstractmethod
from typing import Callable, ClassVar, Dict, FrozenSet, List, Optional, Pattern, Union
import itertools
from dataclasses import dataclass, field

from rocketry._base import RedBase
from rocketry.pybox.time import to_datetime, to_timedelta, Interval

PARSERS: Dict[Union[str, Pattern], Union[Callable, 'TimePeriod']] = {}

@dataclass(frozen=True)
class TimePeriod(RedBase):
    """Base for all classes that represent a time period.

    Time period is a period in time with a start and an end.
    These are useful to determine whether an event took
    place in a specific time span or whether current time
    is in a given time span.
    """

    resolution: ClassVar[datetime.timedelta] = datetime.timedelta.resolution
    min: ClassVar[datetime.datetime] = datetime.datetime(1970, 1, 3, 2, 0)
    max: ClassVar[datetime.datetime] = datetime.datetime(2260, 1, 1, 0, 0)

    def __contains__(self, other):
        """Whether a given point of time is in
        the TimePeriod"""
        interval = self.rollforward(other)
        return other in interval

    def __and__(self, other):
        # self & other
        # bitwise and
        # using & operator
        is_time_period = isinstance(other, TimePeriod)
        if not is_time_period:
            raise TypeError(f"AND operator only supports TimePeriod. Given: {type(other)}")

        if self is always:
            # Reducing the operation
            return other
        if other is always:
            # Reducing the operation
            return self
        return All(self, other)

    def __or__(self, other):
        # self | other
        # bitwise or
        is_time_period = isinstance(other, TimePeriod)
        if not is_time_period:
            raise TypeError(f"AND operator only supports TimePeriod. Given: {type(other)}")

        if self is always or other is always:
            # Reducing the operation
            return always
        return Any(self, other)

    @abstractmethod
    def rollforward(self, dt):
        "Get previous time interval of the period."
        raise NotImplementedError

    @abstractmethod
    def rollback(self, dt):
        "Get previous time interval of the period."
        raise NotImplementedError

class TimeInterval(TimePeriod):
    """Base for all time intervals

    Time interval is a period between two fixed but repeating
    times. Fixed repeated times are defined as time elements
    that repeats constantly but are fixed in a sense that
    if the datetime of an event is known, the question
    whether the event belongs to the period can be answered
    unambigiously.

    Answers to "between 11:00 and 12:00" and "from monday to tuesday"
    """
    _type_name: ClassVar = "interval"
    @abstractmethod
    def __contains__(self, dt):
        "Check whether the datetime is on the period"
        raise NotImplementedError("Contains not implemented.")

    @abstractmethod
    def rollstart(self, dt):
        "Roll forward to next point in time that on the period"
        raise NotImplementedError("Contains not implemented.")

    @abstractmethod
    def rollend(self, dt):
        "Roll back to previous point in time that is on the period"
        raise NotImplementedError("Contains not implemented.")

    @abstractmethod
    def next_start(self, dt):
        "Get next start point of the period"
        raise NotImplementedError("Contains not implemented.")

    @abstractmethod
    def next_end(self, dt):
        "Get next end point of the period"
        raise NotImplementedError("Contains not implemented.")

    @abstractmethod
    def prev_start(self, dt):
        "Get previous start point of the period"
        raise NotImplementedError("Contains not implemented.")

    @abstractmethod
    def prev_end(self, dt):
        "Get pervious end point of the period"
        raise NotImplementedError("Contains not implemented.")

    @abstractmethod
    def from_between(start, end) -> Interval:
        raise NotImplementedError("__between__ not implemented.")

    def is_full(self):
        "Whether every time belongs to the period (but there is still distinct intervals)"
        pass

    def rollforward(self, dt) -> datetime.datetime:
        "Get next time interval of the period"
        pass

    def rollback(self, dt) -> Interval:
        "Get previous time interval of the period"
        pass

    def __eq__(self, other):
        "Test whether self and other are essentially the same periods"
        is_same_class = isinstance(self, type(other))
        if is_same_class:
            return (self._start == other._start) and (self._end == other._end)
        return False

@dataclass(frozen=True)
class TimeDelta(TimePeriod):
    """Base for all time deltas

    Time delta is a period of time from a reference
    point. It is floating in nature as it could
    contain arbitrary datetimes depending on where
    the reference point is set. This reference
    point is typically current datetime.
    """
    _type_name: ClassVar = "delta"

    reference: Optional[datetime.datetime] = field(default=None)

    def __init__(self, past=None, future=None, reference=None, *, kws_past=None, kws_future=None):

        past = 0 if past is None else past
        future = 0 if future is None else future

        kws_past = {} if kws_past is None else kws_past
        kws_future = {} if kws_future is None else kws_future

        object.__setattr__(self, "past", abs(to_timedelta(past, **kws_past)))
        object.__setattr__(self, "future", abs(to_timedelta(future, **kws_future)))
        object.__setattr__(self, "reference", reference)

    def use_reference(self, ref):
        pass

    @abstractmethod
    def __contains__(self, dt):
        "Check whether the datetime is in "
        reference = self.get_reference()
        start = reference - abs(self.past)
        end = reference + abs(self.future)
        return start <= dt <= end

    def get_reference(self) -> datetime.datetime:
        pass

    def rollback(self, dt):
        "Get previous interval (including currently ongoing)"
        pass

    def rollforward(self, dt):
        "Get next interval (including currently ongoing)"
        pass

    def __eq__(self, other):
        "Test whether self and other are essentially the same periods"
        is_same_class = isinstance(self, type(other))
        if is_same_class:
            return (self.past == other.past) and (self.future == other.future)
        return False

    def __str__(self):
        if not self.future:
            return f"past {str(self.past)}"
        if not self.past:
            return f"next {str(self.future)}"
        return f"past {str(self.past)} to next {str(self.future)}"

    def __repr__(self):
        return f"TimeDelta(past={repr(self.past)}, future={repr(self.future)})"

def all_overlap(times:List[Interval]):
    pass

def get_overlapping(times):
    # Example:
    # A:    <-------------->
    # B:     <------>
    # C:         <------>
    # Out:       <-->
    pass

@dataclass(frozen=True)
class All(TimePeriod):

    periods: FrozenSet[TimePeriod]

    def __init__(self, *args):
        if any(not isinstance(arg, TimePeriod) for arg in args):
            raise TypeError("Only TimePeriods supported")
        if not args:
            raise ValueError("No TimePeriods to wrap")

        # Compress the time periods
        periods = []
        for arg in args:
            if isinstance(arg, All):
                # Don't nest unnecessarily
                periods += list(arg.periods)
            elif arg is always:
                # Does not really have an effect
                continue
            else:
                periods.append(arg)

        object.__setattr__(self, "periods", frozenset(periods))

    def rollback(self, dt):

        # We solve this iteratively
        # 1. rollback
        # 2. check if everything overlaps
        # 3. If not overlaps, take max and check again
        # 4. If overlaps, get the period that overlaps

        pass

    def rollforward(self, dt):
        # We solve this iteratively
        # 1. rollforward
        # 2. check if everything overlaps
        # 3. If not overlaps, take max and check again
        # 4. If overlaps, get the period that overlaps

        pass

    def __eq__(self, other):
        # self | other
        # bitwise or
        if isinstance(self, type(other)):
            return self.periods == other.periods
        return False

    def __repr__(self):
        sub = ', '.join(repr(p) for p in self.periods)
        return f"All({sub})"

    def __str__(self):
        return ' & '.join(str(p) for p in self.periods)

@dataclass(frozen=True)
class Any(TimePeriod):

    periods: FrozenSet[TimePeriod]

    def __init__(self, *args):
        if any(not isinstance(arg, TimePeriod) for arg in args):
            raise TypeError("Only TimePeriods supported")
        if not args:
            raise ValueError("No TimePeriods to wrap")

        # Compress the time periods
        periods = []
        for arg in args:
            if isinstance(arg, Any):
                # Don't nest unnecessarily
                periods += list(arg.periods)
            elif arg is always:
                # Does not really have an effect
                periods = [always]
                break
            else:
                periods.append(arg)

        object.__setattr__(self, "periods", frozenset(periods))

    def rollback(self, dt):
        pass

    def rollforward(self, dt):
        pass

    def __eq__(self, other):
        # self | other
        # bitwise or
        if isinstance(self, type(other)):
            return self.periods == other.periods
        return False

    def __repr__(self):
        sub = ', '.join(repr(p) for p in self.periods)
        return f"Any({sub})"

    def __str__(self):
        return ' | '.join(str(p) for p in self.periods)

@dataclass(frozen=True)
class StaticInterval(TimePeriod):
    """Interval that is fixed in specific datetimes."""

    start: datetime.datetime
    end: datetime.datetime

    def __init__(self, start=None, end=None):
        object.__setattr__(self, "start", to_datetime(start) if start is not None else self.min)
        object.__setattr__(self, "end", to_datetime(end) if end is not None else self.max)

    def rollback(self, dt):
        pass

    def rollforward(self, dt):
        pass

    @property
    def is_max_interval(self):
        pass

    def __str__(self):
        if self.is_max_interval:
            return 'always'
        if self.start == self.max:
            return 'never'
        return f'between {self.start} and {self.end}'

    def __repr__(self):
        if self.is_max_interval:
            return 'always'
        if self.start == self.max:
            return 'never'
        return f"StaticInterval(start={self.start!r}, end={self.end!r})"

always = StaticInterval()
never = StaticInterval(StaticInterval.max, StaticInterval.max)
