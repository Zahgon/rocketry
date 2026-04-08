from rocketry.core.condition.base import BaseCondition
from rocketry.conds import true, false
from ._condition import parse_condition_string
from .utils import ParserPicker

def _parse_condition_string(s:str, **kwargs) -> BaseCondition:
    pass

def _parse_bool(b:bool) -> BaseCondition:
    pass

PARSER = ParserPicker(
    {
        str: _parse_condition_string,
        bool: _parse_bool
    }
)

def parse_condition(conf, **kwargs):
    pass
