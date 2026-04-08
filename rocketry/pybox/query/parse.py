from typing import List
from collections import Counter

from .base import (
    Key,
    Any,
    Equal, NotEqual, GreaterEqual, LessEqual,
    true
)
from .string import Regex

class Parser:
    """Parse various formats to a generic query language

    The query language is used to translate filtering
    from conditions to loggers and APIs to the session
    in a uniform way.
    """

    operators = {
        'min': GreaterEqual,
        'max': LessEqual,
        'not': NotEqual,
        'regex': Regex,
    }
    def _get_operation(self, key, val):
        pass

    def from_dict(self, d:dict):
        """Parse query from dict

        Examples
        --------
        >>> from rocketry.pybox.query import parser
        >>> qry = parser.from_dict({
        ...     'mydate$min': '2021-07-01',
        ...     'mydate$max': '2021-07-15',
        ...     'mykey1': 10,
        ...     'mystring$regex': r'all of .+',
        ...     'mykey2$not': 'not this',
        ... })
        >>> str(qry)
        "((<mydate> >= '2021-07-01') & (<mydate> <= '2021-07-15') & (<mykey1> == 10) & re.match('all of .+', <mystring>) & (<mykey2> != 'not this'))"
        """
        pass

    def from_tuples(self, l:List[tuple]):
        """Parse query from list of tuples

        Examples
        --------
        >>> from rocketry.pybox.query import parser
        >>> qry = parser.from_tuples([
        ...     ('mydate$min', '2021-07-01'),
        ...     ('mydate$max', '2021-07-15'),
        ...     ('mykey3', 'this'),
        ...     ('mykey3', 'that')
        ... ])
        >>> str(qry)
        "((<mydate> >= '2021-07-01') & (<mydate> <= '2021-07-15') & ((<mykey3> == 'this') | (<mykey3> == 'that')))"
        """
        pass

    def from_kwargs(self, **kwargs):
        """Parse query from Pythonic keyword arguments

        Examples
        --------
        >>> from rocketry.pybox.query import parser
        >>> qry = parser.from_kwargs(
        ...     mydate=('2021-07-01', '2021-07-15'),
        ...     mykey='this'
        ... )
        >>> str(qry)
        "((<mydate> >= '2021-07-01') & (<mydate> <= '2021-07-15') & (<mykey> == 'this'))"
        """
        pass
