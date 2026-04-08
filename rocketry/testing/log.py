import logging
from rocketry.pybox.time import to_datetime
from rocketry.core import Task

def create_record(
    level,
    pathname="",
    lineno=1,
    name="",
    msg="",
    args=None,
    created=None,
    exc_info=None,
    **kwargs
):
    pass

def create_task_record(*args, task_name:str, action:str, **kwargs):
    """Create a task record (for testing)"""
    pass
