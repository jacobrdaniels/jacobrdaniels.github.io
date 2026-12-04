# Jacob Daniels — personal website

A static personal website inspired by the original Macintosh: an icon directory, monochrome document windows, and a real portrait. Built with HTML, CSS, and a small amount of JavaScript. No build step or runtime dependencies.

## Pages and content

- `index.html`: welcome, the summer 2027 Optiver internship, and portrait.
- `about.html`: the upcoming Optiver internship and past internships at Safran and Attollo Engineering, followed by early programming with LEGO robotics and books and a childhood photo.
- `projects.html`: SkyWater Pump Interface capstone, followed by Portfolio Analyzer, Build4Good John Street Pokerbot, and Skutor.
- `contact.html`: click-to-reveal email and a note pointing to the social links in the sidebar.
- `styles.css`: shared Macintosh layout, responsive styles, and print styles.
- `script.js`: email reveal, optional location, and back-to-top behavior.
- `telemetry.js`: lightweight page-view and link-click logging to the Cloudflare Worker, enabled only on the production hostname.
- `.github/telemetry/`: separately deployed Cloudflare Worker, private D1 log, password sign-in, tests and operations documentation. The Pages artifact excludes this directory.

Edit the page HTML directly to replace the placeholder text and images. LinkedIn links are in each page's HTML. The Contact page reveals the email only after a button click; `PROFILE.emailEncoded` in `script.js` holds a Base64-encoded address. This deters basic email harvesters but is not encryption or bot verification: sophisticated scrapers can decode it. The button supports keyboard activation and moves focus to the revealed email link. Without JavaScript, Contact directs visitors to LinkedIn. Set the optional `PROFILE.location` when ready. The core navigation works without JavaScript.

The portrait is the supplied original in `assets/jacob-portrait.jpg`. Fonts and artwork are local. Sysfont by Alina Sava (SIL OFL 1.1) provides the Chicago-style interface lettering; Geneva 9.2 by Techstar01, based on Kelsey Higham's Geneva recreations (Creative Commons Attribution Share Alike 3.0), provides the pixel Geneva body text. Both supplied font files are unmodified. Attribution, source links, and license records are available in `attributions.txt` and `assets/fonts/`. The original Sysfont and Geneva 9.2 licenses and readmes are preserved exactly as supplied. Geneva 9.2 uses a 16-unit pixel grid: body text and labels default to 32px. The small `pixel-text.js` enhancement chooses the nearest whole physical-pixel size using the display pixel ratio and nudges text origins onto that grid. It responds to viewport and resolution changes, font loading, and page reflow. Text remains selectable, browser zoom remains available, and printing and JavaScript-disabled browsing retain the static default. Text sizes and line wrapping change in steps during zoom; browser rounding and smoothing can still soften edges.

The Optiver triangle on Home and About is `assets/optiver-mark.svg`, a vector built from the triangle path in the wordmark on optiver.com. The other experience logos use the supplied originals in `assets/safran-logo.png` and `assets/attollo-logo.webp`. The SVG view boxes in `about.html` crop them to their symbols while preserving the original artwork and colors.

About includes the original childhood photo from the school Google Takeout profile in `assets/jacob-2016.jpg`; its EXIF capture date is January 23, 2016. The supplied cover of Bryson Payne's *Teach Your Kids to Code* is in `assets/teach-your-kids-to-code.png`.

The main desktop uses the Pixel landscape option from the wallpaper preview, preserved in `assets/desktop-landscape.svg`. It stays fixed behind both short and scrolling pages; print styles use a white background.

## Local preview

Open `index.html` directly, or serve this directory:

```sh
python -m http.server 8765
```

Then visit `http://localhost:8765/index.html`.

## Reference material

The previous eight-style gallery is preserved in `style-atlas/index.html`. The standalone Classic Macintosh reference remains outside this repository in the parent project's `classic-macintosh-reference` folder.

## Deployment

`.github/workflows/static.yml` deploys to GitHub Pages when `master` is pushed. It does not publish the repository root directly: `.github/scripts/build_site.py` first copies the site into `_site`, converts every PNG and JPEG there to WebP (PNGs losslessly, JPEGs at quality 80), and points the relative image references in the copied HTML and CSS at the WebP files. The repository keeps the original images and the pages keep referencing them, so local preview needs no build. To add an image, commit a PNG or JPEG and reference it as usual. An image whose WebP would not be smaller is published unchanged, the originals are published too, and absolute URLs such as the social preview image are left alone. A failed conversion fails the deploy and leaves the live site on the previous version.

To reproduce the published copy locally, install Pillow and run `python3 .github/scripts/build_site.py _site`. Use the explicit `index.html` URL if a browser has cached the former custom-domain redirect.

The private telemetry table is at https://stats.jrdaniels.net/. The password verifier is a Cloudflare secret; no login secret is embedded in the static site. See `.github/telemetry/README.md` for limits, retention, tests, and deployment.
