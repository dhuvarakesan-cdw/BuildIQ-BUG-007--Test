# Scheduling development and preview

Local preview is for isolated development, not staging or production. Use
only invented patient and contact data. Do not use production credentials,
production data, or live vendor endpoints. Local SQLite is for preview and
tests; PostgreSQL behavior and vendor contracts need separate staging
evidence in the [release checklist](scheduling-release-gates.md).

## Start local preview

Use Python 3.11 or newer in a virtual environment and a Node.js runtime
compatible with the locked frontend dependencies. Start each block from the
repository root in its own terminal:

```sh
cd backend
python -m pip install -r requirements.txt
unset DATABASE_URL APP_PUBLIC_ORIGIN
APP_ENVIRONMENT=preview APP_VENDOR_MODE=synthetic \
  python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

```sh
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open `http://127.0.0.1:5173/` to see the scheduling shell. Vite forwards
relative `/api` requests to the local API by default; keep any
`API_PROXY_TARGET` override pointed at an isolated preview API. The shell does
not implement live scheduling, and synthetic mode does not add vendor routes.

From a third terminal, check the shell and the API directly and through Vite:

```sh
curl -fsS -o /dev/null http://127.0.0.1:5173/
curl -fsS --write-out '\nHTTP %{http_code}\n' http://127.0.0.1:8000/api/health
curl -fsS --write-out '\nHTTP %{http_code}\n' http://127.0.0.1:5173/api/health
```

Both health requests must return HTTP 200 and `{"status":"ok"}`. This proves
liveness, not database readiness, worker health, vendor connectivity, or
readiness for patient traffic. Stop both servers with Ctrl-C.

## Build, lint, and test

Run these from `frontend/` after `npm ci`:

```sh
npm run build
npm run lint
npm test -- --runInBand
```

Use `npm run preview -- --host 127.0.0.1` to serve the built bundle locally
with the same default API proxy. For a release build, configure the approved
public clinic number as described in the [frontend README](../frontend/README.md).

Run these from `backend/` in the activated virtual environment after installing
`requirements.txt` and making Ruff available:

```sh
python -m pip wheel --no-deps --wheel-dir build/wheels .
ruff check .
APP_ENVIRONMENT=test APP_VENDOR_MODE=synthetic pytest
```

The backend suite covers the HTTP liveness contract for `api.main:app` and
verifies that startup and liveness do not resolve a vendor adapter. Run the
suite without production environment variables or credentials.
