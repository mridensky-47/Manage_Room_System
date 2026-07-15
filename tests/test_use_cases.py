"""
Unit tests for Room Management Use Cases.
Adheres to the Clean Architecture testing practices of clean-architecture-pet-project.
Uses InMemory repositories for zero-I/O, fast, and deterministic tests.
Comments are written in English.
"""
import sys
import os
from datetime import datetime, timedelta
import pytest

# Append root directory to sys.path to resolve imports cleanly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.entities.room import Room
from src.entities.reservation import Reservation, ReservationStatus
from src.interface_adapters.controllers.reservation_controller import ReservationController
from src.interface_adapters.repositories.in_memory_room_repo import InMemoryRoomRepository
from src.interface_adapters.repositories.in_memory_reservation_repo import InMemoryReservationRepository

from src.use_cases.book_room import BookRoomUseCase, BookRoomInput
from src.use_cases.cancel_reservation import CancelReservationUseCase, CancelReservationInput
from src.use_cases.search_available_rooms import SearchAvailableRoomsUseCase, SearchAvailableRoomsInput
from src.use_cases.reschedule_reservation import RescheduleReservationUseCase, RescheduleReservationInput
from src.use_cases.create_room import CreateRoomUseCase, CreateRoomInput
from src.use_cases.list_reservations import ListReservationsUseCase, ListReservationsInput
from src.use_cases.toggle_maintenance import ToggleMaintenanceUseCase, ToggleMaintenanceInput
from src.use_cases.update_room import UpdateRoomUseCase, UpdateRoomInput
from src.use_cases.list_rooms import ListRoomsUseCase, ListRoomsInput



@pytest.fixture
def room_repo():
    """Provides a clean, isolated room repository."""
    return InMemoryRoomRepository()


@pytest.fixture
def reservation_repo():
    """Provides a clean, isolated reservation repository."""
    return InMemoryReservationRepository()


@pytest.fixture
def seed_rooms(room_repo):
    """Seeds typical rooms for use-case testing."""
    room1 = Room(id="1", name="Small Room", capacity=2, hourly_rate=10.0, features=["Whiteboard"])
    room2 = Room(id="2", name="Large Room", capacity=10, hourly_rate=30.0, features=["Projector", "AC"])
    room3 = Room(id="3", name="Maintenance Room", capacity=5, hourly_rate=20.0, features=["TV Screen"], is_available=False)
    room_repo.save(room1)
    room_repo.save(room2)
    room_repo.save(room3)
    return [room1, room2, room3]


# =============================================================================
# BOOK ROOM USE CASE TESTS
# =============================================================================

class TestBookRoomUseCase:
    def test_successful_booking(self, room_repo, reservation_repo, seed_rooms):
        uc = BookRoomUseCase(room_repo, reservation_repo)
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)
        
        input_dto = BookRoomInput(
            room_id="1",
            user_id="user1",
            start_time=start,
            end_time=end,
            group_size=2
        )
        output = uc.execute(input_dto)
        
        assert output.success is True
        assert output.reservation is not None
        assert output.reservation.room_id == "1"
        assert output.reservation.user_id == "user1"
        assert output.reservation.status == ReservationStatus.CONFIRMED

    def test_room_not_found(self, room_repo, reservation_repo):
        uc = BookRoomUseCase(room_repo, reservation_repo)
        input_dto = BookRoomInput(
            room_id="999",
            user_id="user1",
            start_time=datetime.now() + timedelta(hours=1),
            end_time=datetime.now() + timedelta(hours=2),
            group_size=2
        )
        output = uc.execute(input_dto)
        assert output.success is False
        assert "not found" in output.message

    def test_room_under_maintenance(self, room_repo, reservation_repo, seed_rooms):
        uc = BookRoomUseCase(room_repo, reservation_repo)
        input_dto = BookRoomInput(
            room_id="3",
            user_id="user1",
            start_time=datetime.now() + timedelta(hours=1),
            end_time=datetime.now() + timedelta(hours=2),
            group_size=2
        )
        output = uc.execute(input_dto)
        assert output.success is False
        assert "maintenance" in output.message

    def test_capacity_insufficient(self, room_repo, reservation_repo, seed_rooms):
        uc = BookRoomUseCase(room_repo, reservation_repo)
        input_dto = BookRoomInput(
            room_id="1",
            user_id="user1",
            start_time=datetime.now() + timedelta(hours=1),
            end_time=datetime.now() + timedelta(hours=2),
            group_size=5  # Small room capacity is 2
        )
        output = uc.execute(input_dto)
        assert output.success is False
        assert "capacity" in output.message

    def test_scheduling_clash(self, room_repo, reservation_repo, seed_rooms):
        uc = BookRoomUseCase(room_repo, reservation_repo)
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)

        # Confirm first reservation
        first_dto = BookRoomInput("1", "user1", start, end, 2)
        uc.execute(first_dto)

        # Attempt overlapping reservation
        clashing_dto = BookRoomInput("1", "user2", start + timedelta(minutes=30), end + timedelta(hours=1), 2)
        output = uc.execute(clashing_dto)
        
        assert output.success is False
        assert "already reserved" in output.message

    def test_past_booking_fails(self, room_repo, reservation_repo, seed_rooms):
        uc = BookRoomUseCase(room_repo, reservation_repo)
        input_dto = BookRoomInput(
            room_id="1",
            user_id="user1",
            start_time=datetime.now() - timedelta(hours=5),
            end_time=datetime.now() - timedelta(hours=3),
            group_size=2
        )
        output = uc.execute(input_dto)
        assert output.success is False
        assert "past" in output.message


