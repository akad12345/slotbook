"""Tests for the sample data runner in src/main.py."""

from src.main import main


def test_sample_data_prints_accepted_and_rejected_bookings(capsys):
    main()
    output = capsys.readouterr().out
    assert "SlotBook sample data" in output
    assert "OK   #1 bright" in output
    assert "FAIL Grace" in output
    assert "OK   #2 abigail" in output
    assert "FAIL Akad" in output
