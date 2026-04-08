import asyncio
import multiprocessing
from typing import TYPE_CHECKING, Optional
import threading
import time
import sys
import os
import subprocess
import logging
import datetime
import platform
from queue import Empty

from rocketry._base import RedBase
from rocketry.core.condition import BaseCondition, AlwaysFalse
from rocketry.core.task import Task
from rocketry.exc import SchedulerRestart, SchedulerExit, TaskLoggingError, TaskSetupError
from rocketry.core.hook import _Hooker

if TYPE_CHECKING:
    from rocketry import Session

class Scheduler(RedBase):
    """Multiprocessing scheduler

    Parameters
    ----------
    session : rocketry.session.Session, optional
        Session object containing tasks,
        parameters and settings,
        by default None
    max_processes : int, optional
        Maximum number of processes
        allowed to be started,
        by default number of CPUs
    tasks_as_daemon : bool, optional
        Whether process tasks are run
        as daemon (if not specified in
        the task) or not, by default True
    timeout : str, optional
        Timeout of each task if not specified
        in the task itself. Must be timedelta
        string, by default "30 minutes"
    parameters : [type], optional
        Parameters of the session.
        Can also be passed directly to the
        session, by default None
    logger : [type], optional
        [description], by default None
    name : str, optional
        Name of the scheduler, deprecated, by default None
    restarting : str, optional
        How the scheduler is restarted if
        Restart exception is raised, by default
        "replace"
    instant_shutdown : bool, optional
        Whether the scheduler tries to shut down
        as quickly as possible or wait till all
        the tasks have finished, by default False

    Attributes
    ----------
    session : rocketry.session.Session
        Session for which the scheduler is
        for. One session has only one
        scheduler.
    """
    session: 'Session'

    def __init__(self, session=None,
                logger=None, name:str=None):

        # Other
        self.session = session or self.session

        self.name = name if name is not None else id(self) #! TODO Is this needed?
        self.logger = logger


        # Controlling runtime (used by scheduler.disabled)
        self._flag_enabled = threading.Event()
        self._flag_shutdown = threading.Event()
        self._flag_force_exit = threading.Event()
        self._flag_restart = threading.Event()
        self._flag_enabled.set() # Not on hold by default

        # is_alive is used by testing whether the scheduler is
        # still running or not
        self.is_alive = None

        self._log_queue = multiprocessing.Queue(-1)

    @property
    def tasks(self):

        #! TODO: Is this needed?
        pass

    def __call__(self):
        return self.run()

    def run(self):
        pass

    async def serve(self):
        """Start and run the scheduler. Will block till the end of the scheduling
        session."""
        pass

    async def run_cycle(self):
        """Run one round of tasks.

        Each task is inspected and in case their starting condition
        is fulfilled, they are run.  A task can be running once at
        any given time (in other words, multiple paraller execution
        of a single task is not supported at the moment). Tasks that
        are running but their termination condition is fulfilled are
        terminated.
        """
        pass

    def check_shut_cond(self, cond: Optional[BaseCondition]) -> bool:
        # Note that failure in scheduler shut_cond always crashes the system
        pass

    def check_task_cond(self, task:Task):
        pass

    async def run_task(self, task:Task, *args, **kwargs):
        """Run a given task"""
        pass

    async def terminate_all(self, reason:str=None):
        """Terminate all running tasks."""
        pass

    async def terminate_task(self, task, reason=None):
        """Terminate a given task."""
        pass

    def is_task_runnable(self, task:Task):
        """Inspect whether the task should be run."""
        pass

    def handle_logs(self):
        """Handle the status queue and carries the logging on their behalf."""
        pass

    async def _hibernate(self):
        """Go to sleep and wake up when next task can be executed."""
        pass

    async def startup(self):
        """Start up the scheduler.

        Starting up includes setting up attributes and
        running tasks that have ``on_startup`` as ``True``."""
        pass

    def has_free_processors(self) -> bool:
        """Whether the Scheduler has free processors to
        allocate more tasks."""
        pass

    def count_process_tasks_alive(self):
        pass

    @property
    def n_alive(self) -> int:
        """Count of task runs that are alive."""
        pass

    async def run_shutdown_tasks(self):
        # Make sure the tasks run if start_cond not set
        pass

    async def _shut_down_tasks(self, traceback=None, exception=None):
        pass

    async def wait_task_alive(self):
        """Wait till all, especially threading tasks, are finished."""
        pass

    async def shut_down(self, traceback=None, exception=None):
        """Shut down the scheduler.

        Shutting down includes running tasks that have
        ``on_shutdown`` as ``True``, handling the
        shutting down of already running tasks and
        restarting the scheduler in case restart was
        called.

        If non fatal exception was raised and ``instant_shutdown``
        is ``False``, remaining running tasks are waited to finish.
        Else all the tasks are terminated. If ``instant_shutdown``
        is ``True``, the scheduler won't wait for the terminated
        tasks to finish their termination.
        """
        pass

    async def _restart(self):
        """Restart the scheduler by creating a new process
        on the temporary run script where the scheduler's is
        process is started.
        """
        pass

# System control
    @property
    def on_hold(self):
        """bool: If True, the scheduler won't execute new tasks
        till this is set False. Useful to halt task execution in
        a controller task."""
        pass

    @on_hold.setter
    def on_hold(self, value):
        pass

    def set_shut_down(self):
        """Shut down the scheduler. Useful to shut down the
        scheduler in a controller task."""
        pass

# Logging
    @property
    def logger(self):
        pass

    @logger.setter
    def logger(self, logger):
        pass

    def _log_task(self, task, log_method:str, *args, **kwargs):
        pass

    def check_thread_errors(self):
        pass
