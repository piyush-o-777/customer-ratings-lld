from contextlib import contextmanager 
from typing import Iterator 
from threading import Lock

class LockManager: 
    def __init__(self): 
        self._gaurd = Lock()