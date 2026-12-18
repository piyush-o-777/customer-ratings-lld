from abc import ABC, abstractmethod
from typing import Optional, List 

from models.models import AgentRatingStats

class AbstractAgentRatingStatsRepository(ABC): 

    @abstractmethod
    def get_agent_stats(self, agent_id: str) -> Optional[AgentRatingStats]:
        raise NotImplementedError

    @abstractmethod
    def get_all_stats(self) -> List[AgentRatingStats]:
        raise NotImplementedError
    