"""
=============================================================================
LAYER 1: DOMAIN ENTITIES (Core Business Logic)
=============================================================================
File: src/entities/reservation.py

Entities encode enterprise-wide business rules. This file contains the
Reservation status definitions and the core Reservation model containing
invariants such as duration rules and cancellation validations.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class ReservationStatus(Enum):
    """Possible operational states of a Reservation in our business domain."""
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


@dataclass
class Reservation:
    """
    Domain entity representing a booking reservation for a room by a user.
    Protects its own invariants such as past time booking boundaries.
    """
    id: str
    room_id: str
    user_id: str
    start_time: datetime
    end_time: datetime
    status: ReservationStatus = ReservationStatus.CONFIRMED

    def validate(self) -> bool:
        """
        Validate intrinsic business rules of a reservation.

        Business invariants:
        - The booking must start before it ends.
        - The booking cannot be created for a time in the past.
        """
        if self.start_time >= self.end_time:
            raise ValueError("Start time must be strictly before end time.")

        # Allow a small grace period so that immediate command-line bookings do not fail
        if self.start_time < datetime.now() - timedelta(minutes=1):
            raise ValueError("Cannot book a room in the past.")
        return True

    @property
    def duration_in_hours(self) -> float:
        """Calculate reservation length in decimal hours as domain business logic."""
        duration = self.end_time - self.start_time
        return max(0.0, duration.total_seconds() / 3600.0)

    def calculate_total_cost(self, room_hourly_rate: float) -> float:
        """Compute the total booking cost based on duration and room hourly rate."""
        return round(self.duration_in_hours * room_hourly_rate, 2)

    def cancel(self) -> None:
        """
        Business Rule: Cancel a reservation only if it has not already finished.

        A past reservation cannot be cancelled because its time window has already closed.
        """
        if self.end_time < datetime.now():
            raise ValueError("Cannot cancel a past reservation.")
        self.status = ReservationStatus.CANCELLED

    def is_currently_active(self) -> bool:
        """Check if the reservation is active now and still confirmed."""
        now = datetime.now()
        return self.status == ReservationStatus.CONFIRMED and self.start_time <= now <= self.end_time
