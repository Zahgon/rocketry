from functools import partial
import re

from typing import Callable, Dict, List

from rocketry.pybox.string.parse import ClosureParser
from rocketry.pybox.container.visitor import Visitor


class InstructionParser:

    def __init__(self, item_parser:Callable, operators:List[Dict[str, Callable]]):
        self.item_parser = item_parser

        self.operators = operators
        self.symbols = set(oper["symbol"] for oper in operators)

    def __call__(self, s:str, **kwargs):
        """Parse a string to condition. Allows logical operators.

        Reserved keywords:
            "&" : and operator
            "|" : or operator
            "~" : not operator
            "(" : opening closure
            ")" : closing closure

        These characters cannot be found in
        individual condition parsing (ie.
        in the names of tasks).
        """
        p = ClosureParser()
        v = Visitor(visit_types=(list,))

        # 1. Split closures
        l = p.to_list(s)

        # 2. Split operations
        v.assign_elements(l, self._split_operations)

        # 2a. Remove extra tuples
        v.apply(l, _flatten_tuples)

        v.assign_elements(l, partial(self._parse, **kwargs))

        e = v.reduce(l, self._assemble)
        return e

    def _parse(self, __s:tuple, **kwargs):
        pass

    def _assemble(self, *s:tuple):

        pass

    def _assemble_oper(self, s:list, oper_str:str, oper_func:Callable, side="both"):
        pass

    @staticmethod
    def _contains_operator(s:list, oper_str:str):
        pass

    @staticmethod
    def _index(s:list, items:list):
        "Get "
        pass

    def _split_operations(self, s:str):
        # The following are considered as reserved operators
        #   "&" : and operator
        #   "|" : or operator
        #   "~" : not operator
        pass


def _flatten_tuples(cont):

    pass


# Conditions
