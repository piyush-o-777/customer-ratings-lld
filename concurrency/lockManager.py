from contextlib import contextmanager 
from typing import Iterator 
from threading import Lock
from .lockEntry import LockEntry

class LockManager: 

    def __init__(self): 
        # parent lock 
        self._gaurd = Lock()
        self._locks = dict[str, LockEntry] = {} 

    @contextmanager
    def acquire(self, agent_id: str) -> Iterator[None]:

        # FIRST : register the thread 

        with self._gaurd: 
            if agent_id not in self._locks: 
                self._locks[agent_id] = LockEntry() 

            entry: LockEntry = self._locks[agent_id]
            entry.reference_count += 1 

        # SECOND: Acquire agent-specific lock 

        # at this point we have released the gaurd lock as we have ma

        try: 
            with entry.lock:
                yield 

        finally:
            with self._gaurd:
                entry.reference_count -= 1

                if entry.reference_count == 0:
                    del self._locks[agent_id]

                
                
    
