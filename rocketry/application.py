import logging
from typing import List, Optional, Pattern, Union
import warnings

from redbird import BaseRepo
from redbird.logging import RepoHandler
from redbird.repos import MemoryRepo
from rocketry.log.log_record import LogRecord

from rocketry.conditions import FuncCond
from rocketry.parameters import FuncParam
from rocketry import Session

class _AppMixin:

    session: Session

    def task(self, start_cond=None, name=None, **kwargs):
        "Create a task"
        pass

    def param(self, name:Optional[str]=None):
        "Set one session parameter (decorator)"
        return FuncParam(name, session=self.session)

    def cond(self, syntax: Union[str, Pattern, List[Union[str, Pattern]]]=None):
        "Create a condition (decorator)"
        pass

    def params(self, **kwargs):
        "Set session parameters"
        pass

    def include_grouper(self, group:'Grouper'):
        pass

class Rocketry(_AppMixin):
    """Rocketry scheduling application"""

    def __init__(self, session:Session=None, logger_repo:Optional[BaseRepo]=None, **kwargs):

        self.session = session if session is not None else Session(**kwargs)

        logger = logging.getLogger(self.session.config.task_logger_basename)
        logger.setLevel(logging.INFO)

        self._set_logger_with_repo(logger_repo)

    def run(self, debug=False):
        "Run the scheduler"
        pass

    async def serve(self, debug=False):
        "Run the scheduler"
        pass

    def set_logger(self):
        pass

    def _get_task_logger(self):
        pass

    def _set_logger_with_repo(self, repo):
        pass

    def setup(self, func=None):
        pass

class Grouper(_AppMixin):

    def __init__(self, prefix:str=None, start_cond=None, execution=None):
        self.prefix = prefix
        self.start_cond = start_cond
        self.execution = execution

        # task_execution here should not matter
        self.session = Session(execution="async")
