from dataclasses import dataclass, field 
from threading import Lock 
from typing import Any 

# fixes the memory that can have 
@dataclass(slots = True, kw_only=True)
class LockEntry: 

    lock: Any = field(default_factory=Lock)
    reference_count: int = 0 


