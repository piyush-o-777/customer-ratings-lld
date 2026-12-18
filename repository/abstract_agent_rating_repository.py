from abc import ABC, abstractmethod
from typing import Optional

from models.models import AgentRating

class AbstractAgentRatingRepository(ABC):
    @abstractmethod
    def create(self, agent: AgentRating) -> AgentRating:
        raise NotImplementedError

    @abstractmethod
    def get(self, rating_id: str) -> Optional[AgentRating]:
        raise NotImplementedError

    @abstractmethod
    def get_by_agent_id(self, agent_id: str) -> Optional[AgentRating]:
        raise NotImplementedError

