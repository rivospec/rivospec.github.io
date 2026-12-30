# RivoSpec storefront

One static page for GitHub Pages. No build step.

- **Turn on requests:** in `index.html`, search for `THE ONE SETTING` and paste a Formspree or Google Form link into `data-endpoint`.
- **Publish:** put these files at the root of the repository, then choose the `main` branch under Settings > Pages.
- **Fonts:** Pontano Sans (headings) and Libre Franklin (body), hosted in `assets/` under the SIL Open Font License. The logo lettering is outlined DejaVu Sans Bold.
- **Logos:** `tools/make_logos.py` regenerates the four SVGs in the current folder (needs `matplotlib`).
