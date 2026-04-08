from rocketry.conditions import Any, All, Not
from ..utils.string_parser import InstructionParser
from .condition_item import parse_condition_item

def _flatten(*args, types, with_attr):
    pass
def _parse_any(*args):
    pass

def _parse_all(*args):
    pass

def _parse_not(arg):
    pass

parse_condition_string = InstructionParser(
    parse_condition_item,
    operators=[
        {
            "symbol": "~",
            "func": _parse_not,
            "side": "right",
        },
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
