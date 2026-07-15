"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/toggle_maintenance.py

Use case to toggle a room's operational status (available vs under maintenance).
"""
from dataclasses import dataclass

from src.entities.room import Room
from src.use_cases.interfaces.room_repository import RoomRepository


@dataclass
class ToggleMaintenanceInput:
    """Input Data Transfer Object for toggling room maintenance state."""
    room_id: str


@dataclass
class ToggleMaintenanceOutput:
    """Output Data Transfer Object returned from ToggleMaintenanceUseCase."""
    room: Room | None
    success: bool
    message: str


class ToggleMaintenanceUseCase:
    """Orchestrates maintenance status toggles on meeting spaces."""

    def __init__(self, room_repo: RoomRepository) -> None:
        self.room_repo = room_repo

    def execute(self, input_data: ToggleMaintenanceInput) -> ToggleMaintenanceOutput:
        # Step 1: Find the room
        room = self.room_repo.get_by_id(input_data.room_id)
        if room is None:
            return ToggleMaintenanceOutput(
                room=None,
                success=False,
                message=f"Room '{input_data.room_id}' not found."
            )

        # Step 2: Toggle the operational status on the entity
        room.toggle_maintenance()

        # Step 3: Persist changes
        self.room_repo.save(room)

        status_str = "Operational" if room.is_available else "Under Maintenance"
        return ToggleMaintenanceOutput(
            room=room,
            success=True,
            message=f"Room maintenance state toggled. Status: {status_str}."
        )
