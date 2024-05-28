from collections.abc import Iterable


def is_iterable(obj):
    return isinstance(obj, Iterable)


def list_or_none(obj):
    """"
    returns obj if obj is iterable, [] (an empty list) if obj is None, otherwise raises ValueError
    """
    if obj is None:
        return []
    elif is_iterable(obj):
        return obj
    else:
        raise ValueError('obj must be None or iterable')


class CumulateCounter:
    def __init__(self):
        from collections import Counter
        self.counter = Counter()

    # Function to add strings to the Counter
    def add_ent(self, s):
        self.counter[s] += 1
