"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/list_reservations.py

Retrieves and filters reservations registered in the system.
"""
from dataclasses import dataclass
from typing import List, Optional

from src.entities.reservation import Reservation, ReservationStatus
from src.use_cases.interfaces.reservation_repository import ReservationRepository


@dataclass
class ListReservationsInput:
    """Input Data Transfer Object for listing/filtering reservations."""
    user_id: str | None = None
    room_id: str | None = None
    status: ReservationStatus | None = None


@dataclass
class ListReservationsOutput:
    """Output Data Transfer Object containing filtered reservation list."""
    reservations: List[Reservation]
    success: bool
    message: str


class ListReservationsUseCase:
    """Orchestrates reservation listing and optional filtering by user, room, or status."""

    def __init__(self, reservation_repo: ReservationRepository) -> None:
        self.reservation_repo = reservation_repo

    def execute(self, input_data: ListReservationsInput) -> ListReservationsOutput:
        # Fetch all reservations from the storage port.
        all_reservations = self.reservation_repo.get_all()

        # Apply optional filters within the application boundary.
        filtered_reservations = []
        for res in all_reservations:
            if input_data.user_id is not None and res.user_id != input_data.user_id:
                continue
            if input_data.room_id is not None and res.room_id != input_data.room_id:
                continue
            if input_data.status is not None and res.status != input_data.status:
                continue
            filtered_reservations.append(res)

        # Sort reservations by their start time so the output is predictable.
        filtered_reservations.sort(key=lambda r: r.start_time)

        return ListReservationsOutput(
            reservations=filtered_reservations,
            success=True,
            message=f"Retrieved {len(filtered_reservations)} reservation(s)."
        )
