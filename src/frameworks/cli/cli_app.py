"""
=============================================================================
LAYER 4: FRAMEWORKS & DRIVERS — Command-Line Interface
=============================================================================
File: src/frameworks/cli/cli_app.py

An interactive command-line interface for the Room Renting & Management System.
Connects human inputs to RoomController and ReservationController.
"""
from datetime import datetime, timedelta
from typing import List

from src.entities.room import Room
from src.interface_adapters.controllers.room_controller import RoomController
from src.interface_adapters.controllers.reservation_controller import ReservationController
from src.interface_adapters.repositories.in_memory_room_repo import InMemoryRoomRepository
from src.interface_adapters.repositories.in_memory_reservation_repo import InMemoryReservationRepository


class RoomManagementCLI:
    """Console application user interface using injected controllers for operations."""

    def __init__(
        self,
        room_controller: RoomController,
        reservation_controller: ReservationController,
        room_repo: InMemoryRoomRepository,
        reservation_repo: InMemoryReservationRepository
    ) -> None:
        self.room_controller = room_controller
        self.reservation_controller = reservation_controller
        self.room_repo = room_repo
        self.reservation_repo = reservation_repo

        # Default session details
        self.user_id = "user_dev_42"
        self.is_admin = False

    def seed_data(self) -> None:
        """Pre-populate our in-memory database with some realistic initial rooms."""
        self.room_repo.save(Room(
            id="1", 
            name="Turing Boardroom", 
            capacity=10, 
            hourly_rate=25.0, 
            features=["Projector", "Whiteboard", "AC"]
        ))
        self.room_repo.save(Room(
            id="2", 
            name="Lovelace Huddle Room", 
            capacity=4, 
            hourly_rate=15.0, 
            features=["TV Screen", "Whiteboard"]
        ))
        self.room_repo.save(Room(
            id="3", 
            name="Grand Auditorium", 
            capacity=100, 
            hourly_rate=75.0, 
            features=["Stage", "Sound System", "Projector", "AC"],
            is_available=False  # Out for maintenance
        ))

    def _parse_datetime(self, prompt: str, default_now: bool = False) -> datetime:
        """Helper to parse datetime from user input in standard format."""
        while True:
            val = input(prompt).strip()
            if not val and default_now:
                return datetime.now()
            try:
                return datetime.strptime(val, "%Y-%m-%d %H:%M")
            except ValueError:
                print("   [INVALID FORMAT] Please use YYYY-MM-DD HH:MM (e.g., 2026-07-08 14:30)")

    def start(self) -> None:
        print("=== WELCOME TO MANAGE ROOM RENTING SYSTEM ===")
        self.seed_data()
        
        while True:
            role_str = "ADMIN" if self.is_admin else "EMPLOYEE"
            print(f"\n--- Current User: {self.user_id} | Role: {role_str} ---")
            print("1. List Available (Operational) Rooms")
            print("2. List Reservations")
            print("3. Rent/Book a Room")
            print("4. Cancel a Reservation")
            print("5. Search Available Rooms")
            print("6. Reschedule a Reservation")
            print("7. Manage Rooms (Admin Only)")
            print("8. Toggle User Role (Employee <-> Admin)")
            print("9. Exit")
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                self.list_available_rooms()
            elif choice == "2":
                self.list_reservations()
            elif choice == "3":
                self.book_room()
            elif choice == "4":
                self.cancel_reservation()
            elif choice == "5":
                self.search_rooms()
            elif choice == "6":
                self.reschedule_reservation()
            elif choice == "7":
                if not self.is_admin:
                    print("\n[ACCESS DENIED] Room management menu requires Admin role.")
                else:
                    self.manage_rooms_menu()
            elif choice == "8":
                if not self.is_admin:
                    # Requesting administrator privileges
                    password = input("Enter admin password: ").strip()
                    if password == "admin1234":
                        self.is_admin = True
                        print("Access granted! You are now logged in as an ADMIN.")
                    else:
                        print("Access denied! Incorrect password.")
                else:
                    # De-escalating privileges
                    self.is_admin = False
                    print("You are now logged in as an EMPLOYEE.")
            elif choice == "9":
                print("Thank You!")
                break
            else:
                print("Invalid choice. Please select an option from 1 to 9.")

    def list_available_rooms(self) -> None:
        result = self.room_controller.list_rooms(only_available=True)
        print("\n--- Available Operational Spaces ---")
        rooms = result["rooms"]
        if not rooms:
            print("No rooms are currently available.")
            return
        for r in rooms:
            features_str = ", ".join(r["features"]) if r["features"] else "None"
            print(f"ID: {r['id']:<2} | Name: {r['name']:<22} | Capacity: {r['capacity']:<3} seats | Rate: ${r['hourly_rate']:<5}/hr | Amenities: {features_str}")

    def list_reservations(self) -> None:
        print("\n--- All Reservations ---")
        result = self.reservation_controller.list_reservations({})
        if not result["success"]:
            print(f"[ERROR] {result['message']}")
            return

        reservations = result["reservations"]
        if not reservations:
            print("No reservations have been made yet.")
            return

        for res in reservations:
            print(
                f"ID: {res['id']} | Room: {res['room_id']} | User: {res['user_id']} | "
                f"Status: {res['status']} | Start: {res['start_time']} | End: {res['end_time']}"
            )

    def book_room(self) -> None:
        print("\n--- New Room Reservation ---")
        room_id = input("Enter Room ID: ").strip()
        
        try:
            group_size = int(input("Enter number of attendees: "))
            start_time = self._parse_datetime("Enter start time (YYYY-MM-DD HH:MM) [Press Enter for NOW]: ", default_now=True)
            duration_hours = float(input("Booking duration (in hours): "))
            end_time = start_time + timedelta(hours=duration_hours)

            print(f"\nProcessing reservation request for Room {room_id}...")
            
            result = self.reservation_controller.book_room({
                "room_id": room_id,
                "user_id": self.user_id,
                "start_time": start_time,
                "end_time": end_time,
                "group_size": group_size
            })

            if result["success"]:
                res = result["reservation"]
                target_room = self.room_repo.get_by_id(room_id)
                # target_room is an entity instance, so we can access hourly_rate
                hourly_rate = target_room.hourly_rate if target_room else 0.0
                total_cost = res["duration_in_hours"] * hourly_rate
                
                print(f"\n[SUCCESS] {result['message']}")
                print(f"   Reservation ID: {res['id']}")
                print(f"   Room: {target_room.name if target_room else room_id}")
                print(f"   Duration: {res['duration_in_hours']:.2f} hour(s)")
                print(f"   Timeline: {start_time.strftime('%Y-%m-%d %H:%M')} to {end_time.strftime('%H:%M')}")
                print(f"   Total Estimated Cost: ${total_cost:.2f}")
            else:
                print(f"\n[RESERVATION FAILED] {result['message']}")
        except ValueError as e:
            print(f"\n[ERROR] Invalid input data: {e}")

    def cancel_reservation(self) -> None:
        print("\n--- Cancel a Reservation ---")
        reservation_id = input("Enter Reservation ID to cancel: ").strip()

        result = self.reservation_controller.cancel_reservation({
            "reservation_id": reservation_id,
            "user_id": self.user_id,
            "is_admin": self.is_admin
        })

        if result["success"]:
            print(f"\n[SUCCESS] {result['message']}")
        else:
            print(f"\n[CANCELLATION FAILED] {result['message']}")

    def search_rooms(self) -> None:
        print("\n--- Search Available Rooms ---")
        try:
            start_time = self._parse_datetime("Enter start time (YYYY-MM-DD HH:MM) [Press Enter for NOW]: ", default_now=True)
            duration_hours = float(input("Booking duration (in hours): "))
            end_time = start_time + timedelta(hours=duration_hours)
            min_capacity = int(input("Enter minimum capacity (default 0): ") or 0)
            
            features_input = input("Enter required features (comma-separated, e.g. Projector, AC) [Press Enter for none]: ").strip()
            required_features = [f.strip() for f in features_input.split(",") if f.strip()]

            print("\nSearching suitable spaces...")
            result = self.reservation_controller.search_rooms({
                "start_time": start_time,
                "end_time": end_time,
                "min_capacity": min_capacity,
                "required_features": required_features
            })

            if result["success"]:
                rooms = result["rooms"]
                print(f"\n--- Found {len(rooms)} Available Rooms ---")
                if not rooms:
                    print("No rooms match the criteria in the selected time range.")
                for r in rooms:
                    features_str = ", ".join(r["features"]) if r["features"] else "None"
                    print(f"ID: {r['id']:<2} | Name: {r['name']:<22} | Capacity: {r['capacity']:<3} seats | Rate: ${r['hourly_rate']:<5}/hr | Amenities: {features_str}")
            else:
                print(f"\n[SEARCH FAILED] {result['message']}")
        except ValueError as e:
            print(f"\n[ERROR] Invalid input data: {e}")

    def reschedule_reservation(self) -> None:
        print("\n--- Reschedule Reservation ---")
        reservation_id = input("Enter Reservation ID: ").strip()
        try:
            new_start_time = self._parse_datetime("Enter new start time (YYYY-MM-DD HH:MM): ")
            duration_hours = float(input("New booking duration (in hours): "))
            new_end_time = new_start_time + timedelta(hours=duration_hours)

            result = self.reservation_controller.reschedule_reservation({
                "reservation_id": reservation_id,
                "new_start_time": new_start_time,
                "new_end_time": new_end_time,
                "user_id": self.user_id,
                "is_admin": self.is_admin
            })

            if result["success"]:
                res = result["reservation"]
                print(f"\n[SUCCESS] {result['message']}")
                # Dates are strings from presenter isoformat()
                print(f"   New Timeline: {res['start_time']} to {res['end_time']}")
            else:
                print(f"\n[RESCHEDULE FAILED] {result['message']}")
        except ValueError as e:
            print(f"\n[ERROR] Invalid input data: {e}")

    def manage_rooms_menu(self) -> None:
        while True:
            print("\n--- Room Management Submenu ---")
            print("1. Create New Room")
            print("2. Toggle Maintenance Status")
            print("3. Update Room Specifications")
            print("4. Back to Main Menu")
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                self.create_room()
            elif choice == "2":
                self.toggle_maintenance()
            elif choice == "3":
                self.update_room()
            elif choice == "4":
                break
            else:
                print("Invalid choice. Please select an option from 1 to 4.")

    def create_room(self) -> None:
        print("\n--- Create New Room ---")
        room_id = input("Enter new Room ID: ").strip()
        name = input("Enter Room Name: ").strip()
        try:
            capacity = int(input("Enter Capacity: "))
            hourly_rate = float(input("Enter Hourly Rate: "))
            features_input = input("Enter features (comma-separated, e.g. AC, Whiteboard): ").strip()
            features = [f.strip() for f in features_input.split(",") if f.strip()]

            result = self.room_controller.create_room({
                "id": room_id,
                "name": name,
                "capacity": capacity,
                "hourly_rate": hourly_rate,
                "features": features
            })

            if result["success"]:
                print(f"\n[SUCCESS] {result['message']} (Room ID: {result['room']['id']})")
            else:
                print(f"\n[ROOM CREATION FAILED] {result['message']}")
        except ValueError as e:
            print(f"\n[ERROR] Invalid numerical value: {e}")

    def toggle_maintenance(self) -> None:
        print("\n--- Toggle Room Maintenance Status ---")
        room_id = input("Enter Room ID: ").strip()

        result = self.room_controller.toggle_maintenance(room_id)

        if result["success"]:
            print(f"\n[SUCCESS] {result['message']}")
        else:
            print(f"\n[TOGGLE FAILED] {result['message']}")

    def update_room(self) -> None:
        print("\n--- Update Room Specifications ---")
        room_id = input("Enter Room ID to update: ").strip()

        name_input = input("Enter new name (leave blank to keep current): ").strip()
        name = name_input if name_input else None

        capacity_input = input("Enter new capacity (leave blank to keep current): ").strip()
        capacity = int(capacity_input) if capacity_input else None

        rate_input = input("Enter new hourly rate (leave blank to keep current): ").strip()
        hourly_rate = float(rate_input) if rate_input else None

        features_input = input("Enter new features (comma-separated, or leave blank to keep current): ").strip()
        features = [f.strip() for f in features_input.split(",") if f.strip()] if features_input else None

        result = self.room_controller.update_room(room_id, {
            "name": name,
            "capacity": capacity,
            "hourly_rate": hourly_rate,
            "features": features
        })

        if result["success"]:
            print(f"\n[SUCCESS] {result['message']}")
        else:
            print(f"\n[UPDATE FAILED] {result['message']}")


def run_cli() -> None:
    """Wires up and starts the CLI app."""
    room_repo = InMemoryRoomRepository()
    reservation_repo = InMemoryReservationRepository()
    
    room_controller = RoomController(room_repo)
    reservation_controller = ReservationController(room_repo, reservation_repo)
    
    cli = RoomManagementCLI(room_controller, reservation_controller, room_repo, reservation_repo)
    cli.start()
