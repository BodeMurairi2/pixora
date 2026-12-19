# Changelog

Notable changes to Pixora. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- SQLAlchemy models in `apps/models/models.py`:
  - `User`, `Picture` and `ImageTransformation`, sharing an abstract base with a UUID `id`, `created_at` and `updated_at` (timezone-aware, set by the database).
  - Deleting a user deletes their pictures, and deleting a picture deletes its transformations (`ON DELETE CASCADE`).
  - Transformations store their `parameters` and can point to a parent transformation, so edits form a chain for undo.
- Docker setup in `docker-compose.yml`:
  - `caddy`: reverse proxy and HTTPS. `/api/*` goes to FastAPI and everything else to the frontend. The domain comes from `DOMAIN` (`localhost` for now, with a local certificate).
  - `frontend`: nginx serving the built React app, with single-page-app routing (`docker/nginx/nginx.conf`).
  - `api`: FastAPI, built from `DOCKERFILE` (Python 3.12 slim, non-root user). Images are stored in Cloudflare R2, so the container keeps no files.
  - `db`: PostgreSQL 18, with a health check and the `postgres_data` volume.
  - `redis`: Redis 8 for caching (in memory only, nothing saved to disk).
  - Only Caddy publishes ports. PostgreSQL and Redis are on an internal network that only the API can reach.
  - The API container gets the `POSTGRES_*` values, and compose refuses to start if any of them is empty. The app builds the database URL itself (`DATABASE_URL` in `apps/config/settings.py`).
  - The API container gets `DOC_PATH` from `.env`, and compose refuses to start if it is empty.
- `.dockerignore`, so `venv/`, `.env`, `.git`, the notebook and the sample data stay out of the API image.
- React app created with Vite in `frontend/`, with a two-stage Dockerfile: Node builds the app, then nginx serves it.
- `.env.example` with the PostgreSQL settings, `REDIS_URL`, `DOMAIN`, `DOC_PATH` and the Cloudflare R2 settings.
- `apps/config/settings.py`: Pydantic settings that read environment variables first, then `.env`:
  - PostgreSQL, Redis, `DOMAIN`, `DOC_PATH` and Cloudflare R2 (`R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`, optional `R2_PUBLIC_URL`).
  - The PostgreSQL password and R2 secret key are `SecretStr`, so they are hidden when settings are printed or logged.
  - `DATABASE_URL` builds the async URL with `URL.create`, which escapes special characters in the password. `R2_ENDPOINT_URL` builds the R2 endpoint for boto3.
  - `get_settings()` reads the settings once and caches them.
- Alembic database migrations (`alembic.ini`, `migrations/`), using the async template:
  - `migrations/env.py` reads the database URL from the settings (`.env`) and compares the database with `Base.metadata` from `apps/models/models.py`.
  - Autogenerate also detects column type and server default changes.
  - The database URL in `alembic.ini` is left empty on purpose.
- `apps/starter.py`, connected to `apps/main.py` as the FastAPI lifespan:
  - On startup, PostgreSQL, Redis and Cloudflare R2 are checked at the same time, with 3 tries each.
  - Each service logs whether it started or failed. If any fails, the app refuses to start.
  - The Redis and R2 clients are shared on `app.state`, and connections are closed on shutdown.
- `apps/schemas/user.py`: request schemas for registration, login, forgot password and new password:
  - `password` / `confirm_password` (and `new_password` / `confirm_password`) must match.
  - New passwords need at least 8 characters and at most 72 bytes (bcrypt's limit).
  - Passwords are `SecretStr`, so they are hidden when a request is printed or logged.
  - `fullname` is trimmed and cannot be empty.

### Changed
- Backend folder renamed from `api/` to `apps/`. The DOCKERFILE now copies `apps/` and runs `apps/main.py`.
- `requirements.txt`: `opencv-python` replaced by `opencv-python-headless` (no GUI libraries needed in the container), `redis` client added, `boto3` added for Cloudflare R2, `bcrypt==5.1.0` added for password hashing, `alembic==1.20.1` added for migrations, and `uvicorn[standard]` pinned to `0.58.0`.
- `docs/implementation.md`: the data model section now describes the actual models, Stage 0 lists the Docker setup, and Stage 1 lists user accounts and file clean-up on delete.
- API docs moved under `/api`, so Caddy sends them to FastAPI instead of the React app:
  - `apps/main.py` serves the OpenAPI schema at `/api/openapi.json` (was `/openapi.json`).
  - `DOC_PATH` is now under `/api`, so the docs are at `https://localhost/api/<DOC_PATH>` locally.
- `.gitignore`: ignores `caddy-root.crt`, Caddy's local root certificate exported to trust `https://localhost` in the browser.

### Removed
- `DATABASE_URL` environment variable for the API container in `docker-compose.yml`. It was unused, because the settings build the URL from the `POSTGRES_*` values (with special characters in the password escaped). Its `user:${POSTGRES_PASSWORD}@host` pattern was also flagged by GitGuardian as a "Generic Password", a false positive since only a placeholder was committed.

### Fixed
- `apps/models/models.py`: all pylint errors and warnings, which were false alarms (`Mapped` "unsubscriptable", `func.now` "not callable"). The generated database tables are unchanged.

### Known issues
- `get_metadata` calls `image.size()`, but `size` is a value, not a function, so the call fails.
- `rotate_image` checks `image.mode == "R"`, which is never true, so images are not converted to RGBA when a transparent fill colour is used.
- The notebook loop that prints EXIF data compares suffixes without the dot (`"jpg"` instead of `".jpg"`), so it matches no files.

## 2026-12-18

### Added
- `resize_image` with four modes: `ENHANCE_DOWNSIZING` (Lanczos), `ENHANCE_UPSIZING` (bicubic), `PIXEL_ART_RESIZING` (nearest) and `GENERAL_RESIZING` (bilinear). It checks that the size goes in the direction the mode expects.
- `flip_image`: horizontal, vertical or both, using OpenCV.
- `calculate_crop_box`: crop box for a given aspect ratio, centred or from the top-left.
- `color_change`: brighten or darken an image by a factor from 0 to 255.
- Comparison section in the notebook that shows every option of each function next to the original, for two sample images.
- Project documentation: `README.md`, `docs/implementation.md` and `docs/changelog.md`.

## 2026-12-17

### Added
- `rotate_image` with a choice of resampling filter, canvas expansion and fill colour.
- `get_metadata` for filename, size, mode, format, EXIF orientation and image info.
- EXIF data check for the sample images.

## 2026-12-17: Initial setup

### Added
- FastAPI folder structure: `routers`, `services`, `models`, `schemas`, `db`, `middleware` (empty for now).
- `requirements.txt`: FastAPI, Pydantic, Pillow, OpenCV, NumPy, pandas, Matplotlib, SQLAlchemy (async), asyncpg and ipykernel.
- Sample images in `data/samples/`.
- `notebook/processing.ipynb` with `open_image` for loading images in RGB or grayscale.
- Empty placeholders for `DOCKERFILE`, `docker-compose.yml` and `.env.example`.
