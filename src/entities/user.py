"""
=============================================================================
LAYER 1: DOMAIN ENTITIES (Core Business Logic)
=============================================================================
File: src/entities/user.py

Entities represent the primary concepts of the business domain.
This file represents the User profile and authorization classification.
"""
from dataclasses import dataclass


@dataclass
class User:
    """
    Domain entity representing a user inside the booking system.

    Users have an identity, contact details, and a role.
    The role controls whether the user can perform admin-only operations.
    """
    id: str
    name: str
    email: str
    role: str = "employee"  # Standard role: can be "admin" or "employee"

    def is_admin(self) -> bool:
        """
        Business rule: Determine whether the current user carries admin permissions.

        Admin users can manage rooms and cancel others' reservations.
        """
        return self.role.lower() == "admin"
