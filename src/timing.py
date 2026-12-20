import logging
import time
from functools import wraps


def log_time(func):
    """Log how long the function takes, even if it fails."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            duration = time.perf_counter() - start
            logging.info(f'{func.__name__} took {duration:.4f} seconds')

    return wrapper