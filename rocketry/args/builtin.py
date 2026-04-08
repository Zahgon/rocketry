
import logging
import os
import sys
import threading
import warnings
from typing import Any, Callable, Optional, Union
from rocketry.core.log.adapter import TaskAdapter
try:
    from typing import Literal
except ImportError: # pragma: no cover
    from typing_extensions import Literal

from rocketry.core.task import Task as BaseTask
from rocketry.core.parameters import BaseArgument, Parameters

class NotSet:
    def __repr__(self):
        return 'NOTSET'

NOTSET = NotSet()

class SimpleArg(BaseArgument):
    """A simple argument.

    Parameters
    ----------
    value : Any
        Value of the argument.

    """
    def __init__(self, value:Any):
        self._value = value

    def get_value(self, task=None, **kwargs) -> Any:
        pass

class Arg(BaseArgument):
    """A simple argument got from the session

    Parameters
    ----------
    value : Any
        Value of the argument.

    """
    def __init__(self, key:Any, default:Union[NotSet, str]=NOTSET):
        self.key = key
        self.default = default

    def get_value(self, task=None, session=None, **kwargs) -> Any:
        pass

    def __str__(self):
        return self.key

    def __repr__(self):
        return f'session.parameters[{repr(self.key)}]'

    def __eq__(self, other):
        if isinstance(other, type(self)):
            return self.key == other.key
        return False

class Session(BaseArgument):
    "An argument that represents the session"

    def __init__(self, default:Union[NotSet, str]=NOTSET):
        self.default = default

    def get_value(self, task=None, session=None, scheduler=None, **kwargs) -> Any:
        pass

    def __repr__(self):
        return 'session'

class Task(BaseArgument):
    "An argument that represents a task"

    def __init__(self, name=None, default:Union[NotSet, str]=NOTSET):
        self.name = name
        self.default = default

    def get_value(self, task=None, session=Session(default=None), **kwargs) -> Any:
        pass

    def __repr__(self):
        return f'Task({repr(self.name) if self.name is not None else ""})'

class Config(BaseArgument):
    "Argument that represents the session config"

    def get_value(self, session=Session(), **kwargs):
        pass

class TaskLogger(BaseArgument):
    "Argument that represents the task logger (adapter)"

    def get_value(self, session=Session(default=None), task=Task(default=None), **kwargs) -> Any:
        pass

class SchedulerLogger(BaseArgument):
    "Argument that represents the scheduler logger"

    def get_value(self, session=Session(default=None), **kwargs) -> Any:
        pass

class Return(BaseArgument):
    """A return argument

    Return is an argument which value represents
    the return of a task.

    Parameters
    ----------
    name : str
        Name of the task which return value the argument
        represents.

    Examples
    --------

    .. code-block:: python

        from rocketry.arguments import Return
        from rocketry.tasks import FuncTask

        # Create a task with a return
        @FuncTask()
        def my_task_1():
            ...
            return data

        @FuncTask(parameters={"myarg": Return('my_task_1')})
        def my_task_2(myarg):
            ...
    """

    def __init__(self, task_name, default:Union[NotSet, str]=NOTSET):
        self.task_name = task_name
        self.default = default

    def get_value(self, task=None, session=None, **kwargs) -> Any:
        pass

    def __repr__(self):
        return f'Return({repr(self.task_name)}{"" if self.default is None else ", default=" + repr(self.default)})'

    def __str__(self):
        return f'Return of {self.task_name!r}'

class FuncArg(BaseArgument):
    """An argument which value is defined by the
    return value of given function.

    Parameters
    ----------
    func : Callable
        Function that is executed and passed as value.
    *args : tuple
        Positional arguments passed to func.
    **kwargs : dict
        Keyword arguments passed to func.

    Examples
    --------

    Simple example:

    .. code-block:: python

        from rocketry.tasks import FuncTask
        from rocketry.arguments import FuncArg

        def my_func():
            ...
            return obj

        @FuncTask(parameters={"my_param": FuncArg(my_func)})
        def my_task(my_param):
            ...

    Example to set to session:

    .. doctest:: funcarg

        >>> from rocketry.arguments import FuncArg

    The ``session.parameters`` were updated.

    .. doctest:: funcarg

        >>> from rocketry import session
        >>> session.parameters
        Parameters(myarg1=FuncArg(myarg1), myarg2=FuncArg(myfunc))
    """
    def __init__(self, __func:Callable, *args, materialize:Optional[Literal['pre', 'post']]=None, **kwargs):
        self.func = __func
        self.materialize = materialize
        self.args = args
        self.kwargs = kwargs

    def get_value(self, **kwargs):
        pass

    def __call__(self, **kwargs):
        param_kwargs = Parameters._from_signature(self.func)
        params = param_kwargs.materialize(**kwargs)
        return self.func(*self.args, **params, **self.kwargs)

    def stage(self, **kwargs):
        pass

    def __repr__(self):
        cls_name = type(self).__name__
        return f'{cls_name}({self.func.__name__})'

class TerminationFlag(BaseArgument):

    def get_value(self, task=None, session=None, terminate_event=None, **kwargs) -> Any:
        pass

    def __repr__(self):
        return 'TerminationFlag()'

    def __str__(self):
        return 'termination flag'

class EnvArg(BaseArgument):
    """Argument that has the value of an environment variable"""

    def __init__(self, var, default:Union[NotSet, str]=NOTSET):
        self.var = var
        self.default = default

    def get_value(self, **kwargs) -> Any:
        pass

class CliArg(BaseArgument):
    """Argument that has the value of a command line argument"""

    cli_args = sys.argv

    def __init__(self, param, default:Union[NotSet, str]=NOTSET):
        self.param = param
        self.default = default

    def get_value(self, **kwargs) -> Any:
        pass

    def _get_arg(self, args:list):
        pass

def argument(**kwargs):
    pass
