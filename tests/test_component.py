"""Unit tests: normal, boundary, invalid and failure cases for each rule."""

from datetime import datetime

import pytest

from src.component import (
    BookingError,
    BookingService,
    InvalidSlotError,
    OutsideHoursError,
    OverlapError,
    booking_overlap,
    validate_client,
    validate_duration,
    validate_hours,
)

MON = datetime(2027, 1, 11)  # a Monday
SAT = datetime(2027, 1, 16)  # a Saturday
SUN = datetime(2027, 1, 17)  # a Sunday


def at(hour, minute=0, day=MON):
    return day.replace(hour=hour, minute=minute)


@pytest.fixture
def service():
    return BookingService()


# ---------- R1: client name ----------
def test_client_name_is_trimmed():
    assert validate_client("  Ada  ") == "Ada"


def test_client_name_at_limit_accepted():
    assert validate_client("x" * 50) == "x" * 50


def test_client_name_over_limit_rejected():
    with pytest.raises(InvalidSlotError):
        validate_client("x" * 51)


@pytest.mark.parametrize("name", ["", "   ", None, 42])
def test_bad_client_name_rejected(name):
    with pytest.raises(InvalidSlotError):
        validate_client(name)


# ---------- R2: duration ----------
@pytest.mark.parametrize("duration", [15, 60, 120])
def test_valid_durations_accepted(duration):
    validate_duration(duration)


@pytest.mark.parametrize("duration", [0, 14, 121, 135, 20])
def test_out_of_range_or_odd_durations_rejected(duration):
    with pytest.raises(InvalidSlotError):
        validate_duration(duration)


@pytest.mark.parametrize("duration", ["30", 30.0, None, True])
def test_non_integer_durations_rejected(duration):
    with pytest.raises(InvalidSlotError):
        validate_duration(duration)


# ---------- R3: opening hours ----------
def test_booking_inside_hours_accepted():
    validate_hours(at(10), 60)


def test_booking_ending_exactly_at_close_accepted():
    validate_hours(at(16), 60)


def test_booking_starting_exactly_at_open_accepted():
    validate_hours(at(9), 30)


def test_booking_before_opening_rejected():
    with pytest.raises(OutsideHoursError):
        validate_hours(at(8, 59), 30)


def test_booking_running_past_close_rejected():
    with pytest.raises(OutsideHoursError):
        validate_hours(at(16, 45), 30)


@pytest.mark.parametrize("day", [SAT, SUN])
def test_weekend_rejected(day):
    with pytest.raises(OutsideHoursError):
        validate_hours(at(10, day=day), 30)


def test_non_datetime_start_rejected():
    with pytest.raises(InvalidSlotError):
        validate_hours("2027-01-11 10:00", 30)


# ---------- R4: overlap function ----------
def test_overlapping_ranges():
    assert booking_overlap(at(10), at(11), at(10, 30), at(11, 30)) is True


def test_touching_ranges_do_not_overlap():
    assert booking_overlap(at(10), at(11), at(11), at(12)) is False


def test_separate_ranges_do_not_overlap():
    assert booking_overlap(at(9), at(10), at(14), at(15)) is False


def test_enclosed_range_overlaps():
    assert booking_overlap(at(10), at(12), at(10, 30), at(11)) is True


# ---------- BookingService ----------
def test_reserve_slot_returns_booking(service):
    booking = service.reserve_slot("Ada", "A", at(10), 60)
    assert booking["id"] == 1
    assert booking["client"] == "Ada"
    assert booking["end"] == at(11)


def test_ids_increase(service):
    assert service.reserve_slot("Ada", "A", at(10), 30)["id"] == 1
    assert service.reserve_slot("Bob", "A", at(11), 30)["id"] == 2


def test_same_time_different_rooms_allowed(service):
    service.reserve_slot("Ada", "A", at(10), 60)
    assert service.reserve_slot("Bob", "B", at(10), 60)["room"] == "B"


def test_overlap_in_same_room_rejected(service):
    service.reserve_slot("Ada", "A", at(10), 60)
    with pytest.raises(OverlapError):
        service.reserve_slot("Bob", "A", at(10, 30), 30)


def test_back_to_back_bookings_allowed(service):
    service.reserve_slot("Ada", "A", at(10), 60)
    assert service.reserve_slot("Bob", "A", at(11), 30)


def test_failed_booking_is_not_stored_and_keeps_id(service):
    with pytest.raises(InvalidSlotError):
        service.reserve_slot("", "A", at(10), 30)
    assert service.bookings == []
    assert service.reserve_slot("Ada", "A", at(10), 30)["id"] == 1


# ---------- R5: cancelling ----------
def test_cancel_frees_the_slot(service):
    booking = service.reserve_slot("Ada", "A", at(10), 60)
    service.cancel_booking(booking["id"])
    assert service.reserve_slot("Bob", "A", at(10), 60)["client"] == "Bob"


def test_cancel_unknown_id_rejected(service):
    with pytest.raises(BookingError):
        service.cancel_booking(99)


# ---------- list ----------
def test_list_room_sorted_by_start(service):
    service.reserve_slot("Late", "A", at(14), 30)
    service.reserve_slot("Early", "A", at(9), 30)
    service.reserve_slot("Other", "B", at(11), 30)
    assert [b["client"] for b in service.list_room("A")] == ["Early", "Late"]
