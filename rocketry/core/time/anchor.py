from datetime import datetime
from typing import ClassVar, Dict, List, Tuple, Union
from abc import abstractmethod
from dataclasses import dataclass

from rocketry.pybox.time import to_microseconds, timedelta_to_str, datetime_to_dict, to_timedelta
from .base import Any, TimeInterval

@dataclass(frozen=True, repr=False)
class AnchoredInterval(TimeInterval):
    """Base class for interval for those that have
    fixed time unit (that can be converted to microseconds).

    Converts start and end to microseconds where
    0 represents the beginning of the interval
    (ie. for a week: monday 00:00 AM) and max
    is number of microseconds from start to the
    end of the interval.

    Examples for start=0 microseconds
        - for a week: Monday
        - for a day: 00:00
        - for a month: 1st day


    Methods:
    --------
        anchor_dict --> int : Calculate corresponding microseconds from dict
        anchor_str --> int : Calculate corresponding microseconds from string
        anchor_int --> int : Calculate corresponding microseconds from integer

    Properties:
        start --> int : microseconds on the interval till the start
        end   --> int : microseconds on the interval till the end

    Class attributes:
    -----------------
        _scope [str] :
    """
    _start: int
    _end: int

    components: ClassVar[Tuple[str]] = ("year", "month", "week", "day", "hour", "minute", "second", "microsecond")

    # Components that have always fixed length (exactly the same amount of time)
    _fixed_components: ClassVar[Tuple[str]] = ("week", "day", "hour", "minute", "second", "microsecond")

    _scope: ClassVar[str] = None # Scope of the full period. Ie. day, hour, second, microsecond
    _scope_max: ClassVar[int] = None # Max in microseconds of the

    _unit_resolution: ClassVar[int] = None # Microseconds of one unit (if start/end is int)
    _unit_names: ClassVar[List] = None
    _unit_mapping: ClassVar[Dict[str, int]] = {}

    def __init__(self, start=None, end=None, time_point=None, starting=None, right_closed=False):

        if start is None and end is None:
            if time_point:
                raise ValueError("Full cycle cannot be point of time")
            object.__setattr__(self, "_start", 0)
            object.__setattr__(self, "_end", self._scope_max)
        else:
            self.set_start(start)
            self.set_end(end, time_point=time_point, right_closed=right_closed, starting=starting)

    def anchor(self, value, **kwargs):
        "Turn value to nanoseconds relative to scope of the class"
        pass

    def anchor_float(self, i, **kwargs):
        raise ValueError("Float conversion not supported")

    def anchor_int(self, i, side=None, time_point=None, **kwargs):
        pass

    def anchor_dict(self, d, **kwargs):
        pass

    def anchor_dt(self, dt: datetime, **kwargs) -> int:
        "Turn datetime to nanoseconds according to the scope (by removing higher time elements)"
        pass

    @classmethod
    def create_range(cls, start:Union[str, int]=None, end:Union[str, int]=None, step:int=None):
        pass

    def set_start(self, val):
        pass

    def set_end(self, val, right_closed=False, time_point=False, starting=False):
        pass

    def to_timepoint(self, ms:int):
        "Turn microseconds to the period's timepoint"
        pass

    def _validate(self, n:int, orig):
        pass

    @property
    def start(self):
        pass

    @start.setter
    def start(self, val):
        pass

    @property
    def end(self):
        pass

    @end.setter
    def end(self, val):
        pass

    @abstractmethod
    def anchor_str(self, s, **kwargs) -> int:
        raise NotImplementedError

    def __contains__(self, dt) -> bool:
        "Whether dt is in the interval"

        ms_start = self._start
        ms_end = self._end

        if self.is_full():
            # As there is no time in between,
            # the interval is considered full
            # cycle (ie. from 10:00 to 10:00)
            return True

        ms = self.anchor_dt(dt) # In relative nanoseconds (removed more accurate than scope)

        is_over_period = ms_start > ms_end # period is overnight, over weekend etc.
        if not is_over_period:
            # Note that the period is right opened (end point excluded)
            return ms_start <= ms < ms_end
        # Note that the period is right opened (end point excluded)
        return ms >= ms_start or ms < ms_end

    def is_full(self):
        "Whether every time belongs to the period (but there is still distinct intervals)"
        pass

    def get_scope_back(self, dt):
        "Override if offsetting back is different than forward"
        pass

    def get_scope_forward(self, dt):
        "Override if offsetting back is different than forward"
        pass

    def rollstart(self, dt):
        "Roll forward to next point in time that on the period"
        pass

    def rollend(self, dt):
        "Roll back to previous point in time that is on the period"
        pass

    def next_start(self, dt):
        "Get next start point of the period"
        pass

    def next_end(self, dt):
        "Get next end point of the period"
        pass

    def prev_start(self, dt):
        "Get previous start point of the period"
        pass

    def prev_end(self, dt):
        "Get pervious end point of the period"
        pass

    def repr_ms(self, n:int):
        "Microseconds to representative format"
        pass

    def __repr__(self):
        cls_name = type(self).__name__
        start = self.repr_ms(self._start) if not hasattr(self, "_start_orgi") else self._start_orig
        end = self.repr_ms(self._end) if not hasattr(self, "_end_orgi") else self._end_orig
        return f'{cls_name}({start}, {end})'

    def __str__(self):
        # Hour: '15:'
        start_ms = self._start
        end_ms = self._end

        repr_scope = self.components[self.components.index(self._scope) + 1]

        to_start = to_timedelta(start_ms, unit="microsecond")
        to_end = to_timedelta(end_ms, unit="microsecond")

        start_str = timedelta_to_str(to_start, default_scope=repr_scope)
        end_str = timedelta_to_str(to_end, default_scope=repr_scope)

        start_str = f"0 {repr_scope}s" if not start_str else start_str
        return f"{start_str} - {end_str}"

    @classmethod
    def at(cls, value):
        return cls(value, time_point=True)

    @classmethod
    def starting(cls, value):
        return cls(value, starting=True)
