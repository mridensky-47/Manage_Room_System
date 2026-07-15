"""
=============================================================================
LAYER 3: INTERFACE ADAPTERS (Data & Interface Translations)
=============================================================================
File: src/interface_adapters/repositories/in_memory_room_repo.py

Adapters implement the abstract ports defined in Layer 2 (Use Cases).
Here, we implement the abstract RoomRepository interface using a simple Python dictionary.
This allows high-performance, I/O-free data operations for testing and development.
"""
from typing import List, Optional

from src.use_cases.interfaces.room_repository import RoomRepository
from src.entities.room import Room


class InMemoryRoomRepository(RoomRepository):
    """
    In-memory data adapter implementing the RoomRepository port.
    Simulates room records stored in a database table.
    """
    
    def __init__(self) -> None:
        # Private dictionary storing primary keys mapping ID -> Room entity
        self._rooms: dict[str, Room] = {}

    def save(self, room: Room) -> None:
        """Insert a new room record or update an existing one in-memory."""
        self._rooms[room.id] = room

    def get_by_id(self, room_id: str) -> Optional[Room]:
        """Fetch a specific room by its string identifier."""
        return self._rooms.get(room_id)

    def get_all_available(self) -> List[Room]:
        """Retrieve all operational rooms (excluding rooms currently flagged under maintenance)."""
        return [room for room in self._rooms.values() if room.is_available]

    def find_suitable_rooms(self, min_capacity: int, required_features: List[str]) -> List[Room]:
        """
        Query operational rooms matching both group size capacity and feature sets.
        """
        suitable_rooms = []
        for room in self._rooms.values():
            # Exclude rooms flagged as unavailable (maintenance)
            if not room.is_available:
                continue
            # Exclude rooms that cannot accommodate the required capacity
            if not room.can_accommodate(min_capacity):
                continue
            # Exclude rooms lacking any of the requested features/amenities
            if not room.has_required_features(required_features):
                continue
            suitable_rooms.append(room)
        return suitable_rooms

    def get_all(self) -> List[Room]:
        """Retrieve all rooms stored in-memory (useful for listings)."""
        return list(self._rooms.values())

