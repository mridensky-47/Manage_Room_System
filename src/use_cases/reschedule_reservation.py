"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/reschedule_reservation.py

Handles updates to reservation schedules, checking for scheduling clashes while
avoiding clashing against itself.
"""
from dataclasses import dataclass
from datetime import datetime

from src.entities.reservation import Reservation, ReservationStatus
from src.use_cases.interfaces.reservation_repository import ReservationRepository


@dataclass
class RescheduleReservationInput:
    """Input Data Transfer Object containing details to reschedule a booking."""
    reservation_id: str
    new_start_time: datetime
    new_end_time: datetime
    user_id: str
    is_admin: bool = False


@dataclass
class RescheduleReservationOutput:
    """Output Data Transfer Object returned from RescheduleReservationUseCase."""
    reservation: Reservation | None
    success: bool
    message: str


class RescheduleReservationUseCase:
    """Orchestrates room rescheduling checking invariants and avoiding self-overlap lockouts."""

    def __init__(self, reservation_repo: ReservationRepository) -> None:
        self.reservation_repo = reservation_repo

    def execute(self, input_data: RescheduleReservationInput) -> RescheduleReservationOutput:
        # Step 1: Retrieve booking records
        reservation = self.reservation_repo.get_by_id(input_data.reservation_id)
        if reservation is None:
            return RescheduleReservationOutput(
                reservation=None,
                success=False,
                message=f"Reservation '{input_data.reservation_id}' not found."
            )

        # Step 2: Validate if reservation has already been cancelled
        if reservation.status == ReservationStatus.CANCELLED:
            return RescheduleReservationOutput(
                reservation=None,
                success=False,
                message="Cannot reschedule a cancelled reservation."
            )

        # Step 3: Validate if reservation is in the past
        if reservation.end_time < datetime.now():
            return RescheduleReservationOutput(
                reservation=None,
                success=False,
                message="Cannot reschedule a past reservation."
            )

        # Step 4: Verify user authorization (owner or administrator role)
        if reservation.user_id != input_data.user_id and not input_data.is_admin:
            return RescheduleReservationOutput(
                reservation=None,
                success=False,
                message="Unauthorized: Only the booking owner or an admin can reschedule this reservation."
            )

        # Step 5: Check scheduling conflicts in the new timeframe
        # We temporarily change the reservation status to CANCELLED in-memory to prevent it clashing with itself.
        old_status = reservation.status
        reservation.status = ReservationStatus.CANCELLED
        try:
            clash = self.reservation_repo.check_clash(
                room_id=reservation.room_id,
                start_time=input_data.new_start_time,
                end_time=input_data.new_end_time
            )
        finally:
            # Restore status back to original
            reservation.status = old_status

        if clash:
            return RescheduleReservationOutput(
                reservation=None,
                success=False,
                message="The room is already booked during the new requested time period."
            )

        # Step 6: Validate the new dates on the entity and persist changes
        old_start = reservation.start_time
        old_end = reservation.end_time
        reservation.start_time = input_data.new_start_time
        reservation.end_time = input_data.new_end_time

        try:
            # Enforce validation rules on the entity
            reservation.validate()
        except ValueError as exc:
            # Revert state changes in case of invalid parameters
            reservation.start_time = old_start
            reservation.end_time = old_end
            return RescheduleReservationOutput(
                reservation=None,
                success=False,
                message=str(exc)
            )

        # Step 7: Save the rescheduled booking
        self.reservation_repo.save(reservation)

        return RescheduleReservationOutput(
            reservation=reservation,
            success=True,
            message="Reservation rescheduled successfully."
        )
