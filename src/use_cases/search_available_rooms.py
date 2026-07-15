"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/search_available_rooms.py

Searches operational rooms filtering by minimum capacity and required features,
excluding rooms with conflicting reservations during the desired slot.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from src.entities.room import Room
from src.use_cases.interfaces.room_repository import RoomRepository
from src.use_cases.interfaces.reservation_repository import ReservationRepository


@dataclass
class SearchAvailableRoomsInput:
    """Input Data Transfer Object containing criteria to filter available rooms."""
    start_time: datetime
    end_time: datetime
    min_capacity: int = 0
    required_features: List[str] = field(default_factory=list)


@dataclass
class SearchAvailableRoomsOutput:
    """Output Data Transfer Object returned from SearchAvailableRoomsUseCase."""
    rooms: List[Room]
    success: bool
    message: str


class SearchAvailableRoomsUseCase:
    """Orchestrates room queries matching given constraints and timeline eligibility."""

    def __init__(self, room_repo: RoomRepository, reservation_repo: ReservationRepository) -> None:
        self.room_repo = room_repo
        self.reservation_repo = reservation_repo

    def execute(self, input_data: SearchAvailableRoomsInput) -> SearchAvailableRoomsOutput:
        # Step 1: Validate search scheduling inputs
        if input_data.start_time >= input_data.end_time:
            return SearchAvailableRoomsOutput(
                rooms=[],
                success=False,
                message="Start time must be strictly before end time."
            )

        # Step 2: Query active rooms that match the capacity and feature constraints (port call)
        suitable_rooms = self.room_repo.find_suitable_rooms(
            min_capacity=input_data.min_capacity,
            required_features=input_data.required_features
        )

        # Step 3: Filter out spaces that have overlapping confirmed bookings
        available_rooms = []
        for room in suitable_rooms:
            clash = self.reservation_repo.check_clash(
                room_id=room.id,
                start_time=input_data.start_time,
                end_time=input_data.end_time
            )
            if not clash:
                available_rooms.append(room)

        return SearchAvailableRoomsOutput(
            rooms=available_rooms,
            success=True,
            message=f"Found {len(available_rooms)} available room(s)."
        )
