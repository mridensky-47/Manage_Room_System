"""
=============================================================================
LAYER 3: INTERFACE ADAPTERS (Data & Interface Translations)
=============================================================================
File: src/interface_adapters/repositories/in_memory_reservation_repo.py

Adapters implement the abstract ports defined in Layer 2 (Use Cases).
Here, we implement the abstract ReservationRepository interface using a simple Python dictionary.
This allows high-performance, I/O-free data operations for testing and development.
"""
from datetime import datetime
from typing import List, Optional

from src.use_cases.interfaces.reservation_repository import ReservationRepository
from src.entities.reservation import Reservation, ReservationStatus


class InMemoryReservationRepository(ReservationRepository):
    """
    In-memory data adapter implementing the ReservationRepository port.
    Simulates reservation records stored in a database table.
    """

    def __init__(self) -> None:
        # Private dictionary storing primary keys mapping ID -> Reservation entity
        self._reservations: dict[str, Reservation] = {}

    def save(self, reservation: Reservation) -> None:
        """Insert or update a reservation entry in-memory."""
        self._reservations[reservation.id] = reservation

    def get_by_id(self, reservation_id: str) -> Optional[Reservation]:
        """Fetch a specific reservation by its unique identifier."""
        return self._reservations.get(reservation_id)

    def check_clash(self, room_id: str, start_time: datetime, end_time: datetime) -> bool:
        """
        Validate if there is any overlapping confirmed reservation.
        Two intervals overlap if (StartA < EndB) AND (StartB < EndA)
        and the reservation has a status of CONFIRMED.
        """
        for res in self._reservations.values():
            if res.room_id == room_id and res.status == ReservationStatus.CONFIRMED:
                if start_time < res.end_time and res.start_time < end_time:
                    return True
        return False

    def get_by_user_id(self, user_id: str) -> List[Reservation]:
        """Filter and retrieve bookings associated with a specific user."""
        return [res for res in self._reservations.values() if res.user_id == user_id]

    def get_all(self) -> List[Reservation]:
        """Retrieve all reservations stored in the system (useful for listings and auditing)."""
        return list(self._reservations.values())
