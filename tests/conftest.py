"""Test fixtures for the travel booking MCP server.

The server module holds its Google Sheets client in a module-level global
(`server.sheets_client`), so tests swap in an in-memory fake via monkeypatch
rather than passing a dependency in. `@mcp.tool()` also replaces each function
with a FunctionTool, so the underlying callable is reached through `.fn`.
"""
import pytest


class FakeSheetsClient:
    """In-memory stand-in for SheetsClient.

    Only read_sheet is implemented — that is all the read-side tools use.
    Rows are copied on read so a test cannot mutate the fixture data.
    """

    def __init__(self, sheets=None):
        self.sheets = sheets or {}

    def read_sheet(self, name):
        return [dict(row) for row in self.sheets.get(name, [])]


# --- canned reference data -------------------------------------------------

CITIES = [
    {"id": "CY0001", "name": "Dubai", "country": "UAE", "region": "Middle East"},
    {"id": "CY0002", "name": "London", "country": "UK", "region": "Europe"},
]

AIRPORTS = [
    {"code": "DXB", "name": "Dubai International", "city_id": "CY0001"},
    {"code": "LHR", "name": "Heathrow", "city_id": "CY0002"},
]

GOOD_FLIGHT = {
    "id": "FL0001",
    "flight_number": "EK001",
    "airline_name": "Emirates",
    "aircraft_model": "A380",
    "origin_code": "DXB",
    "destination_code": "LHR",
    "departure_time": "2027-03-01T08:00:00",
    "arrival_time": "2027-03-01T12:30:00",
    "base_price": "450.00",
}


def flight(**overrides):
    """A valid Flight sheet row with the given fields replaced."""
    return {**GOOD_FLIGHT, **overrides}


@pytest.fixture
def server_with(monkeypatch):
    """Install a FakeSheetsClient into the server module and return the module.

    Usage:
        srv = server_with({"Flight": [flight()]})
        srv.list_flights.fn()
    """
    import server

    def _install(sheets):
        merged = {
            "City": CITIES,
            "Airport": AIRPORTS,
            "Flight": [],
            "FlightBooking": [],
            **sheets,
        }
        monkeypatch.setattr(server, "sheets_client", FakeSheetsClient(merged))
        return server

    return _install
