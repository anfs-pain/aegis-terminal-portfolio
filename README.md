# Aegis Terminal · Portfolio Edition

A clean reimplementation of the private terminal’s integration pattern. A small browser dashboard displays a local snapshot assembled by replaceable series, summary and status adapters.

## Architecture

```mermaid
flowchart LR
  A[Browser dashboard] --> B[Read-only snapshot API]
  B --> C[Synthetic series adapter]
  B --> D[Deterministic summary adapter]
  B --> E[Integration status adapter]
```

## Run locally

Python 3.10 or newer. From this directory:

```sh
python app.py --port 8000
```

## Tests

```sh
python -m unittest -v
```

## Scope

Open `http://127.0.0.1:8000` to compare two scenarios. This is not a release of the private React/FastAPI stack. No live data, providers, accounts, sessions or orders are included.
