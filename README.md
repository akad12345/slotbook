# SlotBook

A small booking-rules component for a room booking system, built for CSY3056 AS1
(Development Operations and Software Testing). It runs in the terminal and has no UI.

## What it does

`BookingService` accepts or rejects room bookings using these rules:

- R1. Client name must be non-empty and at most 50 characters.
- R2. Duration must be 15-120 minutes, in steps of 15.
- R3. Bookings must be on a weekday between 09:00 and 17:00.
- R4. Two bookings in the same room may not overlap (touching end-to-start is allowed).
- R5. A booking can be cancelled by its ID, which frees the slot.
- R6. A booking must name a room (not empty or blank).

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```
python -m src.main
```

Runs four sample bookings and prints which are accepted and rejected.

## Test and lint

```
pytest -v
flake8 src tests --max-line-length=100
```

Tests are split into unit, integration and regression (see `pytest.ini` markers).

## Docker

```
docker build --target runtime -t slotbook:1.0.0 .
docker run --rm slotbook:1.0.0
docker build --target test -t slotbook:test .
docker run --rm slotbook:test
```

## Jenkins pipeline

The `Jenkinsfile` runs: install dependencies, lint, unit tests (with coverage),
integration and regression tests, security scan (bandit), package release (zip),
Docker build, and a container smoke test. A failing test stops the pipeline before
packaging.

## Repository workflow

Work is committed in small steps with prefixes such as `feat:`, `test:`, `fix:` and
`ci:`. Changes go through a feature branch and pull request into `main`.