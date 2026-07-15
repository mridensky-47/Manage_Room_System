# Room Renting & Management System (Clean Architecture)
This project has bee created by Maillard Ridensky
N.B- The  pin to switch to  admin role is "admin1234"

A python application demonstrating **Clean Architecture** principles through a Room Renting and Management application, modeled after standard clean architecture guidelines.

---

## Architecture Overview

This project is organized into concentric layers, ensuring that business rules remain completely decoupled from technical implementation details (such as in-memory databases and CLI interfaces).

```
   +-------------------------------------------------------+
   |  INFRASTRUCTURE (Layer 3 — Outer)                     |
   |   - persistence/ (InMemory repositories)              |
   |   - web/ (CLI console app)                            |
   |   +---------------------------------------------+     |
   |   |  USE CASES (Layer 2 — Application Rules)     |     |
   |   |   - Input/Output DTOs                       |     |
   |   |   - use_cases/ (book, cancel, reschedule)   |     |
   |   |   +-----------------------------------+     |     |
   |   |   |  DOMAIN (Layer 1 — Core Core)     |     |     |
   |   |   |   - entities/ (Room, Reservation) |     |     |
   |   |   |   - interfaces/ (Abstract Repos)  |     |     |
   |   |   +-----------------------------------+     |     |
   |   +---------------------------------------------+     |
   +-------------------------------------------------------+
```

### The Dependency Rule
*Dependencies point inward only.* 
- **Domain** contains core business concepts and knows nothing about use cases or external adapters.
- **Use Cases** orchestrate the business logic using abstract interfaces (ports) and know nothing about CLI or concrete storage databases.
- **Infrastructure** implements persistence adapters and user interfaces, depending on the inner layers.

---

## Core Features & Use Cases

1. **Book a Room** (`use_cases/book_room.py`):
   - Places a confirmed reservation for a room.
   - Enforces capacity constraints, maintenance status checks, and scheduling clash verification.
2. **Cancel a Reservation** (`use_cases/cancel_reservation.py`):
   - Cancels an existing booking.
   - Enforces owner/admin authorization and prevents cancelling past reservations.
3. **Search Available Rooms** (`use_cases/search_available_rooms.py`):
   - Queries operational rooms filtering by minimum capacity and required features.
   - Discards rooms that have conflicting reservations during the desired slot.
4. **Reschedule a Reservation** (`use_cases/reschedule_reservation.py`):
   - Modifies start/end times of a reservation while preventing self-clashes.
5. **List Rooms** (`src/use_cases/list_rooms.py`):
   - Retrieve all registered operational and non-operational rooms.
6. **Manage Rooms** (`src/use_cases/{create_room.py, toggle_maintenance.py, update_room.py}`):
   - Administrative use cases to create rooms, toggle maintenance, and update specifications.

---

## Project Structure

```
room_management/
│
├── src/
│   ├── entities/               # Layer 1 — Pure Python business objects (Room, Reservation, User)
│   │
│   ├── use_cases/              # Layer 2 — Application business rules
│   │   ├── interfaces/         # Abstract repository ports (RoomRepository, ReservationRepository)
│   │   ├── book_room.py
│   │   ├── cancel_reservation.py
│   │   ├── list_reservations.py
│   │   ├── list_rooms.py
│   │   ├── create_room.py
│   │   ├── toggle_maintenance.py
│   │   ├── update_room.py
│   │   ├── reschedule_reservation.py
│   │   └── search_available_rooms.py
│   │
│   ├── interface_adapters/     # Layer 3 — Glue between use cases and frameworks
│   │   ├── controllers/        # RoomController and ReservationController orchestrators
│   │   ├── presenters/         # RoomPresenter and ReservationPresenter serialization formats
│   │   └── repositories/       # Concrete in-memory database adapters
│   │
│   └── frameworks/             # Layer 4 — Delivery mechanisms
│       └── cli/                # Interactive Console Application UI (cli_app.py)
│
├── tests/                      # Testing Suite
│   ├── test_entities.py        # Domain entity unit tests
│   └── test_use_cases.py       # Use case level unit tests
│
├── main_cli.py                 # Application bootstrap entry point
└── README.md                   # Project documentation
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- `pytest` (for running unit tests)

### Running the Application CLI
Run the application bootstrap script to start the interactive console menu:
```bash
python main_cli.py
```

### Running the Tests
Execute the unit tests using `pytest` to verify the business rules:
```bash
python -m pytest tests/
```

