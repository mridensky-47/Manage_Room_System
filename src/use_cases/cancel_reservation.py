"""
=============================================================================
LAYER 2: USE CASES (Application Business Rules)
=============================================================================
File: src/use_cases/cancel_reservation.py

Cancels an existing reservation, ensuring the cancellation conforms to business
rules and user credentials authorization checks.
"""
from dataclasses import dataclass

from src.entities.reservation import ReservationStatus
from src.use_cases.interfaces.reservation_repository import ReservationRepository


@dataclass
class CancelReservationInput:
    """Input Data Transfer Object containing criteria to cancel a booking."""
    reservation_id: str
    user_id: str
    is_admin: bool = False


@dataclass
class CancelReservationOutput:
    """Output Data Transfer Object returned from CancelReservationUseCase."""
    success: bool
    message: str


class CancelReservationUseCase:
    """Orchestrates reservation cancellation, validating user access rights and time constraints."""

    def __init__(self, reservation_repo: ReservationRepository) -> None:
        self.reservation_repo = reservation_repo

    def execute(self, input_data: CancelReservationInput) -> CancelReservationOutput:
        # Step 1: Retrieve booking records from persistence interface
        reservation = self.reservation_repo.get_by_id(input_data.reservation_id)
        if reservation is None:
            return CancelReservationOutput(
                success=False,
                message=f"Reservation '{input_data.reservation_id}' not found."
            )

        # Step 2: Validate if reservation has already been cancelled
        if reservation.status == ReservationStatus.CANCELLED:
            return CancelReservationOutput(
                success=False,
                message="Reservation is already cancelled."
            )

        # Step 3: Validate user authorization (ownership check or administrator permissions)
        if reservation.user_id != input_data.user_id and not input_data.is_admin:
            return CancelReservationOutput(
                success=False,
                message="Unauthorized: Only the booking owner or an admin can cancel this reservation."
            )

        # Step 4: Trigger the cancellation state transition inside the entity
        # (This enforces the entity business rule 'Cannot cancel a past reservation')
        try:
            reservation.cancel()
        except ValueError as exc:
            return CancelReservationOutput(
                success=False,
                message=str(exc)
            )

        # Step 5: Save updated entity state
        self.reservation_repo.save(reservation)

        return CancelReservationOutput(
            success=True,
            message="Reservation cancelled successfully."
        )
