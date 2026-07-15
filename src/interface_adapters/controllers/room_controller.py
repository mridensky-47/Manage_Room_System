"""
=============================================================================
LAYER 3: INTERFACE ADAPTERS — Controllers
=============================================================================
File: src/interface_adapters/controllers/room_controller.py

Coordinates room-related operations. Translates raw client inputs into use case
input DTOs, executes the use cases, and formats output using presenters.
"""
from typing import Any, Dict

from src.interface_adapters.presenters.room_presenter import RoomPresenter
from src.use_cases.create_room import CreateRoomInput, CreateRoomUseCase
from src.use_cases.toggle_maintenance import ToggleMaintenanceInput, ToggleMaintenanceUseCase
from src.use_cases.update_room import UpdateRoomInput, UpdateRoomUseCase
from src.use_cases.list_rooms import ListRoomsInput, ListRoomsUseCase
from src.use_cases.interfaces.room_repository import RoomRepository


class RoomController:
    """Orchestrates room administration and query use cases."""

    def __init__(self, room_repo: RoomRepository) -> None:
        self.create_use_case = CreateRoomUseCase(room_repo)
        self.update_use_case = UpdateRoomUseCase(room_repo)
        self.toggle_use_case = ToggleMaintenanceUseCase(room_repo)
        self.list_use_case = ListRoomsUseCase(room_repo)

    def create_room(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Orchestrate room registration."""
        room_id = data.get("id", "").strip()
        name = data.get("name", "").strip()
        if not room_id:
            return {"success": False, "message": "Room ID is required."}
        if not name:
            return {"success": False, "message": "Room name is required."}

        try:
            capacity = int(data.get("capacity", 0))
            hourly_rate = float(data.get("hourly_rate", 0.0))
        except ValueError:
            return {"success": False, "message": "Capacity and hourly rate must be valid numbers."}

        output = self.create_use_case.execute(
            CreateRoomInput(
                id=room_id,
                name=name,
                capacity=capacity,
                hourly_rate=hourly_rate,
                features=data.get("features", [])
            )
        )
        if not output.success:
            return {"success": False, "message": output.message}
        return {
            "success": True,
            "message": output.message,
            "room": RoomPresenter.to_dict(output.room) if output.room else None
        }

    def update_room(self, room_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Orchestrate room specification updates."""
        if not room_id:
            return {"success": False, "message": "Room ID is required."}

        capacity = data.get("capacity")
        if capacity is not None:
            try:
                capacity = int(capacity)
            except ValueError:
                return {"success": False, "message": "Capacity must be a valid number."}

        hourly_rate = data.get("hourly_rate")
        if hourly_rate is not None:
            try:
                hourly_rate = float(hourly_rate)
            except ValueError:
                return {"success": False, "message": "Hourly rate must be a valid number."}

        output = self.update_use_case.execute(
            UpdateRoomInput(
                room_id=room_id,
                name=data.get("name"),
                capacity=capacity,
                hourly_rate=hourly_rate,
                features=data.get("features")
            )
        )
        if not output.success:
            return {"success": False, "message": output.message}
        return {
            "success": True,
            "message": output.message,
            "room": RoomPresenter.to_dict(output.room) if output.room else None
        }

    def toggle_maintenance(self, room_id: str) -> Dict[str, Any]:
        """Orchestrate maintenance toggles."""
        if not room_id:
            return {"success": False, "message": "Room ID is required."}

        output = self.toggle_use_case.execute(ToggleMaintenanceInput(room_id=room_id))
        if not output.success:
            return {"success": False, "message": output.message}
        return {
            "success": True,
            "message": output.message,
            "room": RoomPresenter.to_dict(output.room) if output.room else None
        }

    def list_rooms(self, only_available: bool = False) -> Dict[str, Any]:
        """Retrieve formatted room lists."""
        output = self.list_use_case.execute(ListRoomsInput(only_available=only_available))
        return {
            "success": True,
            "rooms": RoomPresenter.to_list(output.rooms),
            "total": output.total
        }
