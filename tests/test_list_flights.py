"""Behaviour we want from list_flights when the spreadsheet contains bad data.

Sheet rows are edited by hand, so a single malformed cell must not take the
whole tool down: a bad row is skipped, the rest are still returned.
"""
from conftest import flight


def test_returns_valid_flights(server_with):
    srv = server_with({"Flight": [flight()]})

    flights = srv.list_flights.fn()

    assert [f.id for f in flights] == ["FL0001"]
    assert flights[0].origin_city_name == "Dubai"
    assert flights[0].available_seats == 200


def test_skips_row_with_unparseable_departure_time(server_with):
    srv = server_with({
        "Flight": [
            flight(),
            flight(id="FL0002", departure_time="not-a-date"),
        ]
    })

    flights = srv.list_flights.fn()

    assert [f.id for f in flights] == ["FL0001"]


def test_skips_row_with_missing_departure_time_column(server_with):
    bad = flight(id="FL0002")
    del bad["departure_time"]
    srv = server_with({"Flight": [flight(), bad]})

    flights = srv.list_flights.fn()

    assert [f.id for f in flights] == ["FL0001"]


def test_skips_row_with_blank_base_price(server_with):
    """A flight with no price cannot be priced or booked, so it is not offered."""
    srv = server_with({
        "Flight": [flight(), flight(id="FL0002", base_price="")],
    })

    flights = srv.list_flights.fn()

    assert [f.id for f in flights] == ["FL0001"]


def test_blank_passenger_count_in_booking_counts_as_zero(server_with):
    srv = server_with({
        "Flight": [flight()],
        "FlightBooking": [
            {"flight_id": "FL0001", "seat_class": "economy", "passengers": ""},
            {"flight_id": "FL0001", "seat_class": "economy", "passengers": "3"},
        ],
    })

    flights = srv.list_flights.fn()

    assert flights[0].available_seats == 197


def test_availability_never_reports_negative_seats(server_with):
    srv = server_with({
        "Flight": [flight()],
        "FlightBooking": [
            {"flight_id": "FL0001", "seat_class": "economy", "passengers": "500"},
        ],
    })

    flights = srv.list_flights.fn()

    assert flights[0].available_seats == 0


def test_rejects_malformed_date_filter(server_with):
    import pytest

    srv = server_with({"Flight": [flight()]})

    with pytest.raises(ValueError, match="Expected YYYY-MM-DD"):
        srv.list_flights.fn(date="tomorrow")
