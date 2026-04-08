from typing import Callable
from dataclasses import dataclass

from rocketry.core.time.base import TimePeriod, always

from .interval import TimeOfHour, TimeOfDay, TimeOfMinute, TimeOfWeek, TimeOfMonth, TimeOfYear

@dataclass(frozen=True)
class Cron(TimePeriod):

    minute: str = "*"
    hour: str = "*"
    day_of_month: str = "*"
    month: str = "*"
    day_of_week: str = "*"

    def __init__(self, minute="*", hour="*", day_of_month="*", month="*", day_of_week="*"):
        object.__setattr__(self, "minute", minute)
        object.__setattr__(self, "hour", hour)
        object.__setattr__(self, "day_of_month", day_of_month)
        object.__setattr__(self, "month", month)
        object.__setattr__(self, "day_of_week", day_of_week)

        # *: any value
        # ,: list of values
        # -: range of values
        # /: step values

    def rollforward(self, dt):
        "Get previous time interval of the period."
        pass

    def rollback(self, dt):
        "Get previous time interval of the period."
        pass

    def _get_period_from_expr(self, cls, expression:str, conv:Callable=None, default=always):

        pass

    def _convert_day_of_week(self, i:int):
        # In cron, 0 is Sunday but DayOfWeek don't allow zero
        pass

    def get_subperiod(self):
        pass
