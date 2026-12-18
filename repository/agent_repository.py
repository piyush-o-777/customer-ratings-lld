from typing import Optional, List, Dict, Iterator 
from uuid import UUID, uuid4 
from datetime import datetime, timezone
from threading import Lock
from contextlib import contextmanager 
from copy import copy

from .abstract_agent_repository import AbstractAgentRepository 
from models.models import Agent
from concurrency.lockManager import LockManager

"""
Prinicples we applied: 
1. Single Responsiblity Princieplete - this repository has only one and one reason to change 
2. Depenedency Injection - as we inject he dependcy of Lock Mangaegrwr
3. DRY (don't repeat yourself) - since we created single LockManager
"""

class AgentRepository(AbstractAgentRepository): 

    def __init__(self,  lock_manager: LockManager, agents: Optional[List[Agent]] = None):
        super().__init__()
        self._agents: Dict[str, Agent] = {
            agent.agent_id : copy(agent) for agent in agents or []
        } 
        self._lock_manager = lock_manager

    def create(self, agent: Agent) -> Agent:

        if agent.agent_id is None and agent.agent_id == "":
            raise ValueError("Agent id is invalid!")

        with self._lock_manager.acquire(agent.agent_id):
            if agent.agent_id in self._agents: 
                raise ValueError("Agent Ids are ")
         
            self._agents[agent.agent_id] = agent

            return copy(agent)


    def get(self, agent_id: str) -> Optional[Agent]:

        with self._lock_manager.acquire(agent_id):

            if agent_id not in self._agents: 
                raise KeyError(f"No agent with id = {agent_id} exists")

            agent = self._agents[agent_id]
            return copy(agent)

    