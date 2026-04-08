import asyncio
from dataclasses import dataclass
import inspect
from pickle import PicklingError
import sys
import time
import datetime
import logging
import platform
from types import FunctionType, TracebackType
import warnings
from copy import copy
from abc import abstractmethod
import multiprocessing
import threading
from queue import Empty
from typing import TYPE_CHECKING, Any, Callable, ClassVar, List, Dict, Type, Union, Tuple, Optional
try:
    from typing import Literal
except ImportError: # pragma: no cover
    from typing_extensions import Literal

from pydantic import BaseModel, Field, PrivateAttr, validator

from rocketry._base import RedBase
from rocketry.core.condition import BaseCondition, AlwaysFalse, All
from rocketry.core.time import TimePeriod
from rocketry.core.parameters import Parameters
from rocketry.core.log import TaskAdapter
from rocketry.pybox.time import to_timedelta
from rocketry.core.utils import is_pickleable, filter_keyword_args, is_main_subprocess
from rocketry.exc import SchedulerRestart, SchedulerExit, TaskInactionException, TaskTerminationException, TaskLoggingError, TaskSetupError
from rocketry.core.hook import _Hooker
from rocketry.log import QueueHandler

if TYPE_CHECKING:
    from rocketry import Session
    from rocketry.core.parameters import BaseArgument

_IS_WINDOWS = platform.system()

def _create_session():
    # To avoid circular imports
    pass

@dataclass
class TaskRun:

    start: float
    task: Union[asyncio.Task, threading.Thread, multiprocessing.Process, None]
    run_id: str = None

    # Thread related
    event_terminate: Optional[threading.Event] = None
    event_running: Optional[threading.Event] = None
    exception: Exception = None

    def is_alive(self) -> bool:
        pass

    async def terminate(self):
        pass

    @property
    def is_main(self) -> bool:
        pass

    @property
    def is_process(self) -> bool:
        pass

    @property
    def is_async(self) -> bool:
        pass

    @property
    def is_thread(self) -> bool:
        pass

