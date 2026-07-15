"""
=============================================================================
LAYER 2: PORTS / INTERFACES (Boundary Contracts)
=============================================================================
File: src/use_cases/interfaces/room_repository.py

Repository interfaces act as 'ports' in Clean Architecture. They define the
contracts for how use cases interact with external data sources. The actual
adapters (InMemory, Databases, etc.) will implement these interfaces in the
outer layers, keeping the core domain completely free of technology dependencies.
"""
from abc import ABC, abstractmethod
from typing import List, Optional

from src.entities.room import Room


class RoomRepository(ABC):
    """
    Abstract port for Room storage and retrieval operations.
    Enforces interface compliance for data adapters.
    """
    
    @abstractmethod
    def save(self, room: Room) -> None:
        """Persist a new room or update an existing one."""
        pass

    @abstractmethod
    def get_by_id(self, room_id: str) -> Optional[Room]:
        """Fetch a specific room by its unique identifier."""
        pass

    @abstractmethod
    def get_all_available(self) -> List[Room]:
        """Retrieve all active rooms that are not out for maintenance."""
        pass

    @abstractmethod
    def find_suitable_rooms(self, min_capacity: int, required_features: List[str]) -> List[Room]:
        """Find active rooms that meet both minimum capacity and feature specifications."""
        pass

    @abstractmethod
    def get_all(self) -> List[Room]:
        """Retrieve all rooms in the system (operational or under maintenance)."""
        pass

