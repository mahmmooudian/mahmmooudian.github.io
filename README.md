# Amir Mohammad Mahmoudian — AI Engineering Dashboard

An accessible, responsive static engineering portfolio with nine individually documented case studies, 18 implementation-grounded architectural views, a public downloadable CV and an interactive Hugging Face Space.

- **Live portfolio:** https://mahmmooudian.github.io/
- **Live Type-2 research workbench:** https://huggingface.co/spaces/Mahmmooudian/type2-uncertainty-lab
- **Design:** dark dashboard, persistent desktop workspace rail, collapsible mobile navigation, filterable and searchable project cards, code-native diagrams, research and career sections.

## Architecture

| Path | Responsibility |
| --- | --- |
| `projects.json` | Reviewed project text, metrics, scope and limitations |
| `architecture.json` | Explicit nodes, edges, implementation references and scoped architecture data |
| `scripts/architecture_data.py` | Curated architecture definitions |
| `scripts/build_diagrams.py` | Graphviz PNG and editable DOT renderer |
| `scripts/build.py` | Python standard-library static site generator, including SEO sitemap |
| `index.html`, `projects/*.html` | Ready-to-serve generated pages; existing case study URLs preserved |
| `assets/css/styles.css` | Responsive design, accessibility focus, reduced-motion support |
| `assets/js/main.js` | Navigation, section highlighting, project filters, search and keyboard shortcut |
| `assets/documents/` | Privacy-safe public CV PDF |
| `tests/` | Static integrity and Chromium desktop/tablet/mobile smoke tests |

No build server, Node runtime, analytics trackers, external fonts or API keys are needed at runtime. Charts on project cards are scoped illustrative workflows; the Type-2 Gaussian FOU SVG is computed analytically. Full case study diagrams contain source references and are not exhaustive call graphs. Project metrics are recorded evidence, not live service telemetry. Medical imaging is research only; Type-2 membership is not universally superior over strong robust baselines.

## Reproduce locally

```sh
python scripts/build.py
python -m unittest discover -s tests
node --check assets/js/main.js
python -m http.server 8000
```

Open http://localhost:8000. In a Chromium-capable environment, install Playwright and run:

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser_smoke.py
```

Graphviz is needed only to regenerate the checked-in full-resolution architecture diagrams.

```sh
python scripts/architecture_data.py
python scripts/build_diagrams.py
python scripts/build.py
```

## Validation and publication

GitHub Actions validates reproducible generated pages, static link targets, project/diagram counts and browser interaction at desktop, tablet and phone sizes. The website remains on GitHub Pages at its existing URL. The prior version is preserved in Git history, and the old portrait assets remain in the repository but are not downloaded by the dashboard.

The public CV intentionally excludes the private phone number. Public repository links identify implementation sources; updated repositories can require diagram revisions. No new code license or unsupported research claim is asserted.
