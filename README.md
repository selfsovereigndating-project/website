# selfsovereigndating.com

The website for Love: `index.html` (landing, pilot, every screen), `queer.html` (LGBTQ+ at Love)
and `manual.html` (User’s Guide), `specs.html`, `map.html`, and `news.html` with one `news-<slug>.html` per post. Served with GitHub Pages (`.github/workflows/pages.yml`).

## Editing

The top-level pages, `style.css` and `site.js` are generated. Edit `gen_site.py` (copy, screen list),
`src/style.css` and `src/site.js`, then run (a news post is an entry in `NEWS` in `gen_site.py`
plus its body in `src/news/<slug>.html`):

    python3 gen_site.py --no-images     # pages only
    python3 gen_site.py                 # pages + screenshots into img/{light,dark,night}/

Screenshots and icons come from the `love` repository's `design/mockups/` folder (rendered there with
`build.py`). By default a `love` checkout is expected beside this repository; otherwise set `LOVE_MOCKUPS=/path/to/love/design/mockups`.

Commit the regenerated files; pushing to the default branch deploys them.
Preview locally: `python3 -m http.server 8765`.
