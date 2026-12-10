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

## Final Improvements

### Baseline inspection and setup

Baseline recorded 

- The application is a Flask JSON API with 49 Pokemon and nine regions. Pokemon are stored in memory; records added through POST are lost when the process restarts.
- Reviewed `app.py`, `areas.py`, `requirements.txt`, and all five existing test modules and their shared client fixture. The fixture copies and restores the Pokemon dataset around each test.
- Created an isolated `.venv` on Windows with Python 3.14.4 and successfully installed the dependencies from `requirements.txt`. An initial sandbox network restriction blocked installation; retrying with network access succeeded.
- The six pinned dependencies installed as specified: Flask 3.1.3, blinker 1.9.0, click 8.5.0, itsdangerous 2.2.0, Werkzeug 3.1.8, and pytest 8.3.4.
- Resolved transitive dependencies were Jinja2 3.1.6, MarkupSafe 3.0.4, colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, and pluggy 1.7.0. These are not pinned in `requirements.txt`, so future installations may resolve different versions.

Commands run inside the project directory after creating the virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pip install --disable-pip-version-check --retries 1 --timeout 15 -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
```

### Existing test results

Dependency verification reported `No broken requirements found.` The unchanged test suite executed all 34 tests across five modules: **32 passed and 2 failed in 0.24 seconds**. Pytest exited with status 1.

| Failing test | Observed result | Cause |
| --- | --- | --- |
| `test_filter_by_type_includes_secondary_types` | `/pokemon?type=poison` returned a count of 2; the test expected 9. | Filtering checks only `types[0]`, excluding Pokemon whose secondary type matches. |
| `test_get_pokemon_by_name_is_case_insensitive` | `/pokemon/name/pikachu` returned HTTP 404; the test expected HTTP 200. | Name lookup compares strings with case-sensitive equality. |

The existing tests cover the home page, Pokemon listing and lookup, type filtering, evolution, stats, types, random selection, areas, battles, and basic creation errors. They do not currently exercise the dedicated Bug endpoint, malformed field values, or invalid evolution references.

### Additional bugs identified

The following isolated Flask test-client checks were run separately from the 34-test baseline. Probe records were confined to a separate Python process and the in-memory dataset was restored between creation cases.

| Finding | Observed behavior and cause |
| --- | --- |
| Broken Bug endpoint | `GET /pokemon/bug` returned HTTP 500 with a non-JSON response. The route reads `p["type"]`, but records use `"types"`. Its earlier test was removed in commit `ba61ec8`. |
| JSON body shape is not validated | `POST /pokemon` with the JSON number `42` returned HTTP 500 instead of a client error. The code assumes the body supports field membership and dictionary access. |
| Field types and contents are not validated | A record with string `hp` was accepted with HTTP 201, then its stats endpoint returned HTTP 500. A record with empty `types` was accepted, then filtered listing returned HTTP 500. A string ID was accepted, but lookup through the integer-ID route returned HTTP 404. |
| Missing evolution targets are not handled | A record referencing nonexistent evolution ID `9999` was accepted with HTTP 201; retrieving its evolution returned HTTP 500 because the missing target is dereferenced. |

Code review also found that evolution traversal has no cycle detection: a self-reference or cycle can keep the request running indefinitely. This case was not executed. Direct startup enables debug mode and binds to `0.0.0.0`; production deployment should disable debug mode and use an appropriate WSGI server.

This baseline documents the existing behavior. Application code, requirements, and tests remain unchanged; the identified bugs still require fixes and regression coverage.
