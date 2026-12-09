# i18n report

Branch `site/i18n`, written 9 December 2026. Nothing here is on `main` or live until the branch is merged: GitHub Pages serves
`main`. Merging publishes the English corrections and all seven languages at once.

Checked against the game repo `snowline-v2` at `09fe6f18` (branch `release/build-33`, `release/VERSION` 1.2.0), plus the live App
Store record (version 1.1.0 on sale at $2.99 since 4 December 2026). I could not confirm that this checkout contains everything in
build 35, so re-run the checks below against the build that ships.

## Done

### 1. Accuracy of the English pages

The old pages described a game "in development", "as designed". It is on sale. Changes, with the evidence:

| Page | Was | Now | Evidence |
|---|---|---|---|
| Home, support, press | "In development", "No release date announced", "Not yet", "None yet, on purpose" screenshots | On the App Store (button and links to `id6840454168`); screenshots section points at the App Store page | `itunes.apple.com/lookup`: release 2026-12-04, price 2.99 (the site still shows no price) |
| Home, press | "Draw a trail down the mountain", "the exact line you gave them" | "Build a run", "build the lifts, shape the runs" | Drawing runs is a Settings switch, off by default (`PlayerPrefsUiPrefs.DrawTools`, `settings.draw`); the default is piece by piece. The support page now says both |
| Home, press, support | "Walk the towers up the hill one at a time", "test carrier", "span too long" | "Add, move, see the price of every piece", "empty test chair", "towers too far apart / rope too low" | `LiftBuildFlow`, `lift.problem.*`, `settings.testFirst` (on by default) |
| Home | "Trails ... real terrain ... six mountains", "All future mountains are free updates" | "Pick one of 13, six of them real Colorado Continental Divide ground"; "All 13 mountains are in the game" | `MountainChoices.cs` lists 13 choices, six with real USGS terrain; the free-updates promise was only a backlog line (`docs/plan/EPIC.md`) |
| Home | Beginners "stop at the top of anything steep", "double blacks", "lift line visible across the valley", "glades", "second face", "save the diesel", "camera low and close" | Removed or replaced by audited store-copy claims (guests have a name, ability, budget, thoughts; zoom; prices; groomers; roads; ratings) | `appstore/listing.json` and the claims audits in `marketing/campaigns/`; `staff.advice.groomers.short`; `rating.cause.*` |
| Home | Third mark was a green curve labelled "blue square" | Marks match their colors and run green circle, blue square, black diamond | `ProtoResort.cs`: "circle green, square blue, diamond black" |
| Press | "100 words" described the design; "Status: in development"; "site mark isn't a final App Store icon" | Rewritten from the audited claims; status out now; Languages row; the real App Store icon | Icon equals the live artwork (mean difference under 1 of 255). `assets/icon.png` is now 180 px, `press/chairline-app-icon.png` 1024 px |
| Support | "It's designed to play offline", no languages, no saves count | "It plays offline", languages and how the game picks one, three saves, real menu paths | Owner confirmed offline play on a device (`marketing/STATUS-2026-12-09.md`); `UiLocale.cs`; `Strings.en.cs` |
| Privacy | Dated 28 Nov | Dated 9 December 2026. New: the game reads the phone's language and region (local only); "Links in the game" (Settings opens the privacy and support pages in the browser, nothing sent; no other link); a "Rating prompt" row (iOS's own prompt, nothing comes back) | `CoreLoopUI.cs:332` `Application.OpenURL`, only `SettingsSheet.cs:108-109`; `UiLocale.cs`; `RequestStoreReview` in `CoreLoopUI.RequestReview` |
| Terms | | Unchanged, date left at 28 November (nothing in them changed) | |

Verified unchanged and still true: no account, no ads, no in-app purchases (`appstore/products.yml` empty), no analytics (`submitAnalytics: 0`,
`cloudEnabled: 0`, no `cloudProjectId`), no permissions (every usage description empty), no network code (no `UnityWebRequest`,
`HttpClient`, socket or web package in `game/Packages/manifest.json`), no iCloud or CloudKit anywhere, iOS 18 minimum, App Privacy
published as Data Not Collected. Nothing in `game/ProjectSettings` or `appstore/privacy` changed in a way that touches the policy since
28 November except the CJK fonts (bundled, no network), the rating prompt and the language selection, which are now stated.
README rules kept: no price on any page (the check enforces it); drawings labelled as illustrations (footer on every page).

### 2. Generator

`python3 tools/build.py && python3 tools/check.py` passes (8 languages, 40 pages).

