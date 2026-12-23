# chairline-site

Marketing, support and privacy pages for **Chairline: Ski Resort Tycoon**, in English, German, Spanish, French, Italian,
Japanese, Brazilian Portuguese and Simplified Chinese.

Live: https://jakeintech.github.io/chairline-site/

## URLs for App Store Connect

Base: `https://jakeintech.github.io/chairline-site/`. English is at the root; each other language has its own directory.

| App Store Connect locale | Language dir | Support URL | Privacy policy URL | Marketing URL |
|---|---|---|---|---|
| English (U.S.), English (U.K.) | (root) | `support.html` | `privacy-policy.html` | (root) |
| German (de-DE) | `de/` | `de/support.html` | `de/privacy-policy.html` | `de/` |
| Spanish (Spain, es-ES) and Spanish (Mexico, es-MX) | `es/` | `es/support.html` | `es/privacy-policy.html` | `es/` |
| French (fr-FR) | `fr/` | `fr/support.html` | `fr/privacy-policy.html` | `fr/` |
| Italian (it) | `it/` | `it/support.html` | `it/privacy-policy.html` | `it/` |
| Japanese (ja) | `ja/` | `ja/support.html` | `ja/privacy-policy.html` | `ja/` |
| Portuguese (Brazil, pt-BR) | `pt-br/` | `pt-br/support.html` | `pt-br/privacy-policy.html` | `pt-br/` |
| Chinese, Simplified (zh-Hans) | `zh-hans/` | `zh-hans/support.html` | `zh-hans/privacy-policy.html` | `zh-hans/` |
| Korean (ko) and any other locale | (root) | `support.html` | `privacy-policy.html` | (root) |

Prefix each with the base, for example `https://jakeintech.github.io/chairline-site/de/privacy-policy.html`. The game itself
opens the English support and privacy pages from Settings (`FrontEnd.PrivacyUrl`, `FrontEnd.SupportUrl` in the game repo, which a
test keeps equal to the URLs in the game repo's `appstore/app-info.json` and `appstore/listing.json`).

## How the site is made

Static HTML and CSS, served by GitHub Pages from the root of `main`. The pages are generated, and the generated files are
committed, so GitHub Pages needs no build step.

    python3 tools/build.py      # write every page and sitemap.xml
    python3 tools/check.py      # check everything (build in sync, links, hreflang, no outside loads, English unchanged, ...)

Python 3, standard library only.

| Path | What it is |
|---|---|
| `templates/` | The page templates (`index.html`, `support.html`, ...) and the shared head, header and footer. English markup with `{{placeholders}}`. |
| `i18n/en.json` | Every sentence on the site, one key each. The source of the English pages. |
| `i18n/<code>.json` | The same keys in another language. |
| `i18n/languages.json` | The languages: code, output directory, native name, hreflang, og:locale. |
| `tools/build.py` | Templates and tables into pages. The docstring lists the placeholder and inline-markup syntax. |
| `tools/check.py` | The checks. `tools/baseline-en/` is the English pages as they were before i18n, which the check compares with. |
| `index.html`, `support.html`, `press.html`, `privacy-policy.html`, `terms-of-service.html` | English output, at the root. Generated: edit the template or `en.json`, not these. |
| `de/`, `es/`, `fr/`, `it/`, `ja/`, `pt-br/`, `zh-hans/` | Output for the other languages. Generated. |
| `404.html` | Written by hand, English only (GitHub Pages serves one 404). Not generated. |
| `docs/i18n-review.md` | Which translations are machine-assisted, and the terms a native reader should check. |
| `docs/i18n-report.md` | What was done, what is not, the risks. |

Change a sentence: edit its key in `i18n/en.json`, run `python3 tools/build.py`, then update the same key in every other
`i18n/<code>.json` (the check fails until every table has every key). If the English meaning changed, `python3 tools/check.py
--accept-english` records the new English as the baseline.

## Add a language

1. Add a line to `i18n/languages.json`: `code` (the file name), `dir` (output directory, lower case), `name` (its own name for itself,
   shown in the footer switcher), `hreflang` (also the `<html lang>`), `og_locale`.
2. Copy `i18n/en.json` to `i18n/<code>.json` and translate every value. Keep the inline markup: `**bold**`, `[[page|text]]`,
   `[[mail:kind]]`, `[[ext:id|text]]`, `[[english|text]]`. The text before the `|` is a link target, the text after it is yours.
   Do not put HTML in a string. Use the game's own words for the game's own things (the glossary in the game repo,
   `docs/localization/glossary-<tag>.md`, and the store copy in `appstore/locales/`).
3. If the language is Chinese, Japanese or Korean, check the font stacks at the end of `assets/site.css` (`:root:lang(...)`).
   System fonts only: the privacy policy promises the site loads nothing from other companies.
4. `python3 tools/build.py && python3 tools/check.py`, look at the pages, add the language to `docs/i18n-review.md`, and add the
   row to the table above.

## Campaign links and English-only pages (2026-12-11)

- Every App Store link is made by `store_link()` in `tools/build.py` and carries a campaign token (`ct=cl-site-*`).
  Apple counts `ct` only with the provider token `pt`: read it once in App Store Connect (Apps > Analytics >
  Acquisition > Campaigns), set `PT = "..."` at the top of `tools/build.py`, and rebuild. That is the whole change.
- `EN_ONLY` in `tools/build.py` lists pages written in English straight into their template, with no string keys
  (`how-chairline-plays.html` and the guides). They are built for English only, are in the sitemap, and
  carry no hreflang alternates. Captures must come from the game, captioned as captures.
- Each guide's title, description, questions and home page blurb are in `EN_ONLY_META`. The questions are printed on the
  page and in its FAQPage data from that one list. The English home page links every guide (`{{@guides}}`).
- When a page changes, update its date in `LASTMOD` in `tools/build.py`.
- `tycoon-games-no-ads-no-in-app-purchases.html` says what other games' App Store pages said on December 23, 2026. Read them
  again before changing it, and rewrite that page if Chairline's own price model ever changes.

## Rules

- No price anywhere. The check fails on one.
- The mountain drawings are illustrations and are labelled as such, in every language (the footer says so on every page). The
  screenshot section of the home page links to the App Store page; real captures from the shipping build can be added there, and
  nothing else.
- Nothing loads from another company: no external fonts, scripts, images, stylesheets or frames. The check fails on one.
- Translated legal pages (privacy policy, terms) end with a line saying the translation is for convenience and the English
  governs. The English page is the one that counts.
- English is the source. A claim goes into `en.json` first, and into the others after.

## Check before the game ships an update

- Every claim on the home, support and press pages matches the build. Last checked on 9 December 2026 against the game repo at
  `09fe6f18` (version 1.2.0, build 35 queued): the claims audits are in the game repo under `marketing/campaigns/`.
- The privacy policy matches the build. Re-check three things: no network code (the game opens a web page only from Settings, for
  the privacy policy and support links), every usage description empty in the player settings, and Unity services off
  (`cloudEnabled: 0`). Capture the app's network traffic on a device before relying on this, and compare with the App Privacy
  answers in the game repo (`appstore/privacy/app-privacy-answers.md`).
- If the game adds a network call, a web link, a permission or a purchase, change the privacy policy first, in English and in every
  language.
- The site's icon is the game's App Store icon (`assets/icon.png` at 180 px, `press/chairline-app-icon.png` at 1024 px). Replace both
  if the icon changes.
- `assets/og.png` (the share card) has English text in the image. It is the same for every language.
