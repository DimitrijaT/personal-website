# Personal website

Source of https://dimitrijat.github.io/personal-website/. Plain HTML, CSS and JavaScript, with no runtime dependencies.

## Edit

- Text in English and Macedonian, and the list of app screens: `src/build.py`
- Styles: `src/style.css`, inlined into each page
- Dot portrait: `assets/main.js`

`index.html`, `mk/index.html`, `404.html`, `sitemap.xml` and the redirect pages are generated, so do not edit them by hand:

```sh
python3 src/build.py    # pages
node src/cv.mjs         # CV.pdf, needs Playwright
python3 -m http.server  # preview at http://localhost:8000
```

## Replace a photo

Save the new photo as a lossy WebP under the same file name, then run `python3 src/build.py`.

| Photo | Files | Width |
| --- | --- | --- |
| Portrait (square, light background, face near the centre) | `assets/img/portrait-480.webp`, `portrait-800.webp` | 480 and 800 px |
| Zegin app | `assets/img/zegin-app-480.webp`, `zegin-app-900.webp` | 480 and 900 px |
| Zegin banner | `assets/img/zegin-banner-480.webp`, `zegin-banner-800.webp` | 480 and 800 px |
| MKLearner screens | `assets/img/mklearner-NAME-360.webp`, `mklearner-NAME-720.webp`, for each name in `SCREENS` | 360 and 720 px |
| Photo next to the contact details (3:4) | `assets/img/contact-640.webp`, `contact-1280.webp` | 640 and 1280 px |

Remove the metadata from phone photos before you add them: it can include the GPS position.

The portrait is turned into dots in the browser. The share image, `assets/img/og.jpg`, is a screenshot and has to be retaken by hand.

## Font

The typeface is Roboto Flex (OFL, see `assets/fonts/OFL.txt`).
