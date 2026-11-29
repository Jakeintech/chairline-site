# chairline-site

Marketing, support and privacy pages for **Chairline: Ski Resort Tycoon**.

Live: https://jakeintech.github.io/chairline-site/

| Use | URL |
|---|---|
| App Store support URL | https://jakeintech.github.io/chairline-site/support.html |
| App Store privacy policy URL | https://jakeintech.github.io/chairline-site/privacy-policy.html |
| App Store marketing URL | https://jakeintech.github.io/chairline-site/ |

Static HTML and CSS, served by GitHub Pages from the root of `main`. No build step.

## Rules

- No price anywhere until it is decided.
- The mountain drawings are illustrations and are labelled as such. The screenshot slot in
  `index.html` takes only real captures from the shipping build.

## Check before the game is submitted

- Every claim on `index.html`, `support.html` and `press.html` matches the build.
- `privacy-policy.html` matches the build: capture its network traffic on a device, confirm
  whether iCloud saving shipped, and compare with the App Store privacy label.
- Replace `assets/icon.png` with the final app icon.

## At release

- Swap "In development for iPhone" for the App Store button
  (`https://apps.apple.com/app/id6840454168`).
- Fill the screenshot slot, and update the status lines on the support and press pages.
