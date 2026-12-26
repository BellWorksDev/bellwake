ALL = {}


def song(f):
    ALL[f.__name__] = f
    return f
