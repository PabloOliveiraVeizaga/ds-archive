# DS Archive

Local-first catalog for a personal Nintendo DS library (DSpico or any folder of `.nds` files).
This is **Milestone 1: project skeleton and database**. There are no scanning or metadata features yet.

## Requirements
- Linux, [uv](https://docs.astral.sh/uv/) (it installs Python 3.13 for you), Node 20.19+ or 22.12+.

## Run (two terminals)

```bash
# terminal 1: backend on 127.0.0.1:8000
cd backend
uv sync
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# terminal 2: frontend on 127.0.0.1:5173 (proxies /api to the backend)
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The sidebar chip shows **Backend online** when the proxy works.
API docs: http://127.0.0.1:8000/docs.

The backend applies migrations on every start. Data lives in `$XDG_DATA_HOME/ds-archive`
(fallback `~/.local/share/ds-archive`); override with `DS_ARCHIVE_DATA_DIR`.

## Checks (the milestone's definition of done)

```bash
cd backend  && uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run pytest
cd frontend && npm run typecheck && npm run lint && npm test && npm run build
```

Migrations by hand: `uv run alembic upgrade head`, `uv run alembic downgrade base`.
After changing a model: `uv run alembic revision --autogenerate -m "describe change"`
(a test fails if models and migrations drift apart).

## Layout

```
backend/
  app/
    main.py        app factory, middleware, lifespan (migrate, engine)
    config.py      settings and data directory
    errors.py      one error shape: {"error": {"code", "message", "details"}}
    security.py    mutation guard (allowed Origin + JSON bodies)
    api/           routers (health today)
    db/            SQLModel tables (spec section 8), session, Alembic helpers
    nds/           placeholder, implemented in M2
  migrations/      Alembic (0001 = full schema + Platform "nds" seed)
  tests/
frontend/
  src/
    app/           router, providers, layout shell (sidebar, mobile drawer)
    features/      one folder per sidebar item (placeholders) + health chip
    components/ui/ shadcn/ui components (Button, Card, Badge, Skeleton)
    lib/           api client (ApiError), query keys
```

## Security defaults
- Both servers bind to 127.0.0.1 only.
- Backend rejects any Host other than `localhost` / `127.0.0.1` (DNS rebinding).
- CORS only for the Vite origin. Mutating requests (POST/PUT/PATCH/DELETE) need an allowed
  `Origin` header and a JSON body, which blocks cross-site form posts. From `curl`, add
  `-H "Origin: http://localhost:5173" -H "Content-Type: application/json"`.

## Notes and deviations from the plan
- **`nds` module:** the plan says "moved over from the proof of concept", but the proof of concept
  was not among this milestone's inputs, so `app/nds/` is an empty package. M2 writes the parser
  against the golden headers from the card, so nothing is lost.
- **Timestamps** are timezone-aware UTC. SQLModel 0.0.50 rejects naive datetimes by default.
- **Versions** are whatever resolved on 2026-11-26 (React 19, Vite 8, Tailwind 4, TypeScript 6,
  React Router 8, Vitest 5). Both lockfiles are included.
- **Tailwind v4** (CSS-first config, no `tailwind.config.js`).
- **shadcn/ui:** components were written by hand in the shadcn "new-york" style, because the CLI
  needs its online registry. `components.json` is included, so `npx shadcn add ...` works on your machine.
- **Test dependency:** Starlette 1.x deprecates `httpx` for its `TestClient`, so `httpx2` is a dev
  dependency. Runtime `httpx` stays for the metadata providers (M4).
- A request with a foreign Host is rejected by Starlette's `TrustedHostMiddleware` with a plain
  text 400 before the app runs, so that one response does not use the JSON error shape.
