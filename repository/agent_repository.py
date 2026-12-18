from typing import Optional, List, Dict, Iterator 
from uuid import UUID, uuid4 
from datetime import datetime, timezone
from threading import Lock
from contextlib import contextmanager 
from copy import copy

from .abstract_agent_repository import AbstractAgentRepository 
from models.models import Agent
from concurrency.lockEntry import LockEntry

class AgentRepository(AbstractAgentRepository): 

    def __init__(self, agents: Optional[List[Agent]] = None):
        super().__init__()
        self._agents: Dict[str, Agent] = {
            agent.agent_id : copy(agent) for agent in agents or []
        } 
        self._locks = Dict[str, LockEntry] = {}
        self._gaurd = Lock() 

    @contextmanager
    def _acquire_lock(self, agent_id: str) -> Iterator[None]: 
        with self._gaurd:
            
            
            if agent_id not in self._locks:
                lock = Lock() 
                entry = LockEntry(lock=lock, reference_count=0)
                self._locks[agent_id] = entry 

            entry: LockEntry = self._locks[agent_id]
            entry.reference_count += 1

        # this is crucial for realsing the lockcreted
        try: 
            with entry.lock:
                yield
        finally: 
            with self._gaurd: 
                entry.reference_count -= 1 
                if entry.reference_count == 0:
                    del self._locks[agent_id]


    def create(self, agent: Agent) -> Agent:

        if agent.agent_id is None and agent.agent_id == "":
            raise ValueError("Agent id is invalid!")

        with self._acquire_lock(agent.agent_id):
            if agent.agent_id in self._agents: 
                raise ValueError("Agent Ids are ")
         
            self._agents[agent.agent_id] = agent

            return copy(agent)


    def get(self, agent_id: str) -> Optional[Agent]:

        with self._acquire_lock(agent_id):

            if agent_id not in self._agents: 
                raise KeyError(f"No agent with id = {agent_id} exists")

            agent = self._agents[agent_id]
            return copy(agent)

    