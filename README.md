# Personal website

Source of https://dimitrijat.github.io/personal-website/. Plain HTML, CSS and JavaScript, with no runtime dependencies.

## Edit

- Text in English and Macedonian, projects and photos: `src/build.py`
- Styles: `src/style.css`, inlined into each page
- Dot portrait, air and wheat drawings: `assets/main.js`
- Letter reader, built with Claude: `assets/net.js`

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
| MKLearner | `assets/img/mklearner-720.webp`, `mklearner-1400.webp` | 720 and 1400 px |
| Small photo band | the names in `PHOTOS`, in `assets/travel/` | about 600 px |

The portrait is turned into dots in the browser. The share image, `assets/img/og.jpg`, is a screenshot and has to be retaken by hand.

## The network

`src/net/train.py` trains a small convolutional network on synthetic pen strokes of the 31 Macedonian capitals and writes `assets/net.bin` (one byte per weight) and `assets/net.json`. It reads 99.8% of held-out synthetic letters. That figure says nothing about real handwriting, which has not been measured.

The font is Roboto Flex (OFL, see `assets/fonts/OFL.txt`).
