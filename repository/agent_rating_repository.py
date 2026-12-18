from threading import Lock
from copy import copy
from typing import Dict, Optional, List, NewType, TypeAlias

from .abstract_agent_rating_repository import AbstractAgentRatingRepository
from .abstract_agent_rating_stats_repository import AbstractAgentRatingStatsRepository
from .agent_repository import AgentRepository
from models.models import AgentRating, AgentRatingStats
from concurrency.lockManager import LockManager

AgentId = NewType("AgentId", str)
CustomerId = NewType("CustomerId", str)
AgentCustomerCompositeKey: TypeAlias = tuple[AgentId, CustomerId]

# Here we applied Interface Segregation Principle
class AgentRatingRepository(
    AbstractAgentRatingRepository,
    AbstractAgentRatingStatsRepository,
):
    def __init__(self, lock_manager: LockManager, agent_repo: AgentRepository):
        # This index lock protects the shared dictionaries
        self._index_lock = Lock()
        self._lock_manager = lock_manager
        self._agent_repo = agent_repo

        # (agent_id, customer_id) -> AgentRating
        self._agent_ratings: Dict[AgentCustomerCompositeKey, AgentRating] = {}
        self._stats: Dict[AgentId, AgentRatingStats] = {}

    def create(self, rating: AgentRating) -> AgentRating:
        agent_id = AgentId(str(rating.agent_id))
        customer_id = CustomerId(str(rating.customer_id))
        composite_agent_customer_key: AgentCustomerCompositeKey = (
            agent_id,
            customer_id,
        )

        # Validate that the agent exists (outside per-agent lock to avoid self-deadlock)
        self._agent_repo.get(agent_id)

        with self._lock_manager.acquire(agent_id):
            with self._index_lock:
                if composite_agent_customer_key in self._agent_ratings:
                    raise ValueError(f"Customer {customer_id} has already rated agent {agent_id}")
                previous_stats = self._stats.get(agent_id)

            # Copy-on-write update for stats outside _index_lock
            if previous_stats is None:
                stats = AgentRatingStats(agent_id=agent_id)
            else:
                stats = copy(previous_stats)

            stats.add_rating(rating)
            stored_rating = copy(rating)

            with self._index_lock:
                self._agent_ratings[composite_agent_customer_key] = stored_rating
                self._stats[agent_id] = stats

            return copy(stored_rating)

    def get(self, agent_id: str, customer_id: str) -> AgentRating:
        composite_key: AgentCustomerCompositeKey = (
            AgentId(str(agent_id)),
            CustomerId(str(customer_id)),
        )

        with self._index_lock:
            rating = self._agent_ratings.get(composite_key)

        if rating is None:
            raise KeyError(
                f"No rating found for agent_id={agent_id}, customer_id={customer_id}"
            )

        return copy(rating)

    def get_by_agent_id(self, agent_id: str) -> List[AgentRating]:
        # Validate agent existence
        self._agent_repo.get(agent_id)
        target_agent_id = AgentId(str(agent_id))

        with self._lock_manager.acquire(target_agent_id):
            with self._index_lock:
                return [
                    copy(rating)
                    for (stored_agent_id, _), rating in self._agent_ratings.items()
                    if stored_agent_id == target_agent_id
                ]

    def get_agent_stats(self, agent_id: str) -> Optional[AgentRatingStats]:
        target_agent_id = AgentId(str(agent_id))

        with self._index_lock:
            stats = self._stats.get(target_agent_id)

        return copy(stats) if stats is not None else None

    def get_all_stats(self) -> List[AgentRatingStats]:
        with self._index_lock:
            return [copy(stats) for stats in self._stats.values()]
