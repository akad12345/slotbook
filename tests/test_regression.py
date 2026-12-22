"""Regression tests: guard the overlap boundary (R4 / DEF-001)."""

from datetime import datetime

import pytest

from src.component import BookingService, OverlapError, booking_overlap


@pytest.mark.regression
def test_touching_bookings_do_not_overlap():
    start = datetime(2027, 1, 11, 10, 0)
    middle = datetime(2027, 1, 11, 11, 0)
    end = datetime(2027, 1, 11, 12, 0)
    assert booking_overlap(start, middle, middle, end) is False


@pytest.mark.regression
def test_one_minute_overlap_is_rejected():
    service = BookingService()
    service.reserve_slot("Ada", "Room A", datetime(2027, 1, 11, 10, 0), 60)
    with pytest.raises(OverlapError):
        service.reserve_slot("Grace", "Room A", datetime(2027, 1, 11, 10, 30), 30)
