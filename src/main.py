"""Runs SlotBook on sample data: python -m src.main (also what the Docker image runs)."""

import logging
from datetime import datetime

from src.component import BookingError, BookingService


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    print("SlotBook sample data")
    service = BookingService()
    # 11 January 2027 is a Monday, 16 January is a Saturday.
    sample_data = [
        ("bright", "Room A", datetime(2027, 1, 11, 10, 0), 60),
        ("Grace", "Room A", datetime(2027, 1, 11, 10, 30), 30),
        ("abigail", "Room A", datetime(2027, 1, 11, 11, 0), 30),
        ("Akad", "Room A", datetime(2027, 1, 16, 10, 0), 30),
    ]
    for client, room, start, duration in sample_data:
        try:
            booking = service.reserve_slot(client, room, start, duration)
            print(f"OK   #{booking['id']} {client} {start:%a %H:%M} {duration}m")
        except BookingError as error:
            print(f"FAIL {client} {start:%a %H:%M}: {error}")


if __name__ == "__main__":
    main()
