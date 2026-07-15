"""
=============================================================================
LAYER 3: INTERFACE ADAPTERS — Presenters
=============================================================================
File: src/interface_adapters/presenters/room_presenter.py

Converts Room domain entities into plain Python types for delivery mechanisms.
"""
from typing import Any, Dict, List

from src.entities.room import Room


class RoomPresenter:
    """Provides methods to format Room entity data."""

    @staticmethod
    def to_dict(room: Room) -> Dict[str, Any]:
        """Convert a Room entity into a dictionary structure."""
        return {
            "id": room.id,
            "name": room.name,
            "capacity": room.capacity,
            "hourly_rate": room.hourly_rate,
            "features": room.features,
            "is_available": room.is_available,
        }

    @staticmethod
    def to_list(rooms: List[Room]) -> List[Dict[str, Any]]:
        """Convert a list of Room entities into dictionaries."""
        return [RoomPresenter.to_dict(r) for r in rooms]
