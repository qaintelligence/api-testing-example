# api-testing-example

**Deterministic REST API test automation in Python — `pytest` + `requests`, mocked for CI, live when you want it.**

[![CI](https://github.com/agiletester365-spec/api-testing-example/actions/workflows/ci.yml/badge.svg)](https://github.com/agiletester365-spec/api-testing-example/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A compact, production-shaped example of how I structure REST API test
automation as a Senior SDET. It targets the public
[JSONPlaceholder](https://jsonplaceholder.typicode.com) API as the system
under test, but the default suite **never touches the network** — it is fully
mocked so CI is fast and deterministic. A separate, opt-in set of `live` tests
exercises the real API on demand.

## Why this repo exists

API tests that hit a live service in CI are a classic source of flakiness:
network blips, rate limits, and upstream data changes turn a green pipeline
red for reasons that have nothing to do with your code. The usual reaction —
adding retries and `sleep`s — just hides the signal you actually want.

This repo demonstrates the discipline I bring to that problem:

- **Default run is mocked and offline.** HTTP is stubbed with
  [`responses`](https://github.com/getsentry/responses) at the transport
  layer, so every assertion is reproducible and runs in well under a second.
- **Live tests still exist** — they are marked `@pytest.mark.live` and
  deselected by default (`addopts = -m "not live"`). Run them deliberately to
  confirm the contract against reality, e.g. nightly or before a release.
- **Schemas are shared between both layers**, so the mocked payloads are kept
  honest against the real API shapes.

## Features

- Thin, typed `JsonPlaceholderClient` over `requests.Session` (base URL,
  timeouts, centralised error handling, context-manager support).
- Clear, specific exceptions: `ApiError` and a `NotFoundError` subclass that
  carries the status code and original response.
- JSON Schema (Draft 2020-12) contract checks via `jsonschema`.
- Layered tests: smoke, functional, contract, schema, negative, and live.
- Input validation in the client (rejects bad ids / empty bodies) with tests
  that prove it.
- Standard GitHub Actions CI across Python 3.11 and 3.12.

## Test layers

| Layer       | File                | What it proves                                                        |
|-------------|---------------------|----------------------------------------------------------------------|
| Smoke       | `test_smoke.py`     | Core GET happy paths return the expected resources.                  |
| Functional  | `test_posts.py`     | CRUD-ish behaviour: create sends the right payload, list/get round-trip ids. |
| Contract    | `test_contract.py`  | Every item in a collection and the created resource honour the schema. |
| Schema      | `test_schema.py`    | Single resources validate against the JSON Schemas (and the schemas themselves are valid). |
| Negative    | `test_negative.py`  | 404 → `NotFoundError`, 5xx/timeouts/connection errors → `ApiError`, bad input → `ValueError`. |
| Live        | `test_live.py`      | A couple of light GETs against the real API, validated against the same schemas. **Opt-in.** |

## Install

Requires Python 3.11+.

```bash
git clone https://github.com/agiletester365-spec/api-testing-example.git
cd api-testing-example

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -e ".[dev]"
```

## Run

```bash
# Default: mocked / offline only. Fast and deterministic — this is what CI runs.
pytest -q

# Opt in to the live tests that hit the real JSONPlaceholder API.
pytest -m live

# Everything (mocked + live).
pytest -m "live or not live"
```

Current default (offline) run:

```
27 passed, 3 deselected in 0.23s
```

## Project layout

```
api-testing-example/
├── pyproject.toml              # metadata, deps, pytest config (markers + offline addopts)
├── LICENSE                     # MIT
├── README.md
├── .github/workflows/ci.yml    # CI: Python 3.11 + 3.12, runs `pytest -q` (offline)
├── schemas/
│   ├── post.schema.json        # JSON Schema for the post resource
│   └── user.schema.json        # JSON Schema for the user resource
├── src/
│   └── api_client/
│       ├── __init__.py
│       └── client.py           # JsonPlaceholderClient + ApiError / NotFoundError
└── tests/
    ├── conftest.py             # fixtures: client, mocked_api (responses), schemas, sample payloads
    ├── test_smoke.py
    ├── test_posts.py
    ├── test_contract.py
    ├── test_schema.py
    ├── test_negative.py
    └── test_live.py            # marked `live`, excluded by default
```

## Mocking strategy

- Mocked tests request the `mocked_api` fixture, which yields an active
  `responses.RequestsMock`. Each test registers exactly the endpoints it
  needs; unfired stubs cause a failure, so dead mocks can't accumulate.
- The client is constructed against the real base URL — `responses`
  intercepts at the `requests` transport layer, so no client-side branching
  between "test" and "prod" is required. The code under test is the same code
  that would run in production.
- Sample payloads in `conftest.py` mirror the real JSONPlaceholder shapes and
  are validated against the JSON Schemas. The `live` tests validate the *real*
  responses against those same schemas, which surfaces drift if the upstream
  contract ever changes.

## License

[MIT](LICENSE) © 2026 Vishal Patel

---

Built by **Vishal Patel**, Senior SDET — as a demonstration of deterministic,
maintainable API test automation.
