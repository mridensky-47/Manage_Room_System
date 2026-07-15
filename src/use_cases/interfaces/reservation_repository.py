"""
=============================================================================
LAYER 2: PORTS / INTERFACES (Boundary Contracts)
=============================================================================
File: src/use_cases/interfaces/reservation_repository.py

Repository interfaces act as 'ports' in Clean Architecture. This file defines
the abstract contract for saving, querying, clashing checks, and list retrieval
of room reservations.
"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from src.entities.reservation import Reservation


class ReservationRepository(ABC):
    """
    Abstract port for Reservation storage and retrieval operations.
    Enforces interface compliance for data adapters.
    """

    @abstractmethod
    def save(self, reservation: Reservation) -> None:
        """Persist a new reservation or update its status."""
        pass

    @abstractmethod
    def get_by_id(self, reservation_id: str) -> Optional[Reservation]:
        """Fetch a specific reservation by its unique identifier."""
        pass

    @abstractmethod
    def check_clash(self, room_id: str, start_time: datetime, end_time: datetime) -> bool:
        """
        Check if there is any overlapping confirmed reservation 
        for a specific room within the given time range.
        Returns True if a conflict exists, False otherwise.
        """
        pass

    @abstractmethod
    def get_by_user_id(self, user_id: str) -> List[Reservation]:
        """Retrieve all reservations made by a specific user."""
        pass

    @abstractmethod
    def get_all(self) -> List[Reservation]:
        """Retrieve all reservations in the system for listing/auditing."""
        pass
