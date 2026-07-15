"""
=============================================================================
LAYER 3: INTERFACE ADAPTERS — Presenters
=============================================================================
File: src/interface_adapters/presenters/reservation_presenter.py

Converts Reservation domain entities into plain Python types for delivery mechanisms.
"""
from typing import Any, Dict, List

from src.entities.reservation import Reservation


class ReservationPresenter:
    """Provides methods to format Reservation entity data."""

    @staticmethod
    def to_dict(reservation: Reservation) -> Dict[str, Any]:
        """Convert a Reservation entity into a dictionary structure."""
        return {
            "id": reservation.id,
            "room_id": reservation.room_id,
            "user_id": reservation.user_id,
            "start_time": reservation.start_time.isoformat(),
            "end_time": reservation.end_time.isoformat(),
            "status": reservation.status.value,
            "duration_in_hours": reservation.duration_in_hours,
        }

    @staticmethod
    def to_list(reservations: List[Reservation]) -> List[Dict[str, Any]]:
        """Convert a list of Reservation entities into dictionaries."""
        return [ReservationPresenter.to_dict(r) for r in reservations]
