from rocketry.core.time import Any, All
from ..utils.string_parser import InstructionParser
from .time_item import parse_time_item

def _flatten(*args, types, with_attr):
    pass

def _parse_any(*args):
    pass

def _parse_all(*args):
    pass

parse_time_string = InstructionParser(
    parse_time_item,
    operators=[
        {
            "symbol": "&",
            "func": _parse_all,
            "side": "both",
        },
        {
            "symbol": "|",
            "func": _parse_any,
            "side": "both",
        },
    ]
)
