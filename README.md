# Personal website

Source of https://dimitrijat.github.io/personal-website/. Plain HTML, CSS and one small script, with no runtime dependencies.

## Edit

- Text (English and Macedonian), projects and places: `src/build.py`
- Styles: `src/style.css`, inlined into each page
- Focus ring: `assets/main.js`

Do not edit `index.html`, `mk/index.html`, `404.html`, `sitemap.xml` or the redirect pages by hand. They are generated:

```sh
python3 src/build.py   # pages
node src/cv.mjs        # CV.pdf, needs Playwright
python3 -m http.server # preview at http://localhost:8000
```

## Travel photos

Photos are in `assets/travel/`. To replace one with the original, export it as WebP about 800 px wide under the same name. To add a place, add a line to `PLACES` in `src/build.py`. The strip sorts itself by distance from Skopje.

Fonts are Sofia Sans and Sofia Sans Extra Condensed (OFL, see `assets/fonts/OFL.txt`).
