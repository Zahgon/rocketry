from typing import Iterable, Iterator
import datetime

from rocketry.pybox.time.convert import to_datetime

class QueryBase:

    def _get_value(self, item:dict, oper):
        pass

    def filter(self, data:Iterable[dict]) -> Iterator[dict]:
        "Filter iterable of dicts"
        pass

    def to_pykwargs(self):
        """Put the query to simple Python keyword representation"""
        pass


class Key(QueryBase):
    """Key of a data dictionary"""
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return Equal(self, other)

    def __ne__(self, other):
        return NotEqual(self, other)

    def __gt__(self, other):
        return Greater(self, other)

    def __lt__(self, other):
        return Less(self, other)

    def __ge__(self, other):
        return GreaterEqual(self, other)

    def __le__(self, other):
        return LessEqual(self, other)

    def __repr__(self):
        return f'Key({repr(self.name)})'

    def __str__(self):
        return f'<{self.name}>'

    def get_value(self, d:dict):
        pass

class Expression(QueryBase):
    """Base class for query expressions"""
    def __and__(self, other):
        if not isinstance(self, All):
            self = (self,)
        if not isinstance(other, All):
            other = (other,)
        return All(*self, *other)

    def __or__(self, other):
        if not isinstance(self, Any):
            self = (self,)
        if not isinstance(other, Any):
            other = (other,)
        return Any(*self, *other)

    def __invert__(self):
        return Not(self)

    def _to_comparable(self, left, right):
        pass

class All(Expression):

    def __init__(self, *args):
        self.args = args

    def match(self, item:dict):
        pass

    def __iter__(self):
        return iter(self.args)

    def __repr__(self):
        str_args = ', '.join(repr(arg) for arg in self.args)
        return f'{type(self).__name__}({str_args})'

    def __str__(self):
        return '(' + ' & '.join(str(arg) for arg in self.args) + ')'

class Any(Expression):

    def __init__(self, *args):
        self.args = args

    def match(self, item:dict):
        pass

    def __iter__(self):
        return iter(self.args)

    def __str__(self):
        return '(' + ' | '.join(str(arg) for arg in self.args) + ')'

class Not(Expression):

    def __init__(self, right):
        self.right = right

    def match(self, item:dict):
        pass

    def __str__(self):
        return f'~{self.right}'


class Equal(Expression):

    def __init__(self, left, right):
        self.left = left
        self.right = right

    def match(self, item:dict):
        pass

    def __str__(self):
        left, right = self.left, self.right
        left = repr(left) if isinstance(left, str) else str(left)
        right = repr(right) if isinstance(right, str) else str(right)
        return '(' + f"{str(left)} == {str(right)}" + ')'

class NotEqual(Expression):

    def __init__(self, left, right):
        self.left = left
        self.right = right

    def match(self, item:dict):
        pass

    def __str__(self):
        left, right = self.left, self.right
        left = repr(left) if isinstance(left, str) else str(left)
        right = repr(right) if isinstance(right, str) else str(right)
        return '(' + f"{str(left)} != {str(right)}" + ')'

class Greater(Expression):

    def __init__(self, left, right):
        self.left = left
        self.right = right

    def match(self, item:dict):
        pass

    def __str__(self):
        left, right = self.left, self.right
        left = repr(left) if isinstance(left, str) else str(left)
        right = repr(right) if isinstance(right, str) else str(right)
        return '(' + f"{str(left)} > {str(right)}" + ')'

class GreaterEqual(Expression):

    def __init__(self, left, right):
        self.left = left
        self.right = right

    def match(self, item:dict):
        pass

    def __str__(self):
        left, right = self.left, self.right
        left = repr(left) if isinstance(left, str) else str(left)
        right = repr(right) if isinstance(right, str) else str(right)
        return '(' + f"{str(left)} >= {str(right)}" + ')'

class Less(Expression):

    def __init__(self, left, right):
        self.left = left
        self.right = right

    def match(self, item:dict):
        pass

    def __str__(self):
        left, right = self.left, self.right
        left = repr(left) if isinstance(left, str) else str(left)
        right = repr(right) if isinstance(right, str) else str(right)
        return '(' + f"{str(left)} < {str(right)}" + ')'

class LessEqual(Expression):

    def __init__(self, left, right):
        self.left = left
        self.right = right

    def match(self, item:dict):
        pass

    def __str__(self):
        left, right = self.left, self.right
        left = repr(left) if isinstance(left, str) else str(left)
        right = repr(right) if isinstance(right, str) else str(right)
        return '(' + f"{str(left)} <= {str(right)}" + ')'


class Boolean(Expression):

    def __init__(self, value):
        self.value = value

    def match(self, item:dict):
        pass

true = Boolean(True)
false = Boolean(False)
