# Travel Booking MCP Server

A travel-booking domain — flights, hotels, cars, bookings and payments — exposed to LLM agents as
[Model Context Protocol](https://modelcontextprotocol.io) tools, so an agent performs real service
operations against validated inputs instead of emitting free text.

Built with [FastMCP](https://github.com/jlowin/fastmcp). Every tool argument and return value is a
Pydantic model, which means the agent gets a typed schema per tool rather than a prose description,
and malformed calls are rejected at the boundary instead of halfway through a booking.

## Tool surface

17 tools across five areas:

| Area | Tools |
| --- | --- |
| Auth | `register`, `login` |
| Reference data | `list_cities`, `list_airports` |
| Inventory | `list_flights`, `list_hotels`, `list_rooms`, `list_cars` |
| Booking | `book_flight`, `book_hotel`, `book_car`, `get_booking`, `cancel_booking`, `update_passenger`, `get_user_bookings`, `get_pending_bookings` |
| Payment | `process_payment` |

Booking is deliberately two-phase: `book_*` returns a pending booking with a total, and
`process_payment` confirms it only if the amount matches the booking total. An agent cannot
accidentally confirm a booking by calling one tool.

Authentication is token-based — `login` issues an opaque bearer token (`secrets.token_urlsafe`)
that protected tools require as `Authorization: Bearer <token>`. Tokens are validated against a
Session table and expire after 7 days; passwords are hashed with bcrypt.

## Architecture

```
backend/
  server.py         FastMCP server — the 17 tools, mounted as an ASGI app via mcp.http_app()
  models.py         Pydantic models for every entity and request/response shape
  sheets_client.py  Google Sheets data access (lazy credentials, no I/O at import)
  auth_sheets.py    Registration, login, token issue/verify
frontend/           React + Vite UI, served by the same process in production
tests/              pytest suite with an in-memory fake for the Sheets client
populate_sheets.py  Seeds the spreadsheet with reference and inventory data
```

Persistence is a Google Sheet, reached through `gspread` with a service account. That is a
deliberate trade for a demo: the data is inspectable and editable by hand, at the cost of being
untyped and slow. The tools compensate by treating every cell as untrusted — see below.

## Running it

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
export SERVICE_ACCOUNT_JSON='<google service account json>'   # required
uv run python backend/server.py                                # serves on $PORT, default 5000
```

The MCP endpoint is served over streamable HTTP, so any MCP client can connect to the running
server. To build the UI as well:

```bash
npm install && npm run build      # emits frontend/dist, served by the same process
```

## Tests

```bash
uv run pytest          # 7 tests
```

Tests inject an in-memory `FakeSheetsClient` over the module-level `sheets_client` global, so no
credentials or network access are needed. Because `@mcp.tool()` replaces each function with a
`FunctionTool`, tests call the underlying function through `.fn`:

```python
srv = server_with({"Flight": [flight()]})
flights = srv.list_flights.fn()
```

The suite covers what happens when the spreadsheet is wrong rather than only when it is right:
a row with an unparseable or missing departure time is skipped rather than failing the whole
listing, a blank price row is not offered, a blank passenger count reads as zero, and availability
never reports negative seats. These were real defects — one bad cell in a hand-edited sheet used to
take down `list_flights` entirely, and overbooking reported *negative 300* available seats.

## Notes

The initial application was scaffolded with the Replit agent; the domain modelling, the two-phase
booking design, and the test suite and hardening above were written on top of it.
