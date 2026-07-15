"""
Unit tests for Room Management Domain Entities.
Asserts business validation rules and invariants without database/framework dependencies.
"""
from datetime import datetime, timedelta
import pytest

from src.entities.room import Room
from src.entities.reservation import Reservation, ReservationStatus
from src.entities.user import User


class TestRoomEntity:
    def test_room_validation_valid(self) -> None:
        room = Room(id="1", name="Room A", capacity=5, hourly_rate=20.0)
        assert room.validate() is True

    def test_room_validation_invalid_name(self) -> None:
        room = Room(id="1", name="   ", capacity=5, hourly_rate=20.0)
        with pytest.raises(ValueError, match="name cannot be empty"):
            room.validate()

    def test_room_validation_invalid_capacity(self) -> None:
        room = Room(id="1", name="Room A", capacity=0, hourly_rate=20.0)
        with pytest.raises(ValueError, match="capacity must be greater than zero"):
            room.validate()

    def test_room_validation_invalid_rate(self) -> None:
        room = Room(id="1", name="Room A", capacity=5, hourly_rate=-1.0)
        with pytest.raises(ValueError, match="rate cannot be negative"):
            room.validate()

    def test_toggle_maintenance(self) -> None:
        room = Room(id="1", name="Room A", capacity=5, hourly_rate=20.0)
        assert room.is_available is True
        room.toggle_maintenance()
        assert room.is_available is False


class TestReservationEntity:
    def test_reservation_validation_valid(self) -> None:
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)
        res = Reservation(id="res1", room_id="1", user_id="u1", start_time=start, end_time=end)
        assert res.validate() is True

    def test_reservation_invalid_times(self) -> None:
        start = datetime.now() + timedelta(hours=1)
        end = start - timedelta(hours=1)
        res = Reservation(id="res1", room_id="1", user_id="u1", start_time=start, end_time=end)
        with pytest.raises(ValueError, match="Start time must be strictly before end time"):
            res.validate()

    def test_reservation_past_time(self) -> None:
        start = datetime.now() - timedelta(hours=2)
        end = start + timedelta(hours=1)
        res = Reservation(id="res1", room_id="1", user_id="u1", start_time=start, end_time=end)
        with pytest.raises(ValueError, match="Cannot book a room in the past"):
            res.validate()

    def test_duration_and_cost(self) -> None:
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2.5)  # 2.5 hours
        res = Reservation(id="res1", room_id="1", user_id="u1", start_time=start, end_time=end)
        assert res.duration_in_hours == 2.5
        assert res.calculate_total_cost(20.0) == 50.0

    def test_cancel_future_reservation(self) -> None:
        start = datetime.now() + timedelta(hours=1)
        end = start + timedelta(hours=2)
        res = Reservation(id="res1", room_id="1", user_id="u1", start_time=start, end_time=end)
        res.cancel()
        assert res.status == ReservationStatus.CANCELLED

    def test_cancel_past_reservation_fails(self) -> None:
        # We manually construct a past reservation bypassing validate check for cancellation testing
        start = datetime.now() - timedelta(hours=5)
        end = datetime.now() - timedelta(hours=3)
        res = Reservation(id="res1", room_id="1", user_id="u1", start_time=start, end_time=end)
        with pytest.raises(ValueError, match="Cannot cancel a past reservation"):
            res.cancel()


class TestUserEntity:
    def test_is_admin(self) -> None:
        admin = User(id="1", name="Admin", email="admin@test.com", role="admin")
        employee = User(id="2", name="Emp", email="emp@test.com", role="employee")
        assert admin.is_admin() is True
        assert employee.is_admin() is False
