from abc import ABC, abstractmethod
from typing import Optional

from models.models import Agent

class AbstractAgentRepository(ABC):
    @abstractmethod
    def create(self, agent: Agent) -> Agent:
        raise NotImplementedError

    @abstractmethod
    def get(self, agent_id: str) -> Optional[Agent]:
        raise NotImplementedError

    def get_by_name(self, name: str) -> Optional[Agent]:
        raise NotImplementedError("Lookup by name is not supported by this repository")
