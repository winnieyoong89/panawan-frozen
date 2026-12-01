# Panawan Frozen: site source

Every HTML page in `website/` is generated. Don't edit `website/*.html` by hand; edit here and rebuild.

```bash
python3 src/build.py
```

| File | What it holds |
|---|---|
| `build.py` | The shared layout (head, header, menu, footer, phone action bar), page list, FAQ, structured data |
| `icons.svg` | Icon set used on every page |
| `pages/home.ms.html`, `home.en.html` | Homepage content (`{{faq}}` marks where the FAQ section goes) |
| `pages/about.*.html`, `privacy.*.html`, `terms.*.html` | Inner page content (the title area is added by `build.py`) |
| `pages/404.html` | "Page not found" content |
| `../website/styles.css` | The one stylesheet for every page (tokens at the top) |
| `../website/script.js` | Menu, open/closed status, copy address, photo viewer, fade-in |

To add a page: create `pages/<key>.ms.html` and `pages/<key>.en.html`, add two entries to `PAGES` in `build.py`, rebuild, and add the URLs to `hostinger-upload/public_html/sitemap.xml`.

## Packaging for Hostinger

    python3 src/package.py

Builds the site, copies it to `hostinger-upload/public_html/`, adds `.htaccess`, `robots.txt`
and `sitemap.xml` from `src/hosting/`, removes the draft noindex (404 keeps its own), checks
every link, and writes `hostinger-upload/panawanfrozen-website.zip`.

Every CSS, JS and image link gets `?v=<file hash>` at build time, so visitors' browsers fetch
a changed file straight away instead of using their cached copy. Upload the whole zip each time,
since every page's links change when any file changes.
