import psutil
import os


def get_mem_usage():
    """count the current memory usage in MB
    """
    process = psutil.Process(os.getpid())
    mem_info = process.memory_info()
    return mem_info.rss