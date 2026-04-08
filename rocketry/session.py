"""
Utilities for getting information
about the scehuler/task/parameters etc.
"""

from copy import copy
import datetime
import logging
from multiprocessing import cpu_count
import time
import threading
import warnings

from itertools import chain
from typing import TYPE_CHECKING, Callable, ClassVar, Iterable, Dict, List, Optional, Set, Tuple, Type, Union
from pydantic import BaseModel, root_validator, validator
from rocketry.pybox.time import to_timedelta
from rocketry.log.defaults import create_default_handler
from rocketry._base import RedBase
from rocketry.tasks.run_id import uuid

try:
    from typing import Literal
except ImportError: # pragma: no cover
    from typing_extensions import Literal


if TYPE_CHECKING:
    from rocketry.core.log import TaskAdapter
    from rocketry.parse import StaticParser
    from rocketry.core import (
        Task,
        Scheduler,
        BaseCondition,
        Parameters,
        BaseArgument,
        TimePeriod
    )



class Config(BaseModel):
    class Config:
        validate_assignment = True
        arbitrary_types_allowed = True

    # Fields
    use_instance_naming: bool = False
    task_priority: int = 0
    execution: Optional[str] = None
    task_pre_exist: str = 'raise'
    force_status_from_logs: bool = False # Force to check status from logs every time (slow but robust)

    task_logger_basename: str = "rocketry.task"
    scheduler_logger_basename: str = "rocketry.scheduler"

    silence_task_prerun: bool = False # Whether to silence errors occurred in setting a task to run
    silence_task_logging: bool = False # Whether to silence errors occurred in logging a task
    silence_cond_check: bool = False # Whether to silence errors occurred in checking conditions
    cycle_sleep: Optional[float] = 0.1
    debug: bool = False

    multilaunch: bool = False
    func_run_id: Callable = uuid
    max_process_count = cpu_count()
    tasks_as_daemon: bool = True
    restarting: str = 'replace'
    instant_shutdown: bool = False

    timeout: datetime.timedelta = datetime.timedelta(minutes=30)
    shut_cond: Optional['BaseCondition'] = None
    cls_lock: Type = threading.Lock

    param_materialize:Literal['pre', 'post'] = 'post'

    timezone: Optional[datetime.tzinfo] = None
    time_func: Callable = None

    @validator('execution', pre=True, always=True)
    def parse_task_execution(cls, value):
        pass

    @validator('shut_cond', pre=True)
    def parse_shut_cond(cls, value):
        pass

    @validator('timeout', pre=True, always=True)
    def parse_timeout(cls, value):
        pass

    @property
    def task_execution(self):
        pass

    @root_validator(pre=True)
    def set_deprecated(cls, values):
        pass

class Hooks(BaseModel):
    task_init: List[Callable] = []
    task_execute: List[Callable] = []

    scheduler_startup: List[Callable] = []
    scheduler_cycle: List[Callable] = []
    scheduler_shutdown: List[Callable] = []

