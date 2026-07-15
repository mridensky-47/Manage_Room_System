"""
=============================================================================
LAYER 1: DOMAIN ENTITIES (Core Business Logic)
=============================================================================
File: src/entities/room.py

Entities are pure domain model classes representing the core business concept
of a meeting/operational space. They contain the data and intrinsic business
behaviors. They are completely independent of any frameworks, storage databases,
or outer architecture layers.
"""
from dataclasses import dataclass, field
from typing import List


@dataclass
class Room:
    """
    Domain entity representing a Room.
    Enforces intrinsic business rules on itself (such as capacity and rate logic).
    """
    id: str
    name: str
    capacity: int
    hourly_rate: float = 0.0  # Cost per hour for renting this room
    features: List[str] = field(default_factory=list)  # e.g., ["Projector", "Whiteboard", "AC"]
    is_available: bool = True  # Can be set to False for maintenance purposes

    def validate(self) -> bool:
        """
        Validate intrinsic business rules of a room.

        Invariants checked:
        - name must be present and not blank
        - capacity must be positive
        - hourly_rate must not be negative
        """
        if not self.name or self.name.strip() == "":
            raise ValueError("Room name cannot be empty.")
        if self.capacity <= 0:
            raise ValueError("Room capacity must be greater than zero.")
        if self.hourly_rate < 0:
            raise ValueError("Hourly rate cannot be negative.")
        return True

    def can_accommodate(self, people_count: int) -> bool:
        """
        Business Rule: Determine whether the room can accommodate a requested group size.

        The room is considered suitable when its capacity is greater than or equal to the requested count.
        """
        return self.capacity >= people_count

    def has_required_features(self, required_features: List[str]) -> bool:
        """
        Business Rule: Determine whether the room includes all requested equipment or amenities.
        """
        return all(feature in self.features for feature in required_features)

    def toggle_maintenance(self) -> None:
        """
        Business Rule: Switch maintenance state for the room.

        This method updates the room availability flag so that maintenance rooms are excluded from bookings.
        """
        self.is_available = not self.is_available
