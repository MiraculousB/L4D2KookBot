from functools import wraps

def printRes(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"Calling function: {func.__name__}")
        print("printRes: ",result)
        return result
    return wrapper

def singleton(cls):
    instances = {}

    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]

    return get_instance

def cache(func):
    cache = {}
    
    @wraps(func)
    def wrapper(*args):
        result = func(*args)
        if args not in cache and result is not None:
            cache[args] = result
        if args in cache:
            return cache[args]
        else:
            return None
    
    return wrapper