class Session(RedBase):
    """Collection of the scheduler objects.

    Parameters
    ----------

    config : dict, optional
        Central configuration for defining behaviour
        of different object and classes in the session.
    tasks : Dict[str, rocketry.core.Task], optional
        Tasks of the session. Can be formed later.
    parameters : parameter-like, optional
        Session level parameters.
    scheme : str or list, optional
        Premade scheme(s) to use to set up logging,
        parameters, setup tasks etc.
    as_default : bool, default=True
        Whether to set the session as default for next
        tasks etc. that don't have session
        specified.
    kwds_scheduler : dict, optional
        Keyword arguments passed to
        :py:class:`rocketry.core.Scheduler`.
    delete_existing_loggers : bool, default=False
        If True, deletes the loggers that already existed
        for the task logger basename.

    Attributes
    ----------
    config : dict
        Central configuration for defining behaviour
        of different object and classes in the session.
    scheduler : Scheduler
        Scheduler of the session.
    delete_existing_loggers : bool
        If True, all loggers that match the
        session.config.basename are deleted (by
        default, deletes loggers starting with
        'rocketry.task').

    """
    config: Config
    class Config:
        arbitrary_types_allowed = True

    tasks: Set['Task']
    hooks: Hooks
    parameters: 'Parameters'
    _scheduler: 'Scheduler'

    _time_parsers: ClassVar[Dict] = {}
    _cls_cond_parsers: ClassVar[Dict] = {} # Default condition parsers

    def _get_parameters(self, value):
        pass

    def _get_config(self, value, kwargs):
        pass

    @staticmethod
    def _get_task_name(task):
        pass

    def __init__(self, config=None, parameters=None, delete_existing_loggers=False, **kwargs):
        from rocketry.core import Scheduler
        self.config = self._get_config(config, kwargs)
        self.parameters = self._get_parameters(parameters)
        self.scheduler = Scheduler(self)
        self.tasks = set()
        self.hooks = Hooks()
        self.returns = self._get_parameters(None)
        self._cond_parsers = self._cls_cond_parsers.copy()
        self._cond_cache: Dict = {} # Cached by CondParser to speed up expensive conditions
        self._cond_states = {} # Used by FuncConds to relay condiiton states to conditions
        if delete_existing_loggers:
            self.delete_task_loggers()

    def __getitem__(self, task:Union['Task', str]):
        "Get a task from the session"
        task_name = self._get_task_name(task)
        for task in self.tasks:
            if task.name == task_name:
                return task
        raise KeyError(f"Task '{task_name}' not found")

    def __contains__(self, task: Union['Task', str]):
        "Check if task is in session"
        try:
            self[task]
        except KeyError:
            return False
        else:
            return True

    def start(self):
        """Start the scheduling session.

        Will block and wait till the scheduler finishes
        if there is a shut condition."""
        pass

    async def serve(self):
        """Start the scheduling session using async.

        Will block and wait till the scheduler finishes
        if there is a shut condition."""
        pass

    def run(self, *task_names:str, execution=None, obey_cond=False):
        """Run specific task(s) manually.

        This method starts up the scheduler but only the given
        task is run. Useful to manually run a task while using
        the setup/teardown and parameters of the session and
        scheduler.

        Parameters
        ----------
        *task_names : variable length str args
            Names of the tasks to run.
        execution : str
            Execution method for all of the tasks.
            By default, whatever set to each task
        obey_cond : bool
            Whether to obey the ``start_cond`` or
            force a run regardless. By default, False

        .. warning::

            This is not meant to be called by tasks or the system
            itself. Just to run specific tasks when the system itself
            is not running.
        """
        pass

    def restart(self):
        """Restart the scheduler

        The restart is not instantenous and
        will occur after the scheduler finishes
        checking one cycle of tasks."""
        pass

    def shutdown(self):
        """Shut down the scheduler

        The shut down is not instantenous and
        will occur after the scheduler finishes
        checking one cycle of tasks."""
        pass

    def shut_down(self, force=None):
        """Shut down the scheduler"""
        pass

    def _set_configs(self):
        pass

    def _check_readable_logger(self):
        pass

    def _wrap_log_record_creation(self, logger=None):
        # Make
        pass

    def get_tasks(self) -> list:
        """Get session tasks as list.

        Returns
        -------
        list[rocketry.core.Task]
            List of tasks in the session.
        """
        pass

    def get_task(self, task):
        pass

    def get_cond_parsers(self):
        "Used by the actual string condition parser"
        pass

    def create_task(self, *, command=None, path=None, **kwargs):
        "Create a task and put it to the session"
        pass

    def add_task(self, task: 'Task'):
        "Add the task to the session"
        pass

    def remove_task(self, task: Union['Task', str]):
        pass

    def task_exists(self, task: 'Task'):
        pass

    def get_repo(self):
        "Get log repo where the task logs are stored"
        pass

    def get_task_loggers(self, with_adapters=True) -> Dict[str, Union['TaskAdapter', logging.Logger]]:
        """Get task logger(s) from the session.

        Parameters
        ----------
        with_adapters : bool, optional
            Whether get the loggers wrapped to
            rocketry.core.log.TaskAdapter, by default True

        Returns
        -------
        Dict[str, Union[TaskAdapter, logging.Logger]]
            Dictionary of the loggers (or adapters)
            in which the key is the logger name.
            Placeholders and loggers built for parallelized
            tasks are ignored.
        """
        pass

# Log data
    def get_task_log(self, *args, **kwargs) -> Iterable[Dict]:
        """Get task log records from all of the
        readable handlers in the session.

        Parameters
        ----------
        **kwargs : dict
            Query parameters passed to
            rocketry.core.log.TaskAdapter.get_records

        Returns
        -------
        Iterable[Dict]
            Generator of the task log records.
        """
        pass

    def delete_task_loggers(self):
        """Delete the previous loggers from task logger"""
        pass

    def clear(self):
        """Clear tasks, parameters etc. of the session"""
        pass

    def __getstate__(self):
        # NOTE: When a process task is executed, it will pickle
        # the task.session. Therefore removing unpicklable here.
        state = self.__dict__.copy()
        state["tasks"] = set()
        state["_cond_cache"] = None
        state["_cond_parsers"] = None
        state["session"] = None
        #state["parameters"] = None
        state['scheduler'] = None
        return state

    def _copy_pickle(self):
        # Copy and remove typically unpicklable attrs.
        # Used when creating a child process
        pass

    @property
    def env(self):
        "Shorthand for parameter 'env'"
        pass

    @env.setter
    def env(self, value):
        "Shorthand for parameter 'env'"
        pass

    def set_as_default(self):
        """Set this session as the default session for
        next tasks, conditions and schedulers that
        are created.
        """

        RedBase.session = self

        import rocketry
        rocketry.session = self

    def hook_startup(self):
        pass

    def hook_shutdown(self):
        pass

    def hook_scheduler_cycle(self):
        pass

    def hook_task_init(self):
        pass

    def hook_task_execute(self):
        pass

    def get_current_time(self) -> datetime.datetime:
        """Get measurement of time as datetime

        This method is used internally thoroughout
        the package.
        """
        pass

    def get_time(self) -> float:
        pass

    def _get_datetime_now(self):
        pass

    def _format_timestamp(self, dt:float):
        pass
