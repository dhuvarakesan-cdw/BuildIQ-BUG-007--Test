# BUG-007 -Test

## Backend

From `backend/`, install the project and start `api.main:app`:

```sh
python -m pip install .
python -m uvicorn api.main:app --no-access-log
```

`GET /api/health` returns HTTP 200 and `{"status":"ok"}`. It is a liveness
check; it does not connect to the vendor or database. To start the separate
worker process from the same directory, run `python -m api.worker`. No jobs
are registered in this scaffold, so the worker waits idle until shutdown.

Set `DATABASE_URL` through the approved runtime secret configuration to use
managed PostgreSQL (`postgresql://` or `postgresql+psycopg://`). Without a URL,
the app uses `backend/operational.sqlite3` when first needed. Run
`alembic upgrade head` from `backend/` to apply operational schema revisions;
there are no application tables in this scaffold. Use managed PostgreSQL in
production rather than the local fallback.

Configure `APP_PUBLIC_ORIGIN` as the HTTPS browser origin for session routes.
Cookies are host-only, HTTP-only, and scoped to `/api`; unsafe requests must
send the matching `Origin`. Sessions stay unavailable until a server-side
grant store is supplied. Only isolated `preview` and `test` environments
permit a loopback HTTP origin or `APP_VENDOR_MODE=synthetic`. The default
`APP_ENVIRONMENT=production` and `APP_VENDOR_MODE=live` never fall back to
fixtures. No real vendor contracts or synthetic control routes are defined.
API docs are disabled by default; set `APP_ENABLE_DOCS=true` to enable them.
