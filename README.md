# Amir Mohammad Mahmoudian — AI Engineering Portfolio

A responsive static portfolio with eight public engineering case studies, recorded project evidence, implementation-specific diagrams, and a centered illustrated greeting.

## Files and architecture

- `projects.json`: reviewed case-study text, recorded metrics and limitations.
- `architecture.json`: explicit nodes, directed edges, source references and view scopes for 16 logical diagrams.
- `scripts/architecture_data.py`: curated diagram source data.
- `scripts/build_diagrams.py`: Graphviz PNG and editable DOT renderer.
- `scripts/build.py`: Python standard-library static HTML generator.
- `index.html`, `projects/*.html`: ready-to-serve pages.
- `assets/diagrams/`: checked-in high-resolution diagrams and DOT files.
- `assets/css/styles.css`: responsive visual design.
- `assets/js/main.js`: navigation and category filtering.
- `assets/js/avatar-wave.js`: optional continuous, textured WebGL mesh deformation for the greeting.
- `assets/images/amir-welcome.webp`: a single intact AI-generated portrait based on the owner-provided image.
- `tests/`: static integrity checks and Playwright browser smoke checks.

No Node, remote runtime dependency, tracking or build server is required to serve the published files. The avatar is a 3D-style image with a continuous 2D mesh deformation, **not a rigged 3D model**. No hand image is cut away or independently overlaid. Reduced motion, unavailable WebGL and renderer failure retain the original portrait.

## Build and preview

```bash
python scripts/build.py
python -m unittest discover -s tests
python -m http.server 8000
```

Open http://localhost:8000. The already-built pages can also be opened directly. Graphviz is required only for regenerating diagrams, not for displaying the website.

To update diagrams, edit `scripts/architecture_data.py`, then run:

```bash
python scripts/architecture_data.py
python scripts/build_diagrams.py
python scripts/build.py
```

The diagrams are source-grounded logical views, not exhaustive call graphs. Each page includes explicit scope, a connection list, relevant source links, and a full-resolution image. Dashed edges represent optional or conditional paths.

## Deployment

Preview this version locally, create a dedicated branch in the existing portfolio repository, and copy the archive contents into the repository root. Review the diff, run the GitHub Actions checks, and merge after validation. Keep the existing GitHub Pages publishing configuration. Do not replace the repository's Git history or unrelated files. No proprietary SnappMarket source code or data is published; no hiring-assessment framing is included.

## Quality and ownership

Recorded evidence and results remain subject to the corresponding repository's documented limitations. Medical imaging results are research-only, not clinical validation. Public repository links identify implementation references; modified repositories can require diagram updates. No new source-code license has been added.
