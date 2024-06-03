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


def is_not_stop_word(token):
    return not (token.is_stop or
                token.is_punct or
                token.is_space or
                token.is_digit)