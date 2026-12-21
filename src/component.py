"""Core booking rules for SlotBook (CSY3056 AS1 component).

Rules:
  R1. Client name must be non-empty and at most 50 characters.
  R2. Duration must be 15-120 minutes (inclusive), in steps of 15.
  R3. Bookings must be on a weekday, between 09:00 and 17:00.
"""

from datetime import datetime, timedelta

OPEN_HOUR = 9
CLOSE_HOUR = 17
MIN_DURATION = 15
MAX_DURATION = 120
SLOT_STEP = 15
MAX_NAME_LENGTH = 50


class BookingError(Exception):
    """Base class for all booking failures."""


class InvalidSlotError(BookingError):
    """Name, duration or datetime input is invalid."""


class OutsideHoursError(BookingError):
    """Requested time is outside opening hours or on a weekend."""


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


def validate_hours(start, duration):
    """Raise an error unless the booking fits inside opening hours (rule R3)."""
    if not isinstance(start, datetime):
        raise InvalidSlotError("Start must be a datetime")
    if start.weekday() >= 5:
        raise OutsideHoursError("Bookings are weekdays only")
    end = start + timedelta(minutes=duration)
    opening = start.replace(hour=OPEN_HOUR, minute=0, second=0, microsecond=0)
    closing = start.replace(hour=CLOSE_HOUR, minute=0, second=0, microsecond=0)
    if start < opening or end > closing:
        raise OutsideHoursError(
            f"Bookings must fit between {OPEN_HOUR}:00 and {CLOSE_HOUR}:00"
        )


def booking_overlap(first_start, first_end,  second_start, second_end):
       return first_start < second_end and second_start < first_end

class BookingService:
    def __init__(self):
        self.bookings = []
        self.next_id = 1
        
class OverlapError(BookingError):
    """Slot overlaps an existing booking."""    

class OutsideHoursError(BookingError):
    """Requested time is outside opening hours or on a weekend."""    
    