- `templates/` (English markup, `{{placeholders}}`), `i18n/<code>.json` (224 keys each), `i18n/languages.json`.
- English stays at the root; `de/ es/ fr/ it/ ja/ pt-br/ zh-hans/` hold the rest. `404.html` is untouched and English only.
- Every page: `<html lang>`, translated title, description, og and twitter tags, canonical to its own URL, `hreflang` for all eight plus
  `x-default`, `og:locale` (+ alternates), a footer switcher with native names, the JSON-LD description translated. `sitemap.xml`
  lists all 40 URLs with `xhtml:link` alternates. Translated privacy and terms pages end with the "English governs" line, linked to
  the English page.
- CSS: CJK-safe system font stacks per language (`:root:lang(ja)`, `:root:lang(zh)`), looser leading, no negative tracking, em
  widths. No external font, import or url().
- English output vs the pre-i18n pages: the build was first proved byte-identical to the corrected English pages apart from added
  lines (hreflang, og:locale, the switcher, `inLanguage` in the JSON-LD). `tools/check.py` keeps proving it against
  `tools/baseline-en/` (regenerate with `--accept-english` after an intended English edit).
- `tools/check.py` also covers: output in sync, every page for every language, no stray files, string tables (same keys, no empty
  value, same inline markup as English), html.parser well-formedness and balanced tags, duplicate ids, canonical, hreflang
  reciprocity and targets, internal links and anchors, sitemap URLs, no external resource, no price, the footer disclaimer, no tool attribution.
  I tested it fails on a broken link, an external stylesheet, a stale file and a price. I also served the site locally and fetched
  every link and asset: all 200 apart from the hand-written `404.html` (absolute `/chairline-site/` paths, correct on Pages only) and a path inside an HTML comment.
- I looked at the German, Japanese and Chinese pages in headless Chrome at desktop and 390 px width. Fixed: a Japanese headline
  breaking on one character, a narrow first table column in Chinese.

### 3. Translations

All 224 strings in all seven languages, written for each language rather than word for word, with the game's glossary terms and its
own menu labels (every label quoted on the support page was compared with the game's table for that language: Build, Ski run,
Chairlift, Draw runs, Test new lifts first, Settings). The legal pages follow the English sentence for sentence and add no promise.
`docs/i18n-review.md` says they are machine-assisted and not native-reviewed, and lists the terms to check per language.

## Not done

- **No native review of any language.** The legal pages above all. See `docs/i18n-review.md`.
- **iOS menu names in the crash-log steps** (Analytics Data and so on) are from memory, not from a device in each language.
- **App Store Connect was not touched.** The per-locale support, privacy and marketing URLs are in `README.md` for you to set.
  The game itself still opens the English support and privacy pages (`FrontEnd.PrivacyUrl`, `FrontEnd.SupportUrl`), and a test ties
  them to the English URLs, so a Japanese player tapping Privacy Policy in the game lands on English. **For the game repo, not a site
  change:** the game should open the page of the language it is showing (it already follows `Loc.Language`; the directory names are in
  the README table), with the English test updated to match.
- **`assets/og.png`** (kept as is for now, director's ruling) has the English words "Draw the trail. Build the lift, tower by tower." in the picture, used for every language. Drawing is a real
  option (Settings, Draw runs), so it is not false, but it is not what the pages lead with now. A new share card per language was not made.
- **Screenshots on the home page.** The section links to the App Store page. Real captures from the shipping build can go in the
  commented slot; I did not copy any.
- **Terms date** stays 28 November: the terms did not change.
- No network capture on a device, which the README says to do before relying on the privacy policy.

## Risks and things for you to decide

1. **The store copy says six mountains; the game has 13** (six real, seven generated). `appstore/listing.json`, the locale files and the
   screenshots say "six". The site now says 13. One of them is wrong in public; the build is the authority.
2. **Steam: ruled out, cut.** The director cut every "Steam version planned later" claim (home, support, press, all languages) because no
   marketing decision backs it. The privacy policy's "Changes" paragraph says "another platform" without naming one.
3. **Register: informal kept (director's ruling).** The game and store copy use it, and so do the legal pages. A native reviewer may still comment.
4. **"Loads nothing from other companies"** is true of the pages. The `apple-itunes-app` meta tag makes Safari on iPhone show an App
   Store banner, which Safari fetches from Apple, not the page. I left it, as before.
5. **Merging publishes everything at once**, including a changed English privacy policy. Read the English privacy page first.
6. **13 mountains, offline, no price** are claims I read from source and the owner's note; they are not re-measured on a device.
7. **Spanish and the "six real"/"13" wording**, the Italian color words for run marks ("cerchio verde") and the Japanese hero
   headline were chosen by me; see the review list.