class Task(RedBase, BaseModel):
    """Base class for Tasks.

    A task can be a function, command or other procedure that
    does a specific thing. A task can be parametrized by supplying
    session level parameters or parameters on task basis.


    Parameters
    ----------
    name : str, optional
        Name of the task. Ideally, all tasks
        should have unique name. If None, the
        return value of Task.get_default_name()
        is used instead.
    description : str, optional
        Description of the task. This is purely
        for task documentation purpose.
    start_cond : BaseCondition, optional
        Condition that when True the task
        is to be started, by default AlwaysFalse()
    end_cond : BaseCondition, optional
        Condition that when True the task
        will be terminated. Only works for for
        tasks with execution='process' or 'thread'
        if thread termination is implemented in
        the task, by default AlwaysFalse()
    execution : str, {'main', 'thread', 'process'}, default='process'
        How the task is executed. Allowed values
        'main' (run on main thread & process),
        'thread' (run on another thread) and
        'process' (run on another process).
    parameters : Parameters, optional
        Parameters set specifically to the task,
        by default None
    disabled : bool
        If True, the task is not allowed to be run
        regardless of the start_cond,
        by default False
    force_run : bool
        If True, the task will be run once
        regardless of the start_cond,
        by default True
    on_startup : bool
        Run the task on the startup sequence of
        the Scheduler, by default False
    on_shutdown : bool
        Run the task on the shutdown sequence of
        the Scheduler, by default False
    priority : int, optional
        Priority of the task. Higher priority
        tasks are first inspected whether they
        can be executed. Can be any numeric value.
        Setup tasks are recommended to have priority
        >= 40 if they require loaded tasks,
        >= 50 if they require loaded extensions.
        By default 0
    timeout : str, int, timedelta, optional
        If the task has not run in given timeout
        the task will be terminated. Only applicable
        for tasks with execution='process' or
        with execution='thread'.
    daemon : Bool, optional
        Whether run the task as daemon process
        or not. Only applicable for execution='process',
        by default use Scheduler default
    on_exists : str
        What to do if the name of the task already
        exists in the session, options: 'raise',
        'ignore', 'replace', by default use session
        configuration
    logger : str, logger.Logger, optional
        Logger of the task. Typically not needed
        to be set.
    session : rocketry.session.Session, optional
        Session the task is binded to.


    Attributes
    ----------
    session : rocketry.session.Session
        Session the task is binded to.
    logger : TaskAdapter
        Logger of the task. Access the
        log records using task.logger.get_records()


    Examples
    --------
    Minimum example:

    >>> from rocketry.core import Task
    >>> class MyTask(Task):
    ...     def execute(self):
    ...         ... # What the task does.
    ...         return ...

    """
    class Config:
        arbitrary_types_allowed= True
        underscore_attrs_are_private = True
        validate_assignment = True
        json_encoders = {
            Parameters: lambda v: v.to_json(),
            'BaseCondition': lambda v: str(v),
            FunctionType: lambda v: v.__name__,
            'Session': lambda v: id(v),
        }


    session: 'Session' = Field()

    # Class
    permanent: bool = False # Whether the task is not meant to finish (Ie. RestAPI)
    _actions: ClassVar[Tuple] = ("run", "fail", "success", "inaction", "terminate", None, "crash")
    fmt_log_message: str = r"Task '{task}' status: '{action}'"

    daemon: Optional[bool]
    batches: List[Parameters] = Field(
        default_factory=list,
        description="Run batches (parameters). If not empty, run is triggered regardless of starting condition"
    )

    # Instance
    name: Optional[str] = Field(description="Name of the task. Must be unique")
    description: Optional[str] = Field(description="Description of the task for documentation")
    logger_name: Optional[str] = Field(description="Logger name to be used in logging the task records")
    execution: Optional[Literal['main', 'async', 'thread', 'process']]
    priority: int = 0
    disabled: bool = False
    force_run: bool = False
    force_termination: bool = False
    status: Optional[Literal['run', 'fail', 'success', 'terminate', 'inaction', 'crash']] = Field(description="Latest status of the task")
    timeout: Optional[datetime.timedelta]

    parameters: Parameters = Parameters()

    start_cond: Optional[BaseCondition] = AlwaysFalse() #! TODO: Create get_start_cond so that this could also be as string (lazily parsed)
    end_cond: Optional[BaseCondition] = AlwaysFalse()

    multilaunch: Optional[bool] = None
    on_startup: bool = False
    on_shutdown: bool = False
    func_run_id: Callable = None

    _last_run: Optional[float]
    _last_success: Optional[float]
    _last_fail: Optional[float]
    _last_terminate: Optional[float]
    _last_inaction: Optional[float]
    _last_crash: Optional[float]

    _run_stack: List[TaskRun] = PrivateAttr(default_factory=list)
    _lock: Optional[Type] = PrivateAttr(default=None)
    _main_alive: bool = PrivateAttr(default=False)

    _mark_running = False

    @validator('start_cond', pre=True)
    def parse_start_cond(cls, value, values):
        pass

    @validator('end_cond', pre=True)
    def parse_end_cond(cls, value, values):
        pass

    @validator('logger_name', pre=True, always=True)
    def parse_logger_name(cls, value, values):
        pass

    @validator('timeout', pre=True, always=True)
    def parse_timeout(cls, value, values):
        pass

    @property
    def logger(self):
        pass

    def __init__(self, **kwargs):

        hooker = _Hooker(self.session.hooks.task_init)
        hooker.prerun(task=self)

        if kwargs.get("session") is None:
            warnings.warn("Task's session not defined. Creating new.", UserWarning)
            kwargs['session'] = _create_session()
        kwargs['name'] = self._get_name(**kwargs)

        if "permanent_task" in kwargs:
            warnings.warn(
                "Argument 'permanent_task' is deprecated. "
                "Please use 'permanent'.",
                DeprecationWarning
            )
            kwargs['permanent'] = kwargs.pop("permanent_task")

        super().__init__(**kwargs)

        # Set default readable logger if missing
        self.session._check_readable_logger()

        self.register()
        self._init_cache()
        
        # Hooks
        hooker.postrun()

    def _get_name(self, name=None, **kwargs):
        pass

    @validator('name', pre=True)
    def parse_name(cls, value, values):
        pass

    @validator('name', pre=False)
    def validate_name(cls, value, values):
        pass

    @validator('parameters', pre=True)
    def parse_parameters(cls, value):
        pass

    @validator('force_run', pre=False)
    def parse_force_run(cls, value, values):
        pass

    def __hash__(self):
        return id(self)

    def run(self, _params:Union[Parameters, Dict]=None, **kwargs):
        """Set the task running (with given parameters)

        Creates a run batch that will set the task running
        once. Given parameters are only used once. Can be
        called multiple times to put the task running multiple
        times.


        Parameters
        ----------
        _params : dict, Parameters, optional
            Parameters for the batch
        **kwargs
            Parameters for the batch
        """
        pass

    def delete(self):
        """Delete the task from the session.
        Overried if needed additional cleaning."""
        pass

    def terminate(self):
        "Terminate the task"
        pass

