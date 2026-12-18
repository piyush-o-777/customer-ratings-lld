
from threading import Lock
from contextlib import contextmanager
from copy import copy
from typing import Dict, Iterator, List, Tuple

from .abstract_agent_rating_repository import AbstractAgentRatingRepository
from .agent_repository import AgentRepository
from models.models import AgentRating
from concurrency.lockEntry import LockEntry

class AgentRatingRepository(AbstractAgentRatingRepository):

    def __init__(self, agent_repo: AgentRepository):
        # Composite key: (agent_id, customer_id)
        self._agent_ratings: Dict[
            Tuple[str, str], AgentRating
        ] = {}

        # Secondary index for direct rating_id lookup
        self._ratings_by_id: Dict[str, AgentRating] = {}

        self._agent_repo = agent_repo

        # Global lock protects shared dictionaries and lock registry
        self._guard = Lock()

        # Per-agent locks
        self._locks: Dict[str, LockEntry] = {}

    @contextmanager
    def _acquire_lock(self, agent_id: str) -> Iterator[None]:

        # Get or create the agent-specific lock
        with self._guard:

            if agent_id not in self._locks:
                self._locks[agent_id] = LockEntry(
                    lock=Lock(),
                    reference_count=0
                )

            entry = self._locks[agent_id]
            entry.reference_count += 1

        try:
            # Only operations for the same agent are serialized
            with entry.lock:
                yield

        finally:
            # Release the lock reference
            with self._guard:

                entry.reference_count -= 1

                if entry.reference_count == 0:
                    del self._locks[agent_id]

    def create(self, rating: AgentRating) -> AgentRating:

        # Validate that the agent exists
        self._agent_repo.get(rating.agent_id)

        with self._acquire_lock(rating.agent_id):

            key = (rating.agent_id, rating.customer_id)

            with self._guard:

                # Enforce one rating per customer per agent
                if key in self._agent_ratings:
                    raise KeyError(
                        f"Customer {rating.customer_id} has already "
                        f"rated agent {rating.agent_id}"
                    )

                # Store defensive copies
                stored_rating = copy(rating)

                self._agent_ratings[key] = stored_rating
                self._ratings_by_id[str(rating.rating_id)] = stored_rating

                return copy(stored_rating)

    def get(self, rating_id: str) -> AgentRating:

        with self._guard:

            rating = self._ratings_by_id.get(str(rating_id))

            if rating is None:
                raise KeyError(
                    f"No rating found with id={rating_id}"
                )

            return copy(rating)

    def get_by_agent_id(self, agent_id: str) -> List[AgentRating]:

        # Validate agent existence
        self._agent_repo.get(agent_id)

        with self._acquire_lock(agent_id):

            with self._guard:

                ratings = [
                    copy(rating)
                    for (stored_agent_id, _), rating
                    in self._agent_ratings.items()
                    if stored_agent_id == agent_id
                ]

                return ratings