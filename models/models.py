from typing import Optional
from datetime import datetime, timezone, UTC
from uuid import uuid4, UUID 
from dataclasses import dataclass, field 
from decimal import Decimal

"""
Remember : 
1. reusable function (utc_now())
2. __post_init__().. for validtion 
3. field is part of dataclass 
4. using of hash=False inside field for thoes attributes that are unhashable type like list, dict, set, etc 
5. use Decimal instead of Float because it won't give precision errors 
6. passing init=False inside the field so that the created_at can't be passed externally
7. kw_only = True, so that important for understandings passed like Agent(agent_id=... )
"""

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

@dataclass(frozen=False, order=True, kw_only=True)
class Agent: 
    agent_id: str
    name: Optional[str] = None
    created_at: datetime = field(init=False, default_factory=utc_now, hash=True)

    def __post_init__(self): 
        if self.agent_id == "" or self.agent_id is None: 
            raise ValueError("Please provide agent identifier")
        if self.name != None and len(self.name) < 4: 
            raise ValueError("Agent's name must be of length 4")
        self.created_at = utc_now()
        

# we have used frozen because it must be immutable
@dataclass(frozen=True, order=True, kw_only=True)
class AgentRating: 
    rating: int 
    customer_id: str 
    agent_id: str 
    rating_id:  UUID = field(default_factory=uuid4)
    created_at: datetime =  field(init = False, default_factory=utc_now)
    
    def __post_init__(self):  
        if self.customer_id is None or self.customer_id.strip() == "": 
            raise ValueError("Please prvoide customer_id")
        if type(self.rating) is not int or not 1 <= self.rating <= 5:
            raise ValueError("Rating must be an integer between 1 and 5")

@dataclass(frozen=False, order=True, kw_only=True)
class AgentRatingStats: 
    rating_stats_id = field(default_factory=uuid4)
    _rating_sum: int = 0 
    _rating_count: int = 0 
    agent_id: str
    received_at: datetime = field(init = False, default_factory=utc_now)

    # since we received the record at below time stamp
    def __post_init__(self): 
        self.rating_stats_id = uuid4()
        self.received_at = utc_now()

    @property
    def average_rating(self) -> Decimal: 
        if self._rating_count == 0:
            return Decimal(0.0) 

        return Decimal(self._rating_sum / self._rating_count)

    @property 
    def rating_count(self) -> int: 
        return self._rating_count

    def add_rating(self, rating: AgentRating) -> None: 
        if rating.agent_id != self.agent_id: 
            raise ValueError("Agent ID does not matches")

        self._rating_sum += rating.rating 
        self._rating_count += 1 
        self.received_at = utc_now()
    




