# Wiremit Transfers Service
Submitted by: BRENDON TAKUDZWA CHAMUNORWA 

A small REST API for sending money in USD, built with Python (FastAPI) and PostgreSQL.

## Where I focused
Backend first: every endpoint works with clear validation and tests, and the project starts with one
Docker command. I also added a simple web page (`index.html`) that uses the API to create, list and
cancel transfers.

## How to start it
You need Docker installed.

```
copy .env.example .env      (Mac/Linux: cp .env.example .env)
```
Open `.env` and set your own `POSTGRES_PASSWORD`. Then:
```
docker compose up --build
```
- Web page: http://localhost:8000
- API: http://localhost:8000 (same address, the endpoints are listed below)
- Try every endpoint in the browser: http://localhost:8000/docs
- The database tables and sample data are loaded automatically on the first start.
- To reset the data: `docker compose down -v`

To run my three SQL queries (a, b, c):
```
docker compose exec -T db psql -U wiremit -d wiremit < queries.sql
```
(Windows PowerShell: `Get-Content queries.sql | docker compose exec -T db psql -U wiremit -d wiremit`)

## How to run the tests
The tests need a PostgreSQL database and **delete everything in it**, so use a separate test
database (not the one with your sample data).
```
pip install -r requirements.txt
```
Then set the `POSTGRES_*` variables to your test database and run `python -m pytest`.
GitHub Actions does this automatically on every push (see `.github/workflows/ci.yml`).

## Files
| File | What it is |
|------|-----------|
| `schema.sql` | the three tables and their rules |
| `seed.sql` | sample data (4 customers, 5 recipients, 10 transfers) |
| `queries.sql` | the three required queries |
| `fees.py` | the fixed fee calculation |
| `main.py` | the API |
| `index.html` | the simple web page (plain HTML, CSS and JavaScript) |
| `tests/` | tests for the fee function and the API |

## The fee function bugs
1. `0.3` is 30%, it should be `0.03`.
2. `fee == 2` compares but does not set the value, so the minimum fee was never applied.
3. `round(fee)` removed the cents.
4. Floats can be inexact, so I used `Decimal`.

## Assumptions
- Money in responses is text (`"3.00"`) so it is never rounded by mistake.
- An unknown customer, or a recipient that belongs to someone else, returns 400.
- Query (b) only counts `PAID` transfers.
- Fees are rounded to the nearest cent (half up).
- No login/authentication in this first version.

## What I would do next
- Add login, so a customer can only see their own transfers.
- Stop duplicate transfers if a request is sent twice.
- Add paging to the list endpoint.
- Use a database migration tool instead of plain SQL files.
- Improve the web page (a customer dropdown instead of typing ids, nicer design).

## Not finished
All four tasks are done. The web page is basic on purpose.

## Note on tools
The brief allows AI tools. I used one to help me build this and I went through the code
so that I can explain it.