# Inspection

    @property
    def is_running(self):
        """bool: Whether the task is currently running or not."""
        pass

    def is_alive(self) -> bool:
        """Whether the task is alive: check if the task has a live process or thread."""
        pass

    @property
    def n_alive(self) -> int:
        """int: Number of parallel runs alive."""
        pass

# Task Execution

    def __call__(self, *args, **kwargs):
        "Run sync"
        self.start(*args, **kwargs)

    def start(self, *args, **kwargs):
        pass

    async def start_async(self, params:Union[dict, Parameters]=None, **kwargs):
        """Execute the task. Creates a new process
        (if execution='process'), a new thread
        (if execution='thread') or blocks and
        runs till the task is completed (if
        execution='main').

        Parameters
        ----------
        params : dict, Parameters, optional
            Extra parameters for the task. Also
            the session parameters, task parameters
            and extra parameters are acquired, by default None
        """
        pass

    def __bool__(self):
        return self.is_runnable()

    def is_runnable(self):
        """Check whether the task can be run or not.

        If force_run is True, the task can be run regardless.
        If disabled is True, the task is prevented to be run
        (unless force_true=True).
        If neither of the previous, the start_cond is inspected
        and if it is True, the task can be run.
        """
        pass

    def run_as_main(self, params:Parameters):
        pass

    def _run_as_main(self, **kwargs):
        pass

    async def _run_as_async(self, params:Parameters, direct_params:Parameters, task_run:TaskRun, execution=None, **kwargs):
        """Run the task on the current thread and process"""
        pass

    def run_as_thread(self, params:Parameters, direct_params, task_run:TaskRun, **kwargs):
        """Create a new thread and run the task on that."""
        pass

    def _run_as_thread(self, params:Parameters, direct_params:Parameters, task_run:TaskRun=None):
        """Running the task in a new thread. This method should only
        be run by the new thread."""
        pass

            # We cannot rely the exception to main thread here
            # thus we supress to prevent unnecessary warnings.

    def run_as_process(self, params:Parameters, direct_params:Parameters, task_run:TaskRun, daemon=None, log_queue: multiprocessing.Queue=None):
        """Create a new process and run the task on that."""
        pass

    def _run_as_process(self, params:Parameters, direct_params:Parameters, task_run, queue, config, exec_hooks):
        """Running the task in a new process. This method should only
        be run by the new process."""
        pass

    def get_extra_params(self, params:Parameters, execution:str, **kwargs) -> Parameters:
        """Get additional parameters

        Returns
        -------
        Parameters
            Additional parameters
        """
        pass

    def _get_direct_params(self):
        pass

    def get_task_params(self):
        "Get parameters passed to the task"
        pass

    def prefilter_params(self, params:Parameters):
        """Pre filter the parameters.

        This method filters the task parameters before
        a thread or a process is created. This method
        always called in the main process and in the
        main thread. Therefore, one can filter here the
        parameters that are problematic to pass to a
        thread or process.

        Parameters
        ----------
        params : rocketry.core.Parameters

        Returns
        -------
        Parameters : dict, rocketry.core.Parameters
            Filtered parameters.
        """
        pass

    def postfilter_params(self, params:Parameters):
        """Post filter the parameters.

        This method filters the task parameters after
        a thread or a process is created. This method
        called in the child process, if ``execution='process'``,
        or in the child thread ``execution='thread'``.
        For ``execution='main'``, overriding this method
        does not have much impact over overriding
        ``prefilter_params``.

        Parameters
        ----------
        params : rocketry.core.Parameters

        Returns
        -------
        Parameters : dict, rocketry.core.Parameters
            Filtered parameters.
        """
        pass

    @abstractmethod
    def execute(self, *args, **kwargs):
        """Run the actual task. Override this.

        Parameters are materialized to keyword arguments.
        """
        raise NotImplementedError(f"Method 'execute' not implemented to {type(self)}.")

    def process_failure(self, exc_type:Type[Exception], exc_val:Exception, exc_tb:TracebackType):
        """This method is executed after a failure of the task.
        Override if needed.

        Parameters
        ----------
        exc_type : subclass of Exception
            Type of the occurred exception that caused the failure.
        exc_val : Exception
            Exception that caused the failure.
        exc_type : Traceback object
            Traceback of the failure exception.
        """
        pass

    def process_success(self, output:Any):
        """This method is executed after a success of the task.
        Override if needed.

        Parameters
        ----------
        output : Any
            Return value of the task.
        """
        pass

    def process_finish(self, status:str):
        """This method is executed after finishing the task.
        Override if needed.

        Parameters
        ----------
        status : str {'succeeded', 'failed', 'termination', 'inaction'}
            How the task finished.
        """
        pass

    def register(self):
        pass

    def _init_cache(self):
        pass

    def set_cached(self):
        "Update cached statuses"
        pass

    def get_default_name(self, **kwargs):
        """Create a name for the task when name was not passed to initiation of
        the task. Override this method."""
        raise NotImplementedError(f"Method 'get_default_name' not implemented to {type(self)}")

    def get_run_id(self, run, params=None):
        pass

    def is_alive_as_main(self) -> bool:
        pass

    def is_alive_as_async(self) -> bool:
        pass

    def is_alive_as_thread(self) -> bool:
        """Whether the task has a live thread."""
        pass

    def is_alive_as_process(self) -> bool:
        """Whether the task has a live process."""
        pass

    def count_processes_taken(self) -> int:
        """Count number of processes the task takes"""
        pass

    async def _check_termination(self):
        "Terminate task if can"
        pass

    def _clean_run_stack(self):
        "Remove dead runs from run stack"
        pass

    def _check_exceptions(self):
        pass

    async def _terminate_all(self, reason=None):
        "Terminate the whole run stack"
        pass
        #self._run_stack = [] # Does not work with threads

    async def _terminate_run(self, run:TaskRun, reason=None):
        "Terminate the whole run stack"
        pass

