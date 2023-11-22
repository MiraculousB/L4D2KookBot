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