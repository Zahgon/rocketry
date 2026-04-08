from typing import Dict, List, Callable, Tuple
import inspect

class _Hooker:
    # No, this is not what you think.

    def __init__(self, hooks:List[Callable], args:Tuple=None, kwargs:Dict=None):
        self.args = () if args is None else args
        self.kwargs = {} if kwargs is None else kwargs
        self.hooks = hooks

    def prerun(self, *args, **kwargs):
        pass

    def postrun(self, *args):
        pass

def clear_hooks():
    "Remove all hooks."
    pass
