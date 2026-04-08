
import logging
import warnings
from typing import TYPE_CHECKING, Iterable, Dict, Union

from redbird import BaseRepo
from redbird.logging import RepoHandler

from rocketry.core.utils import is_main_subprocess

if TYPE_CHECKING:
    from rocketry.core import Task

class TaskAdapter(logging.LoggerAdapter):
    """Logging adapter for tasks.

    The adapter includes the name of the given
    task to the log records and allows reading
    the log records if a handler with reading
    capability is found.

    Parameters
    ----------
    logger : logging.Logger
        Logger the TaskAdapter is for.
    task : rocketry.core.Task, str
        Task the adapter is for.
    """
    def __init__(self, logger:logging.Logger, task:Union['Task', str], ignore_warnings=False):
        task_name = task.name if hasattr(task, 'name') else task
        super().__init__(logger, {"task_name": task_name})

        if not ignore_warnings and self.is_readable_unset:
            warnings.warn(f"Logger '{logger.name}' for task '{self.task_name}' does not have ability to be read. Past history of the task cannot be utilized.")

    @staticmethod
    def _modify_record(method, session):
        # Set custom created time to LogRecords
        pass

    def process(self, msg, kwargs):
        ""
        pass

    def filter_by(self, *args, **kwargs):
        "Filter by the repo"
        pass

    def get_records(self, *args, **kwargs) -> Iterable[Dict]:
        r"""Get the log records of the task from the
        handlers of the logger.

        One of the handlers in the logger must
        have one of the methods:

        - read()
        - query(qry)

        Parameters
        ----------
        qry : list of tuples, dict, Expression
            Query expression to filter records
        **kwargs : dict
            Keyword arguments turned to a query (if qry is None)

        """
        pass

    def set_repo(self, repo:BaseRepo):
        "Delete existing repo and create new"
        pass

    def _delete_repo(self):
        pass

    def _get_repo(self) -> BaseRepo:
        "Get repository where the log records are stored"
        pass

    def get_latest(self, action:str=None) -> dict:
        """Get latest log record. Note that this
        is in the same order as in which the
        handler(s) return the log records.

        Parameters
        ----------
        action : str
            Filtering with latest action of this
            type.
        """
        pass

# For some reason the logging.Adapter is missing some
# methods that are on logging.Logger
    def handle(self, *args, **kwargs):
        "See `Logger.handle <https://docs.python.org/3/library/logging.html#logging.Logger.handle>`_"
        pass

    def addHandler(self, *args, **kwargs):
        "See `Logger.addHandler <https://docs.python.org/3/library/logging.html#logging.Logger.addHandler>`_"
        pass

    @property
    def handlers(self):
        pass

    def __eq__(self, o: object) -> bool:
        is_same_type = isinstance(self, type(o))
        has_same_logger = self.logger == o.logger
        has_same_task_name = self.extra['task_name'] == o.extra['task_name']
        return is_same_type and has_same_logger and has_same_task_name

    @property
    def task_name(self):
        pass

    @property
    def is_readable(self):
        "bool: Whether the logger is also readable"
        pass

    @property
    def is_readable_unset(self):
        "bool: Whether the logger is for main process"
        pass
