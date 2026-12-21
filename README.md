# MR(O) lang

Source of [mrolang.org](https://mrolang.org): the MR(O) language, its script and the Book of Quantum Wisdom.

MR(O) is a hierarchical language for quantum algorithms. Two letters, measurement **M(P)** and rotation **R(P,t)** about a Pauli string, grow into syllables, words and phrases. **O** lifts a classical CPU function to a quantum oracle.

## Layout

| Path | Content |
|---|---|
| `site/content/` | Page fragments: concept, script, book, spec |
| `site/glyphs.py` | Glyph engine of the script (Fall, Turn, Seal and marks, as SVG) |
| `site/build.py` | Builds the static site into `docs/` |
| `site/style.css`, `site/fonts/` | Style; EB Garamond and Cormorant SC (SIL Open Font License) |
| `docs/` | Built site, uploaded to the web server (see Deploy) |

## Build

```
python3 site/build.py
```

The build writes `docs/` with `robots.txt`, `sitemap.xml`, `404.html` and the pages. `docs/og.png` (the social preview image) is kept between builds.

## Deploy

The site is uploaded to the web server by the workflow `deploy-mrolang.yml` in `quantag/qnative`, which already holds the SSH secrets of the server. It checks out `docs/` of this repository and copies it with rsync over SSH. It runs every three hours and by hand (Actions → Deploy mrolang.org → Run workflow). The web server should serve `404.html` for missing pages.
