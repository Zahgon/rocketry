class ClosureParser:
    """

    Manipulate closures, ie. bracets/parentheses/etc.

    Examples:
    ---------
        parser = ClosureParser("(", ")")
        parser.reduce("x + ( 5 * (x / y) + 5)", lambda c: c[1:-2])
        >>> "x +  5 * x / y + 5"

    """
    # TODO: Test

    # TODO: get offsets (closure len) using match for better regex support
    # TODO: check if next_closure is opening/closing using regex
    # TODO: .apply(string, func) : Visit all closures and apply the function

    def __init__(self, opening="(", closing=")"):
        self.opening = opening
        self.closing = closing

    def to_list(self, string):
        "Turn the string to (nested) list of strings of closures"
        pass

    def find_outer_indices(self, string, start=None):
        "Find indices of next outer closure (ie. '(... (...) ...)')"
        pass

    def count(self, string):
        "Count number of closures in the string"
        pass

    def _get_next_element(self, string, start=None, end=None):
        pass