# =============================================================================
# CANCEL RESERVATION USE CASE TESTS
# =============================================================================

class TestCancelReservationUseCase:
    def test_owner_cancels_reservation(self, reservation_repo):
        res = Reservation("res123", "1", "user1", datetime.now() + timedelta(hours=1), datetime.now() + timedelta(hours=2))
        reservation_repo.save(res)

        uc = CancelReservationUseCase(reservation_repo)
        output = uc.execute(CancelReservationInput("res123", "user1", is_admin=False))

        assert output.success is True
        assert res.status == ReservationStatus.CANCELLED

    def test_admin_cancels_others_reservation(self, reservation_repo):
        res = Reservation("res123", "1", "user1", datetime.now() + timedelta(hours=1), datetime.now() + timedelta(hours=2))
        reservation_repo.save(res)

        uc = CancelReservationUseCase(reservation_repo)
        output = uc.execute(CancelReservationInput("res123", "admin_user", is_admin=True))

        assert output.success is True
        assert res.status == ReservationStatus.CANCELLED

    def test_unauthorized_user_fails_cancellation(self, reservation_repo):
        res = Reservation("res123", "1", "user1", datetime.now() + timedelta(hours=1), datetime.now() + timedelta(hours=2))
        reservation_repo.save(res)

        uc = CancelReservationUseCase(reservation_repo)
        output = uc.execute(CancelReservationInput("res123", "user2", is_admin=False))

        assert output.success is False
        assert "Unauthorized" in output.message
        assert res.status == ReservationStatus.CONFIRMED

    def test_cannot_cancel_past_reservation(self, reservation_repo):
        # We bypass validate when creating past reservation for testing cancellation of past reservations
        res = Reservation("res123", "1", "user1", datetime.now() - timedelta(hours=5), datetime.now() - timedelta(hours=4))
        reservation_repo.save(res)

        uc = CancelReservationUseCase(reservation_repo)
        output = uc.execute(CancelReservationInput("res123", "user1", is_admin=False))

        assert output.success is False
        assert "past" in output.message


# =============================================================================
# SEARCH AVAILABLE ROOMS USE CASE TESTS
# =============================================================================

class TestSearchAvailableRoomsUseCase:
    def test_search_finds_unbooked_rooms(self, room_repo, reservation_repo, seed_rooms):
        uc = SearchAvailableRoomsUseCase(room_repo, reservation_repo)
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)

        # Booking room 1 in this period
        reservation_repo.save(Reservation("res1", "1", "user1", start, end))

        output = uc.execute(SearchAvailableRoomsInput(
            start_time=start,
            end_time=end,
            min_capacity=2,
            required_features=[]
        ))

        # Room 1 is booked. Room 2 is free. Room 3 is out of service.
        assert output.success is True
        assert len(output.rooms) == 1
        assert output.rooms[0].id == "2"

    def test_search_filters_by_capacity_and_features(self, room_repo, reservation_repo, seed_rooms):
        uc = SearchAvailableRoomsUseCase(room_repo, reservation_repo)
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)

        output = uc.execute(SearchAvailableRoomsInput(
            start_time=start,
            end_time=end,
            min_capacity=5,
            required_features=["Projector"]
        ))
        
        # Room 1: capacity 2. Room 2: capacity 10 + Projector. Room 3: Maintenance.
        assert len(output.rooms) == 1
        assert output.rooms[0].id == "2"


# =============================================================================
# RESCHEDULE RESERVATION USE CASE TESTS
# =============================================================================

