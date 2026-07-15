"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/update_room.py

Use case to update mutable room details such as name, capacity, rate, or features.
"""
from dataclasses import dataclass
from typing import List

from src.entities.room import Room
from src.use_cases.interfaces.room_repository import RoomRepository


@dataclass
class UpdateRoomInput:
    """Input Data Transfer Object for updating room specifications."""
    room_id: str
    name: str | None = None
    capacity: int | None = None
    hourly_rate: float | None = None
    features: List[str] | None = None


@dataclass
class UpdateRoomOutput:
    """Output Data Transfer Object returned from UpdateRoomUseCase."""
    room: Room | None
    success: bool
    message: str


class UpdateRoomUseCase:
    """Orchestrates room updates, validating data changes before saving."""

    def __init__(self, room_repo: RoomRepository) -> None:
        self.room_repo = room_repo

    def execute(self, input_data: UpdateRoomInput) -> UpdateRoomOutput:
        # Step 1: Find the room
        room = self.room_repo.get_by_id(input_data.room_id)
        if room is None:
            return UpdateRoomOutput(
                room=None,
                success=False,
                message=f"Room '{input_data.room_id}' not found."
            )

        # Step 2: Apply changes to entity
        old_name = room.name
        old_capacity = room.capacity
        old_hourly_rate = room.hourly_rate
        old_features = room.features

        if input_data.name is not None:
            room.name = input_data.name
        if input_data.capacity is not None:
            room.capacity = input_data.capacity
        if input_data.hourly_rate is not None:
            room.hourly_rate = input_data.hourly_rate
        if input_data.features is not None:
            room.features = input_data.features

        # Step 3: Validate intrinsic rules on updated entity
        try:
            room.validate()
        except ValueError as exc:
            # Revert in case of invalid data
            room.name = old_name
            room.capacity = old_capacity
            room.hourly_rate = old_hourly_rate
            room.features = old_features
            return UpdateRoomOutput(
                room=None,
                success=False,
                message=str(exc)
            )

        # Step 4: Save updated entity
        self.room_repo.save(room)

        return UpdateRoomOutput(
            room=room,
            success=True,
            message="Room specifications updated successfully."
        )
