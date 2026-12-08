"""Core booking rules for SlotBook (CSY3056 AS1 component).

Rules:
  R1. Client name must be non-empty and at most 50 characters.
  R2. Duration must be 15-120 minutes (inclusive), in steps of 15.
"""

MIN_DURATION = 15
MAX_DURATION = 120
SLOT_STEP = 15
MAX_NAME_LENGTH = 50


class BookingError(Exception):
    """Base class for all booking failures."""


class InvalidSlotError(BookingError):
    """Name, duration or datetime input is invalid."""


def validate_client(client):
    """Return the trimmed client name or raise InvalidSlotError (rule R1)."""
    if not isinstance(client, str):
        raise InvalidSlotError("Client name must be text")
    cleaned = client.strip()
    if not cleaned:
        raise InvalidSlotError("Client name must not be empty")
    if len(cleaned) > MAX_NAME_LENGTH:
        raise InvalidSlotError("Client name too long")
    return cleaned


def validate_duration(duration):
    """Raise InvalidSlotError unless duration meets rule R2."""
    if isinstance(duration, bool) or not isinstance(duration, int):
        raise InvalidSlotError("Duration must be a whole number of minutes")
    if duration < MIN_DURATION or duration > MAX_DURATION:
        raise InvalidSlotError(
            f"Duration must be {MIN_DURATION}-{MAX_DURATION} minutes"
        )
    if duration % SLOT_STEP != 0:
        raise InvalidSlotError(f"Duration must be a multiple of {SLOT_STEP}")