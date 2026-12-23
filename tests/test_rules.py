"""Requirement R6: a booking must name a room."""

from datetime import datetime

import pytest

from src.component import BookingError, BookingService


@pytest.mark.parametrize("room", ["", "   ", None])
def test_booking_without_a_room_is_rejected(room):
    service = BookingService()
    with pytest.raises(BookingError):
        service.reserve_slot("Ada", room, datetime(2027, 1, 13, 10, 0), 60)