# Logging
    def _lock_to_run_log(self, log_queue):
        "Handle next run log to make sure the task started running before continuing (otherwise may cause accidential multiple launches)"
        pass

    def log_running(self, task_run:TaskRun=None):
        """Make a log that the task is currently running."""
        pass

    def log_failure(self, task_run:TaskRun=None):
        """Log that the task failed."""
        pass

    def log_success(self, return_value=None, task_run:TaskRun=None):
        """Make a log that the task succeeded."""
        pass
        #self.status = "success"

    def log_termination(self, reason=None, task_run:TaskRun=None):
        """Make a log that the task was terminated."""
        pass

    def log_inaction(self, task_run:TaskRun=None):
        """Make a log that the task did nothing."""
        pass

    def log_crash(self, task_run:TaskRun=None):
        """Make a log that the task had previously crashed"""
        pass

    def log_record(self, record:logging.LogRecord):
        """Log the record with the logger of the task.
        Also sets the status according to the record.
        """
        pass

    def get_status(self) -> Literal['run', 'fail', 'success', 'terminate', 'inaction', None]:
        """Get latest status of the task."""
        pass

    def _set_status(self, action, task_run:TaskRun=None, message=None, return_value=None):
        pass

    def get_last_success(self) -> datetime.datetime:
        """Get the lastest timestamp when the task succeeded."""
        pass

    def get_last_fail(self) -> datetime.datetime:
        """Get the lastest timestamp when the task failed."""
        pass

    def get_last_run(self) -> datetime.datetime:
        """Get the lastest timestamp when the task ran."""
        pass

    def get_last_terminate(self) -> datetime.datetime:
        """Get the lastest timestamp when the task terminated."""
        pass

    def get_last_inaction(self) -> datetime.datetime:
        """Get the lastest timestamp when the task inacted."""
        pass

    def get_last_crash(self) -> datetime.datetime:
        """Get the lastest timestamp when the task inacted."""
        pass

    def get_execution(self) -> str:
        pass

    def _get_last_action(self, action:str, from_logs=None, logger=None) -> float:
        pass

    def _get_last_action_from_log(self, action, logger=None):
        """Get last action timestamp from log"""
        pass

    def __getstate__(self):

        # # capture what is normally pickled
        # state = self.__dict__.copy()
        #
        # # remove unpicklable
        # # TODO: Include conditions by enforcing tasks are passed to the conditions as names
        # state['_logger'] = None
        # state['_start_cond'] = None
        # state['_end_cond'] = None
        # #state["_process"] = None # If If execution == "process"
        # #state["_thread"] = None # If execution == "thread"
        #
        # state["_lock"] = None # Process task cannot lock anything anyways

        # capture what is normally pickled
        state = super().__getstate__()
        #state['__dict__'] = state['__dict__'].copy()

        # remove unpicklable
        state['__private_attribute_values__'] = state['__private_attribute_values__'].copy()
        priv_attrs = state['__private_attribute_values__']
        priv_attrs['_lock'] = None
        priv_attrs['_process'] = None
        priv_attrs['_thread'] = None
        priv_attrs['_run_stack'] = None

        # We also get rid of the conditions as if there is a task
        # containing an attr that cannot be pickled (like FuncTask
        # containing lambda function but ran as main/thread), we
        # would face sudden crash.
        state['__dict__'] = state['__dict__'].copy()
        dict_state = state['__dict__']
        dict_state['start_cond'] = None
        dict_state['end_cond'] = None

        # Removing possibly unpicklable manually. There is a problem in Pydantic
        # and for some reason it does not use Session's pickling
        dict_state['parameters'] = Parameters()
        dict_state['session'] = dict_state['session']._copy_pickle()

        if not is_pickleable(state):
            if self._mark_running:
                # When this block might get executed?
                #   - If FuncTask func is non-picklable
                #       - There is another func with same name in the file
                #       - The function is lambda or decorated func
                unpicklable = {key: val for key, val in state.items() if not is_pickleable(val)}
                self.log_running()
                self.logger.critical(f"Task '{self.name}' crashed in pickling. Cannot pickle: {unpicklable}", extra={"action": "fail", "task_name": self.name})
                raise PicklingError(f"Task {self.name} could not be pickled. Cannot pickle: {unpicklable}")
            # Is pickled by something else than task execution
            return state

        # what we return here will be stored in the pickle
        return state

    def _handle_return(self, value):
        "Handle the return value (ie. store to parameters)"
        pass

    def _get_hooks(self, name:str):
        pass

# Other
    @property
    def period(self) -> TimePeriod:
        """TimePeriod: Time period in which the task runs

        Note that this should not be considered as absolute truth but
        as a best estimate.
        """
        pass

    @property
    def lock(self):
        # Lock is private in a sense that we want to hide it from
        # the model (if put to dict etc.) but public in a sense
        # that the user should be allowed to interact with it
        pass

    @property
    def last_run(self):
        pass

    @property
    def last_success(self):
        pass

    @property
    def last_fail(self):
        pass

    @property
    def last_terminate(self):
        pass

    @property
    def last_crash(self):
        pass

    @property
    def last_inaction(self):
        pass

    def json(self, **kwargs):
        pass
