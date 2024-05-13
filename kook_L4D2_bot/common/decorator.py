from functools import wraps
import asyncio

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

'''
    装饰于同步函数，返回future，await即可获取值
'''
def run_in_executor(func):
    async def wrapper(*args, **kwargs):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, func, *args)
    return wrapper