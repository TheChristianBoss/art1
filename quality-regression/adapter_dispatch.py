"""Explicit fixture/category dispatch for trusted engine adapters.
Register actual engine operations, never expected fixture outputs.
"""
class Dispatch:
    def __init__(self):
        self._handlers = {}

    def register(self, fixture_name, category, handler):
        key = (fixture_name, category)
        if not callable(handler):
            raise TypeError("handler must be callable")
        if key in self._handlers:
            raise ValueError("duplicate registration: " + repr(key))
        self._handlers[key] = handler

    def evaluate(self, category, input_data, fixture_name):
        key = (fixture_name, category)
        if key not in self._handlers:
            raise NotImplementedError("No engine handler for " + repr(key))
        return self._handlers[key](input_data)

    def coverage(self):
        return sorted(self._handlers)
