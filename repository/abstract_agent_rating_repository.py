from abc import ABC, abstractmethod
from typing import List, Optional

from models.models import AgentRating

class AbstractAgentRatingRepository(ABC):
    @abstractmethod
    def create(self, rating: AgentRating) -> AgentRating:
        raise NotImplementedError

    @abstractmethod
    def get(self, agent_id: str, customer_id: str) -> Optional[AgentRating]:
        raise NotImplementedError

    @abstractmethod
    def get_by_agent_id(self, agent_id: str) -> List[AgentRating]:
        raise NotImplementedError

