"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/create_room.py

Use case for creating/registering a new room in the system. Enforces name,
capacity, and rate validations, and ensures ID uniqueness.
"""
from dataclasses import dataclass, field
from typing import List

from src.entities.room import Room
from src.use_cases.interfaces.room_repository import RoomRepository


@dataclass
class CreateRoomInput:
    """Input Data Transfer Object for creating a room."""
    id: str
    name: str
    capacity: int
    hourly_rate: float = 0.0
    features: List[str] = field(default_factory=list)


@dataclass
class CreateRoomOutput:
    """Output Data Transfer Object returned from CreateRoomUseCase."""
    room: Room | None
    success: bool
    message: str


class CreateRoomUseCase:
    """Orchestrates room registration ensuring ID uniqueness and entity property validation."""

    def __init__(self, room_repo: RoomRepository) -> None:
        self.room_repo = room_repo

    def execute(self, input_data: CreateRoomInput) -> CreateRoomOutput:
        # Step 1: Enforce unique ID constraint
        existing = self.room_repo.get_by_id(input_data.id)
        if existing is not None:
            return CreateRoomOutput(
                room=None,
                success=False,
                message=f"Room with ID '{input_data.id}' already exists."
            )

        # Step 2: Build the Room entity
        room = Room(
            id=input_data.id,
            name=input_data.name,
            capacity=input_data.capacity,
            hourly_rate=input_data.hourly_rate,
            features=input_data.features,
            is_available=True
        )

        # Step 3: Validate intrinsic business rules on the entity
        try:
            room.validate()
        except ValueError as exc:
            return CreateRoomOutput(
                room=None,
                success=False,
                message=str(exc)
            )

        # Step 4: Persist the room
        self.room_repo.save(room)

        return CreateRoomOutput(
            room=room,
            success=True,
            message="Room created successfully."
        )
