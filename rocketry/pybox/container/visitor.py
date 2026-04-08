from collections.abc import Iterable

class Visitor:

    """A visitor class to visit elements of nested containers

    Example:
    --------
        v = Visitor(
            visit_types=(list, tuple)
        )
        # Apply a function to each element (return None)
        v.apply([[11, 12, 13], 2, [311, [321, 322, 323], 33], 3], print)

        # Flatten the container
        v.flatten([[11, 12, 13], 2, [311, [321, 322, 323], 33], 3])
        >>> [11, 12, 13, 2, 311, 321, 322, 323, 33, 3]
    """

    def __init__(self, use_attr=None, use_func=None,
                 visit_types=None, visit_func=None, visit_with_attr=None, visit_iterables=None,
                 iter_attr=None, iter_item=None, iter_func=None):

        # Iteration:
        #   iter([1, 2, 3])
        #   myobj.things
        #   my_generator([1,2,3])
        #   myobj["things"]

        # Iteration check
        #
        self.use_attr = use_attr
        self.use_func = use_func
        self.iter_func = iter_func

        self.visit_funcs = []
        if visit_types is not None:
            self.visit_funcs.append(lambda cont: isinstance(cont, visit_types))

    def flatten(self, cont):
        """Turn nested container to flat container

        Example:
        --------
            v = Visitor(visit_types=(list,))
            v.flatten([[1,2,3], 4, [5,6,7]])
            >>> [1,2,3,4,5,6,7]
        """
        pass

    def assign_elements(self, cont, func):
        "Assign function to the elements of the container"
        pass

    def _assign_value(self, cont, key, value):
        # list: cont=[1, 2, 3], key=0, value=5
        #   cont[0] = 5
        # dict: cont=[1, 2, 3], key=0, value=5

        pass

    def reduce(self, cont, func):
        pass

    def has_sub_containers(self, obj):
        pass

    def apply(self, cont, func):
        "Apply a function to each container"
        pass

    def iter(self, obj):
        # List:
        #   [1,2,3]
        #   1, 2, 3
        # Dict:
        #   {"a": 1, "b": 2, "c": 3}
        #   1, 2, 3

        pass

    def _get_container(self, obj):
        pass

    def is_visitable(self, obj):
        pass