class TestRescheduleReservationUseCase:
    def test_successful_reschedule(self, reservation_repo):
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)
        res = Reservation("res123", "1", "user1", start, end)
        reservation_repo.save(res)

        new_start = datetime.now() + timedelta(hours=5)
        new_end = new_start + timedelta(hours=2)

        uc = RescheduleReservationUseCase(reservation_repo)
        output = uc.execute(RescheduleReservationInput("res123", new_start, new_end, "user1"))

        assert output.success is True
        assert res.start_time == new_start
        assert res.end_time == new_end

    def test_self_clash_is_ignored(self, reservation_repo):
        # Checks that moving scheduling boundaries slightly, overlapping with its own old time, does not clash
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=3)
        res = Reservation("res123", "1", "user1", start, end)
        reservation_repo.save(res)

        new_start = start + timedelta(hours=1)  # Overlaps with old [start, end]
        new_end = end + timedelta(hours=1)

        uc = RescheduleReservationUseCase(reservation_repo)
        output = uc.execute(RescheduleReservationInput("res123", new_start, new_end, "user1"))

        assert output.success is True
        assert res.start_time == new_start

    def test_clash_with_other_reservation(self, reservation_repo):
        start1 = datetime.now() + timedelta(hours=1)
        end1 = start1 + timedelta(hours=2)
        res1 = Reservation("res1", "1", "user1", start1, end1)
        
        start2 = datetime.now() + timedelta(hours=5)
        end2 = start2 + timedelta(hours=2)
        res2 = Reservation("res2", "1", "user2", start2, end2)

        reservation_repo.save(res1)
        reservation_repo.save(res2)

        # Attempt to reschedule res1 to overlap with res2
        uc = RescheduleReservationUseCase(reservation_repo)
        output = uc.execute(RescheduleReservationInput("res1", start2, end2, "user1"))

        assert output.success is False
        assert "already booked" in output.message
        assert res1.start_time == start1


# =============================================================================
# MANAGE ROOM USE CASES TESTS
# =============================================================================

class TestManageRoomUseCases:
    def test_create_room_successfully(self, room_repo):
        uc = CreateRoomUseCase(room_repo)
        input_dto = CreateRoomInput("10", "New Room", 15, 50.0, ["Smartboard"])
        output = uc.execute(input_dto)

        assert output.success is True
        assert output.room is not None
        assert output.room.name == "New Room"
        assert room_repo.get_by_id("10") is not None

    def test_create_room_id_collision(self, room_repo, seed_rooms):
        uc = CreateRoomUseCase(room_repo)
        input_dto = CreateRoomInput("1", "Collision Room", 15, 50.0, [])
        output = uc.execute(input_dto)

        assert output.success is False
        assert "already exists" in output.message

    def test_toggle_maintenance(self, room_repo, seed_rooms):
        room = room_repo.get_by_id("1")
        assert room.is_available is True

        uc = ToggleMaintenanceUseCase(room_repo)
        output = uc.execute(ToggleMaintenanceInput("1"))

        assert output.success is True
        assert room.is_available is False

    def test_update_room_details(self, room_repo, seed_rooms):
        room = room_repo.get_by_id("1")
        assert room.name == "Small Room"
        assert room.capacity == 2

        uc = UpdateRoomUseCase(room_repo)
        output = uc.execute(UpdateRoomInput(
            room_id="1",
            name="Super Small Room",
            capacity=1,
            hourly_rate=12.0,
            features=["Whiteboard", "Markers"]
        ))

        assert output.success is True
        assert room.name == "Super Small Room"
        assert room.capacity == 1
        assert room.hourly_rate == 12.0
        assert "Markers" in room.features


# =============================================================================
# LIST ROOMS USE CASE TESTS
# =============================================================================

class TestListRoomsUseCase:
    def test_list_all_rooms(self, room_repo, seed_rooms):
        uc = ListRoomsUseCase(room_repo)
        output = uc.execute(ListRoomsInput(only_available=False))
        assert output.total == 3
        assert len(output.rooms) == 3

    def test_list_only_available_rooms(self, room_repo, seed_rooms):
        uc = ListRoomsUseCase(room_repo)
        output = uc.execute(ListRoomsInput(only_available=True))
        assert output.total == 2
        assert all(r.is_available for r in output.rooms)


class TestListReservationsUseCase:
    def test_list_all_reservations(self, reservation_repo):
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)
        res1 = Reservation("res1", "1", "user1", start, end)
        res2 = Reservation("res2", "2", "user2", start + timedelta(hours=3), end + timedelta(hours=3))
        reservation_repo.save(res1)
        reservation_repo.save(res2)

        uc = ListReservationsUseCase(reservation_repo)
        output = uc.execute(ListReservationsInput())

        assert output.success is True
        assert len(output.reservations) == 2

    def test_list_reservations_by_status_string(self, reservation_repo):
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)
        cancelled_res = Reservation("res1", "1", "user1", start, end, ReservationStatus.CANCELLED)
        active_res = Reservation("res2", "2", "user2", start + timedelta(hours=3), end + timedelta(hours=3))
        reservation_repo.save(cancelled_res)
        reservation_repo.save(active_res)

        controller = ReservationController(InMemoryRoomRepository(), reservation_repo)
        result = controller.list_reservations({"status": "CANCELLED"})

        assert result["success"] is True
        assert len(result["reservations"]) == 1
        assert result["reservations"][0]["status"] == "CANCELLED"

