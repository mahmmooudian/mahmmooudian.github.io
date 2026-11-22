# Amir Mohammad Mahmoudian — AI Engineering Portfolio

A fully redesigned, responsive, static personal portfolio for [Amir Mohammad Mahmoudian](https://github.com/mahmmooudian), an AI engineer based in Tehran, Iran.

**Live production URL:** https://mahmmooudian.github.io/

## Design direction

A restrained, editorial, futuristic visual language. Deep navy/graphite surfaces, lime-green engineering accents, distinctive typography and custom CSS/SVG system illustrations. Content is written for technical hiring managers, research collaborators and clients, without invented testimonials or deployment claims.

## What's included

- Rewritten, personal hero with a custom animated AI-system schematic
- Six verified engineering projects linked to their GitHub repositories
- Working project-category filters (All / LLM & Agents / Research & ML / Product & Data)
- Custom monogram identity panel (no fabricated portrait), about narrative, engineering principles, technical practices, experience, education, research metrics, and contact
- Updated location, ongoing M.Sc. Systems Theory, and Python & AI teaching experience
- Separate research and employment histories
- Semantic markup, responsive navigation, skip link, visible focus styles, reduced-motion support
- Search/social metadata and JSON-LD structured data
- No build step, framework, API key, cookies or tracking scripts

## Structure

```
index.html
README.md
assets/
  css/styles.css
  js/main.js
  favicon.svg
```

## Preview locally

From the repository root:

```bash
python -m http.server 8000
```

Visit `http://localhost:8000`.

## Publish to GitHub Pages

This website is designed for the **user/organization site** repository named exactly `mahmmooudian.github.io`.

1. Review the written content and email address in `index.html`.
2. Back up the existing version or develop on a separate branch.
3. Copy these files to the **root** of `mahmmooudian/mahmmooudian.github.io` (maintaining asset paths).
4. Set **Settings → Pages → Build and deployment → Deploy from a branch → main → / (root)**.
5. Verify the site at `https://mahmmooudian.github.io/` once the Pages deployment completes.

Do not publish this repo to a different path without checking relative links and the canonical URL.

## Identity and visual assets

The identity graphic uses original HTML/CSS and does **not** imply a real photo. When a genuine, permission-cleared professional headshot becomes available, the identity section can be revised to incorporate it. Project visualizations are stylized explanatory graphics and are not screenshots of the running applications.

## Accuracy notes

Project descriptions refer to publicly documented repository functionality. The Med-AGCNet test results (92.47% accuracy and 0.9758 ROC-AUC) are benchmark results, not clinical evidence. Water-network PRV optimization uses surrogate models; WNTR/EPANET simulation is a separate path. Med-AGCNet research is shown as research, not university employment.

Before publishing, independently verify the experience dates, education status, research attribution, contact email, and any details subject to third-party confidentiality restrictions. Do not upload proprietary code, company datasets or private client material.

## Customize

- Content and links: `index.html`
- Brand colors, layouts and visual components: `assets/css/styles.css`
- Filter interaction, responsive navigation, scroll effects: `assets/js/main.js`
- Tab icon: `assets/favicon.svg`

## Licensing

No separate open-source license is granted by this redesign. Keep the repository's existing licensing decisions unless the owner elects to change them.
