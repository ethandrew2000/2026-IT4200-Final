# IT4200 Final

A small Flask API that returns Pokemon data as JSON.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the app

```bash
python app.py
```

The API runs at http://127.0.0.1:8000/

## Run the tests

```bash
pytest
```

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | `/` | Welcome message and list of endpoints |
| GET | `/health` | Returns `{"status":"ok"}` with HTTP 200 to check that the API is responding |
| GET | `/pokemon` | All Pokemon, optionally filtered with `?type=` |
| GET | `/pokemon/bug` | All Bug type Pokemon |
| GET | `/pokemon/<id>` | One Pokemon by id |
| GET | `/pokemon/name/<name>` | One Pokemon by name |
| GET | `/pokemon/<id>/evolution` | Evolution chain starting at that Pokemon |
| GET | `/pokemon/<id>/stats` | Base stats and stat total |
| GET | `/types` | Every type in the dataset |
| GET | `/areas` | Every region and its towns |
| GET | `/areas/<region>` | One region and its towns |
| GET | `/random` | A random Pokemon |
| GET | `/battle?first=<id>&second=<id>` | Compare two Pokemon by stat total |
| POST | `/pokemon` | Add a Pokemon |

## Run with Docker

Install Docker Desktop and start it with Linux containers enabled. From the project directory, build and start the app:

```powershell
docker compose up --build -d
```

Open http://127.0.0.1:8000/. If port 8000 is already in use, set a different host port before starting:

```powershell
$env:API_PORT = '8001'
docker compose up --build -d
```

Then open http://127.0.0.1:8001/.

Docker checks `/health` to see if the API is responding. The health check is defined in the Dockerfile and used by Compose.

To stop the app and remove its container and network:

```powershell
docker compose down
```

## Final Improvements

Tested the application in a virtual environment. The original tests had 32 passes and 2 failures.

- Fixed the Bug endpoint, type filtering, and case-sensitive name lookup.
- Added POST validation and checks for missing evolution references and cycles.
- Added regression tests for these fixes. All tests now pass.
- Added GitHub Actions to install dependencies and run tests on pushes and pull requests. Checked the first run and all tests passed.
- Added Docker and Compose with Gunicorn, debug mode off, and a non-root user. Built it, checked 11 API requests on port 8001, and verified shutdown.
- Added `/health` and a regression test. All 119 tests passed. Rebuilt the container and checked that Docker reported it as healthy and `/health` returned 200 on port 8001.

These fixes make filtering and lookups return the right results and stop bad data or broken evolution chains from causing crashes or endless requests. The tests and CI help catch problems when code changes. Docker keeps setup consistent and runs the app without root access or Flask debug mode.

CI evidence: [all 119 tests passed for commit `72e7a3b`](https://github.com/ethandrew2000/2026-IT4200-Final/actions/runs/48647233055).

Known limitations: Pokemon are stored in memory, so added records are lost when the app restarts. Gunicorn uses one worker so requests share that data. `/health` checks that the API responds, not that every endpoint works. Running `python app.py` uses Flask's development server; Docker uses Gunicorn.
