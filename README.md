# Pixora

Pixora is a full-stack photo gallery. Users upload their pictures, browse them in a gallery and edit them in the browser: resize, crop, rotate, flip, adjust colours, compress, convert formats and apply computer-vision filters. Every edit is saved as a new version, so the original is never lost and any earlier version can be restored.

> **Status: early development.** The image-processing functions are being prototyped in a Jupyter notebook. The FastAPI backend has its folder structure in place but no endpoints yet, and the React frontend has not been started. See [docs/implementation.md](docs/implementation.md) for the plan and [docs/changelog.md](docs/changelog.md) for progress.

## Purpose

Pixora is a learning project. It is built in stages, and each stage covers one area of image processing and web development:

| Stage | Feature | What it teaches |
|---|---|---|
| 1 | Upload and gallery | File uploads, image metadata, storing files and records |
| 2 | Basic transformations | Pillow image objects, pixel access, filters and transform APIs |
| 3 | Compression and formats | Lossy vs lossless compression, JPEG / PNG / WebP trade-offs |
| 4 | OpenCV processing | Grayscale, blur, thresholding, edge and contour detection, colour spaces |
| 5 | Advanced features | Version history, undo, batch processing, processing pipelines |

## Features

Planned features, grouped by stage. Progress is tracked in [docs/implementation.md](docs/implementation.md).

- **Gallery:** upload images, extract dimensions, format and file size, then browse and view them.
- **Transformations:** resize, crop, rotate, flip, and brightness, contrast and saturation.
- **Compression:** JPEG quality settings, PNG optimisation and WebP conversion, with file-size and quality comparisons. The original file is always kept.
- **Computer vision:** grayscale, Gaussian blur, thresholding, Canny edges, colour-space conversion and contour detection.
- **Versioning:** a history of every edit, multiple versions per image, undo to an earlier version, batch processing and reusable pipelines.

## Tech stack

### Backend
| Tool | Role |
|---|---|
| [FastAPI](https://fastapi.tiangolo.com/) | REST API, file uploads, request validation |
| [Pydantic](https://docs.pydantic.dev/) | Request and response schemas |
| [SQLAlchemy](https://www.sqlalchemy.org/) (async) + [asyncpg](https://github.com/MagicStack/asyncpg) | Database access (ORM) |
| [PostgreSQL](https://www.postgresql.org/) | Stores image metadata and version history |
| [Cloudflare R2](https://developers.cloudflare.com/r2/) | Stores the image files (originals and edited versions) |
| [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html) | Uploads, downloads and deletes files in R2 through its S3-compatible API |
| [bcrypt](https://github.com/pyca/bcrypt) | Hashing user passwords |

### Image processing
| Tool | Role |
|---|---|
| [Pillow](https://python-pillow.org/) | Opening, saving, transforming and compressing images; EXIF metadata |
| [OpenCV](https://opencv.org/) | Computer-vision operations (filters, edges, contours, colour spaces) |
| [NumPy](https://numpy.org/) | Pixel arrays shared between Pillow and OpenCV |

### Analysis and prototyping
| Tool | Role |
|---|---|
| [Jupyter](https://jupyter.org/) | Trying out processing functions before they move into the API |
| [Matplotlib](https://matplotlib.org/) | Showing original and processed images side by side |
| [pandas](https://pandas.pydata.org/) | Comparing results, e.g. file size and quality across compression settings |

### Frontend
| Tool | Role |
|---|---|
| [React](https://react.dev/) | Gallery, upload and editing interface |
| [Vite](https://vite.dev/) | Development server and production build |

### Infrastructure
| Tool | Role |
|---|---|
| [Docker](https://www.docker.com/) / Docker Compose | Running all the services together |
| [Caddy](https://caddyserver.com/) | Reverse proxy and HTTPS: `/api/*` goes to FastAPI, everything else to the frontend |
| [nginx](https://nginx.org/) | Serving the built React app |
| [Redis](https://redis.io/) | Caching |

## Project structure

```
pixora/
├── apps/                # FastAPI backend (scaffold)
│   ├── main.py          # App entry point
│   ├── routers/         # API endpoints
│   ├── services/        # Image-processing and business logic
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas
│   ├── db/              # Database session and configuration
│   └── middleware/
├── data/samples/        # Sample images for experiments
├── notebook/
│   └── processing.ipynb # Prototypes of the processing functions
├── docs/
│   ├── implementation.md
│   └── changelog.md
├── requirements.txt
├── docker-compose.yml   # Planned
└── DOCKERFILE           # Planned
```

## Getting started

For now, only the notebook can be run.

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate

# Install the dependencies
pip install -r requirements.txt

# Open the notebook and choose the venv kernel
jupyter notebook notebook/processing.ipynb
```

Instructions for running the API, the database and the frontend will be added when those parts exist.

## Documentation

- [Implementation plan](docs/implementation.md): the stages, their tasks and progress.
- [Changelog](docs/changelog.md): what has changed so far.
