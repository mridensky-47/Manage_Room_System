"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/list_rooms.py

Use case to list all rooms, with an optional filter for only available rooms.
"""
from dataclasses import dataclass, field
from typing import List

from src.entities.room import Room
from src.use_cases.interfaces.room_repository import RoomRepository


@dataclass
class ListRoomsInput:
    """Input Data Transfer Object for listing rooms."""
    only_available: bool = False


@dataclass
class ListRoomsOutput:
    """Output Data Transfer Object returned from ListRoomsUseCase."""
    rooms: List[Room] = field(default_factory=list)
    total: int = 0

    def __post_init__(self):
        self.total = len(self.rooms)


class ListRoomsUseCase:
    """Orchestrates room listing queries from the repository interface."""

    def __init__(self, room_repo: RoomRepository) -> None:
        self.room_repo = room_repo

    def execute(self, input_data: ListRoomsInput) -> ListRoomsOutput:
        if input_data.only_available:
            rooms = self.room_repo.get_all_available()
        else:
            rooms = self.room_repo.get_all()

        # Sort rooms by ID (numeric comparison if possible, otherwise alphabetical)
        try:
            rooms_sorted = sorted(rooms, key=lambda r: int(r.id))
        except ValueError:
            rooms_sorted = sorted(rooms, key=lambda r: r.id)

        return ListRoomsOutput(rooms=rooms_sorted)
