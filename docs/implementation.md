# Implementation plan

Pixora is built in stages rather than all at once. Each stage adds one group of features and teaches one area of image processing.

Each new operation follows the same path:

1. **Prototype** the function in [notebook/processing.ipynb](../notebook/processing.ipynb) and compare the original and processed images.
2. **Move** it into `api/services/` once it behaves correctly.
3. **Expose** it through an endpoint in `api/routers/`, with Pydantic schemas in `api/schemas/`.
4. **Connect** it to the React frontend.

Legend: `[x]` done · `[~]` prototyped in the notebook · `[ ]` not started

---

## Stage 0: Project setup

- [x] Folder structure for the API (`routers`, `services`, `models`, `schemas`, `db`, `middleware`)
- [x] `requirements.txt` with pinned versions
- [x] Sample images in `data/samples/`
- [x] Prototyping notebook
- [ ] `.env.example` with the database URL and storage path
- [ ] `DOCKERFILE` for the API
- [ ] `docker-compose.yml` with the API and PostgreSQL
- [ ] React app scaffold

---

## Stage 1: Image upload and gallery

**Goal:** upload an image, store it and see it in a gallery. This is the first milestone.

- [ ] Upload images with FastAPI (`UploadFile`)
- [~] Read images with Pillow (`open_image`)
- [~] Extract dimensions, format and file size (`get_metadata`)
- [ ] Store files locally under a configurable storage folder
- [ ] Save metadata in PostgreSQL with SQLAlchemy
- [ ] Endpoints to list images, get one image and serve its file
- [ ] React gallery page and upload form

**Notes**
- Validate the file type by opening it with Pillow, not just by checking the extension.
- Rotate images according to their EXIF orientation when they are uploaded (`ImageOps.exif_transpose`).
- Save files under a generated name (e.g. a UUID) so user-supplied filenames never become file paths.

**Done when:** an image uploaded from the browser appears in the gallery and its metadata is in the database.

---

## Stage 2: Basic transformations

**Goal:** edit images with Pillow.

- [~] Resize (`resize_image`: enhanced downsizing, enhanced upsizing, pixel-art and general modes)
- [~] Crop (`calculate_crop_box`: aspect ratio, centred or from the top-left)
- [~] Rotate (`rotate_image`: resampling filter, expand, fill colour)
- [~] Flip (`flip_image`: horizontal, vertical, both)
- [~] Brightness (`color_change`: brighten or darken)
- [ ] Contrast
- [ ] Saturation
- [ ] Move the functions into `api/services/` and add endpoints
- [ ] Editing controls in the frontend

**Learn:** Pillow image objects, pixel access, image filters and the transformation APIs.

**Done when:** each transformation can be applied from the UI and the result is saved.

---

## Stage 3: Compression and formats

**Goal:** understand the difference between lossy and lossless compression in practice.

- [ ] JPEG quality settings
- [ ] PNG optimisation
- [ ] WebP conversion (lossy and lossless)
- [ ] Compare file size and image quality across settings (pandas table, Matplotlib charts)
- [ ] Always keep the original image; compressed files are saved alongside it

**Done when:** the user can export an image in a chosen format and quality and see how much smaller it is.

---

## Stage 4: OpenCV processing

**Goal:** add computer-vision operations as extra processing options.

- [ ] Grayscale conversion
- [ ] Gaussian blur
- [ ] Thresholding (binary, adaptive, Otsu)
- [ ] Canny edge detection
- [ ] Colour-space conversions (RGB, HSV, LAB)
- [ ] Contour detection

**Notes**
- Pillow stores colours as RGB and OpenCV as BGR, so convert when passing images between them.
- Keep one helper for converting Pillow images to NumPy arrays and back.

**Done when:** each operation is available in the editor next to the Stage 2 transformations.

---

## Stage 5: Advanced functionality

**Goal:** treat edits as a history instead of overwriting files.

- [ ] Transformation history (which operation, with which parameters, when)
- [ ] Multiple versions of an image
- [ ] Undo by going back to an earlier version
- [ ] Batch processing (one operation applied to many images)
- [ ] Image processing pipelines (a saved list of operations applied in order)

**Done when:** a user can view the version history of an image, restore any version and run a saved pipeline on a group of images.

---

## Draft data model

To be refined during Stage 1 and Stage 5.

| Table | Main columns |
|---|---|
| `images` | id, original filename, stored path, format, width, height, file size, created at |
| `image_versions` | id, image id, parent version id, stored path, format, width, height, file size, created at |
| `transformations` | id, version id, operation name, parameters (JSON), applied at |

The first version of each image is the original upload. Every edit creates a new version that points to its parent version.
