"""Core booking rules for SlotBook (CSY3056 AS1 component).

Rules:
  R1. Client name must be non-empty and at most 50 characters.
  R2. Duration must be 15-120 minutes (inclusive), in steps of 15.
  R3. Bookings must be on a weekday, between 09:00 and 17:00.
  R4. Two bookings in the same room may not overlap.
  R5. A booking can be cancelled by its ID, which frees the slot.
  R6. A booking must name a room (not empty or blank). to the rules list in the docstring at the top.
  """

from datetime import datetime, timedelta
import logging

logger = logging.getLogger("slotbook")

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


class OverlapError(BookingError):
    """Slot overlaps an existing booking."""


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


def booking_overlap(first_start, first_end, second_start, second_end):
    """Return True if two time ranges overlap (touching edges do not)."""
    return first_start < second_end and second_start < first_end


def validate_room(room):
    """Reject a missing or blank room name (R6)."""
    if not isinstance(room, str) or not room.strip():
        raise InvalidSlotError("A room name is required")


class BookingService:
    """Stores bookings and applies the rules when a new one is requested."""

    def __init__(self):
        self.bookings = []
        self.next_id = 1

    def reserve_slot(self, client, room, start, duration):
        """Book a slot for a client in a room, or raise a BookingError."""
        client = validate_client(client)
        validate_duration(duration)
        validate_hours(start, duration)
        validate_room(room)

        end = start + timedelta(minutes=duration)

        for booking in self.bookings:
            same_room = booking['room'] == room
            if same_room and booking_overlap(
                start, end, booking['start'], booking['end']
            ):
                logger.warning(
                    "Rejected booking: clash in room %s at %s", room, start
                )
                raise OverlapError("Requested slot overlaps an existing booking")

        booking_id = self.next_id
        self.next_id += 1
        new_booking = {
            'id': booking_id,
            'client': client,
            'room': room,
            'start': start,
            'end': end,
        }
        self.bookings.append(new_booking)
        logger.info("Booked #%s for %s in room %s", booking_id, client, room)
        return new_booking

    def cancel_booking(self, booking_id):
        """Cancel a booking by its ID, or raise a BookingError if not found."""
        for i, booking in enumerate(self.bookings):
            if booking['id'] == booking_id:
                del self.bookings[i]
                logger.info("Cancelled booking #%s", booking_id)
                return
        raise BookingError(f"No booking found with ID {booking_id}")

    def list_room(self, room):
        """Return a room's bookings, earliest first."""
        in_room = [b for b in self.bookings if b['room'] == room]
        return sorted(in_room, key=lambda b: b['start'])
