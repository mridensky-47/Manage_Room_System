"""
=============================================================================
LAYER 3: INTERFACE ADAPTERS — Controllers
=============================================================================
File: src/interface_adapters/controllers/reservation_controller.py

Coordinates reservation-related operations. Translates raw client inputs into
use case input DTOs, executes the use cases, and formats output using presenters.
"""
from datetime import datetime
from typing import Any, Dict

from src.interface_adapters.presenters.reservation_presenter import ReservationPresenter
from src.interface_adapters.presenters.room_presenter import RoomPresenter
from src.entities.reservation import ReservationStatus
from src.use_cases.book_room import BookRoomInput, BookRoomUseCase
from src.use_cases.cancel_reservation import CancelReservationInput, CancelReservationUseCase
from src.use_cases.list_reservations import ListReservationsInput, ListReservationsUseCase
from src.use_cases.reschedule_reservation import RescheduleReservationInput, RescheduleReservationUseCase
from src.use_cases.search_available_rooms import SearchAvailableRoomsInput, SearchAvailableRoomsUseCase
from src.use_cases.interfaces.room_repository import RoomRepository
from src.use_cases.interfaces.reservation_repository import ReservationRepository


class ReservationController:
    """Orchestrates room reservation workflows and search use cases."""

    def __init__(self, room_repo: RoomRepository, reservation_repo: ReservationRepository) -> None:
        self.book_use_case = BookRoomUseCase(room_repo, reservation_repo)
        self.cancel_use_case = CancelReservationUseCase(reservation_repo)
        self.reschedule_use_case = RescheduleReservationUseCase(reservation_repo)
        self.list_use_case = ListReservationsUseCase(reservation_repo)
        self.search_use_case = SearchAvailableRoomsUseCase(room_repo, reservation_repo)

    def book_room(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Book/Rent a room."""
        room_id = data.get("room_id", "").strip()
        user_id = data.get("user_id", "").strip()
        if not room_id or not user_id:
            return {"success": False, "message": "Room ID and User ID are required."}

        try:
            group_size = int(data.get("group_size", 0))
        except ValueError:
            return {"success": False, "message": "Group size must be a valid integer."}

        start_time = data.get("start_time")
        end_time = data.get("end_time")
        if not isinstance(start_time, datetime) or not isinstance(end_time, datetime):
            return {"success": False, "message": "Start time and end time must be datetime objects."}

        output = self.book_use_case.execute(
            BookRoomInput(
                room_id=room_id,
                user_id=user_id,
                start_time=start_time,
                end_time=end_time,
                group_size=group_size
            )
        )
        if not output.success:
            return {"success": False, "message": output.message}
        return {
            "success": True,
            "message": output.message,
            "reservation": ReservationPresenter.to_dict(output.reservation) if output.reservation else None
        }

    def cancel_reservation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Cancel an existing reservation."""
        reservation_id = data.get("reservation_id", "").strip()
        user_id = data.get("user_id", "").strip()
        is_admin = bool(data.get("is_admin", False))

        if not reservation_id or not user_id:
            return {"success": False, "message": "Reservation ID and User ID are required."}

        output = self.cancel_use_case.execute(
            CancelReservationInput(
                reservation_id=reservation_id,
                user_id=user_id,
                is_admin=is_admin
            )
        )
        return {
            "success": output.success,
            "message": output.message
        }

    def reschedule_reservation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Reschedule a reservation."""
        reservation_id = data.get("reservation_id", "").strip()
        user_id = data.get("user_id", "").strip()
        is_admin = bool(data.get("is_admin", False))

        new_start = data.get("new_start_time")
        new_end = data.get("new_end_time")

        if not reservation_id or not user_id:
            return {"success": False, "message": "Reservation ID and User ID are required."}
        if not isinstance(new_start, datetime) or not isinstance(new_end, datetime):
            return {"success": False, "message": "New start time and end time must be datetime objects."}

        output = self.reschedule_use_case.execute(
            RescheduleReservationInput(
                reservation_id=reservation_id,
                new_start_time=new_start,
                new_end_time=new_end,
                user_id=user_id,
                is_admin=is_admin
            )
        )
        if not output.success:
            return {"success": False, "message": output.message}
        return {
            "success": True,
            "message": output.message,
            "reservation": ReservationPresenter.to_dict(output.reservation) if output.reservation else None
        }

    def _parse_status(self, status_value: Any) -> ReservationStatus | None:
        """Convert a provided status value into a ReservationStatus enum, if possible."""
        if status_value is None:
            return None
        if isinstance(status_value, ReservationStatus):
            return status_value
        if isinstance(status_value, str):
            try:
                return ReservationStatus[status_value.strip().upper()]
            except KeyError:
                return None
        return None

    def list_reservations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """List and optionally filter reservations by user, room, or status."""
        status = data.get("status")
        parsed_status = self._parse_status(status)

        if status is not None and parsed_status is None:
            return {
                "success": False,
                "message": f"Invalid reservation status: {status}",
                "reservations": []
            }

        output = self.list_use_case.execute(
            ListReservationsInput(
                user_id=data.get("user_id"),
                room_id=data.get("room_id"),
                status=parsed_status
            )
        )
        return {
            "success": True,
            "message": output.message,
            "reservations": ReservationPresenter.to_list(output.reservations)
        }

    def search_rooms(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Search available rooms matching capacity and feature constraints."""
        start_time = data.get("start_time")
        end_time = data.get("end_time")
        if not isinstance(start_time, datetime) or not isinstance(end_time, datetime):
            return {"success": False, "message": "Start time and end time must be datetime objects."}

        try:
            min_capacity = int(data.get("min_capacity", 0))
        except ValueError:
            return {"success": False, "message": "Minimum capacity must be a valid integer."}

        output = self.search_use_case.execute(
            SearchAvailableRoomsInput(
                start_time=start_time,
                end_time=end_time,
                min_capacity=min_capacity,
                required_features=data.get("required_features", [])
            )
        )
        if not output.success:
            return {"success": False, "message": output.message}
        return {
            "success": True,
            "rooms": RoomPresenter.to_list(output.rooms),
            "message": output.message
        }
