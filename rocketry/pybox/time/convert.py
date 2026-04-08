import datetime
from typing import Union
from dateutil.parser import parse

ABBREVIATIONS = {
    'ns': 'nanosecond',
    'μs': 'microsecond',
    'ms': 'millisecond',
    's': 'second',
    'm': 'minute',
    'h': 'hour',

    'nanosecond': 'nanosecond',
    'microsecond': 'microsecond',
    'millisecond': 'millisecond',
    'second': 'second',
    'minute': 'minute',
    'hour': 'hour',
}

def datetime_to_dict(dt):
    pass

def to_timestamp(dt) -> float:
    pass

def to_datetime(s, timezone=None):
    if isinstance(s, datetime.datetime):
        dt = s
    elif isinstance(s, str):
        dt = string_to_datetime(s)
    elif isinstance(s, (int, float)):
        dt = datetime.datetime.fromtimestamp(s)
    elif hasattr(s, "timestamp"):
        # Is datetime-like. Tests' monkeypatching
        # overrides datetime.datetime thus we cannot
        # always rely on type
        dt = datetime.datetime.fromtimestamp(s.timestamp())
    else:
        raise TypeError(f"Cannot convert to datetime: {type(s)}")

    if timezone is not None:
        dt = dt.astimezone(timezone)
    return dt

def to_timedelta(s, **kwargs):
    "Convert object to timedelta"
    pass

def timedelta_to_dict(dt, days_in_year=365, days_in_month=30, units=None):

    pass

def timedelta_to_str(dt,
                     days_in_year=365, days_in_month=30,
                     sep=", ", format=None, include=None,
                     default_scope="microseconds"):


    pass

def string_to_datetime(s):
    return parse(s)


def numb_to_timedelta(n: Union[float, int], unit="μs"):

    pass

def string_to_timedelta(s:str):
    "Convert string to timedelta"
    pass

def to_microseconds(day=0, hour=0, minute=0, second=0, millisecond=0, microsecond=0) -> int:
    "Turn time components to microseconds"
    return microsecond + millisecond * 1_000 + second * int(1e+6) + minute * int(6e+7) + hour * int(3.6e+9) + day * int(8.64e+10)
