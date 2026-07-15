"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/book_room.py

Use cases contain application-specific business logic. They orchestrate flow
from entities and ports. DTOs are used for receiving inputs and delivering outputs.
"""
from dataclasses import dataclass
from datetime import datetime
import uuid

from src.entities.reservation import Reservation, ReservationStatus
from src.use_cases.interfaces.room_repository import RoomRepository
from src.use_cases.interfaces.reservation_repository import ReservationRepository


@dataclass
class BookRoomInput:
    """Input Data Transfer Object for renting/booking a room."""
    room_id: str
    user_id: str
    start_time: datetime
    end_time: datetime
    group_size: int


@dataclass
class BookRoomOutput:
    """Output Data Transfer Object returned upon execution of BookRoomUseCase."""
    reservation: Reservation | None
    success: bool
    message: str


class BookRoomUseCase:
    """Orchestrates room reservation workflows enforcing capacity and scheduling rules."""

    def __init__(self, room_repo: RoomRepository, reservation_repo: ReservationRepository) -> None:
        self.room_repo = room_repo
        self.reservation_repo = reservation_repo

    def execute(self, input_data: BookRoomInput) -> BookRoomOutput:
        # Step 1: Retrieve room details from abstract repository interface (port)
        room = self.room_repo.get_by_id(input_data.room_id)
        if room is None:
            return BookRoomOutput(
                reservation=None,
                success=False,
                message=f"Room '{input_data.room_id}' not found."
            )

        # Step 2: Validate if the room is active and not under maintenance (business rule)
        if not room.is_available:
            return BookRoomOutput(
                reservation=None,
                success=False,
                message=f"Room '{room.name}' is currently out of service for maintenance."
            )

        # Step 3: Validate if room capacity can accommodate the group size (business rule)
        if not room.can_accommodate(input_data.group_size):
            return BookRoomOutput(
                reservation=None,
                success=False,
                message=f"Room '{room.name}' capacity ({room.capacity}) is insufficient for {input_data.group_size} people."
            )

        # Step 4: Verify scheduling conflicts with existing reservations (business rule)
        clash = self.reservation_repo.check_clash(
            room_id=input_data.room_id,
            start_time=input_data.start_time,
            end_time=input_data.end_time
        )
        if clash:
            return BookRoomOutput(
                reservation=None,
                success=False,
                message=f"Room '{room.name}' is already reserved during the requested time period."
            )

        # Step 5: Construct reservation entity using UUID generator
        reservation = Reservation(
            id=str(uuid.uuid4()),
            room_id=input_data.room_id,
            user_id=input_data.user_id,
            start_time=input_data.start_time,
            end_time=input_data.end_time,
            status=ReservationStatus.CONFIRMED
        )

        try:
            # Enforce validation invariants on the entity (e.g. start_time < end_time, not in past)
            reservation.validate()
        except ValueError as exc:
            return BookRoomOutput(
                reservation=None,
                success=False,
                message=str(exc)
            )

        # Step 6: Persist the new reservation using the abstract port
        self.reservation_repo.save(reservation)

        return BookRoomOutput(
            reservation=reservation,
            success=True,
            message="Reservation confirmed successfully."
        )
