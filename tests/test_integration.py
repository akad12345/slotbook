"""Integration tests: multi-step booking workflows."""

import logging
from datetime import datetime

import pytest

from src.component import BookingService, OverlapError

WEDNESDAY = datetime(2027, 1, 13, 10, 0)


@pytest.mark.integration
def test_book_cancel_then_rebook_same_slot():
    service = BookingService()
    first = service.reserve_slot("Ada", "Room A", WEDNESDAY, 60)
    service.cancel_booking(first["id"])
    second = service.reserve_slot("Grace", "Room A", WEDNESDAY, 60)
    assert second["client"] == "Grace"
    assert len(service.list_room("Room A")) == 1


@pytest.mark.integration
def test_clash_then_back_to_back_booking_in_same_room():
    service = BookingService()
    service.reserve_slot("Ada", "Room A", WEDNESDAY, 60)
    with pytest.raises(OverlapError):
        service.reserve_slot("Grace", "Room A", datetime(2027, 1, 13, 10, 30), 30)
    service.reserve_slot("Linus", "Room A", datetime(2027, 1, 13, 11, 0), 30)
    assert len(service.list_room("Room A")) == 2


@pytest.mark.integration
def test_clash_is_logged_as_warning(caplog):
    service = BookingService()
    service.reserve_slot("Ada", "Room A", WEDNESDAY, 60)
    with caplog.at_level(logging.WARNING, logger="slotbook"):
        with pytest.raises(OverlapError):
            service.reserve_slot("Grace", "Room A", WEDNESDAY, 30)
    assert "clash" in caplog.text
