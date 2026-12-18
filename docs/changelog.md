# Changelog

Notable changes to Pixora. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- `resize_image` with four modes: `ENHANCE_DOWNSIZING` (Lanczos), `ENHANCE_UPSIZING` (bicubic), `PIXEL_ART_RESIZING` (nearest) and `GENERAL_RESIZING` (bilinear). It checks that the size goes in the direction the mode expects.
- `flip_image`: horizontal, vertical or both, using OpenCV.
- `calculate_crop_box`: crop box for a given aspect ratio, centred or from the top-left.
- `color_change`: brighten or darken an image by a factor from 0 to 255.
- Comparison section in the notebook that shows every option of each function next to the original, for two sample images.
- Project documentation: `README.md`, `docs/implementation.md` and `docs/changelog.md`.

### Known issues
- `get_metadata` calls `image.size()`, but `size` is a value, not a function, so the call fails.
- `rotate_image` checks `image.mode == "R"`, which is never true, so images are not converted to RGBA when a transparent fill colour is used.
- The notebook loop that prints EXIF data compares suffixes without the dot (`"jpg"` instead of `".jpg"`), so it matches no files.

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
