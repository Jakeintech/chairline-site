#!/usr/bin/env python3
"""Build the Chairline site from templates and string tables. Python 3 standard library only.

    python3 tools/build.py            write every page and sitemap.xml
    python3 tools/build.py --check    write nothing; exit 1 if a file on disk is not what the build makes

Input:   templates/*.html          page templates and partials (English markup, {{placeholders}})
         i18n/languages.json       the languages: code, output directory, native name, hreflang, og:locale
         i18n/<code>.json          one string table per language (en.json is the source; every key in it is required)
Output:  English at the site root, every other language in its own directory (de/, es/, ...), sitemap.xml.

Placeholders in a template:
    {{key}}          the string, inline markup rendered, text escaped
    {{key|a}}        the string as an attribute value (also escapes double quotes, no markup)
    {{@name}}        a value the builder computes (language, paths, head links, language switcher, ...)
    {{@cur:page}}    ' aria-current="page"' when the page being built is `page`
    {{>partial}}     the contents of templates/partial.html

Markup inside a string:
    **bold**                      <strong>
    [[support|text]]              link to another page of the same language (index, support, press, privacy, terms)
    [[english|text]]              link to the English version of this page
    [[mail:support]]              mailto link with the subject for that kind of mail (support, crash, press, privacy, terms)
    [[ext:appstore|text]]         link to a fixed outside page (see EXTERNAL)
"""
from __future__ import annotations

import json
import posixpath
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://jakeintech.github.io/chairline-site/"
EMAIL = "info@jakeawilliams.com"

PAGES = [
    # id, file name
    ("index", "index.html"),
    ("support", "support.html"),
    ("press", "press.html"),
    ("privacy", "privacy-policy.html"),
    ("terms", "terms-of-service.html"),
]
LEGAL = ("privacy", "terms")
# English-only pages: written in English straight into templates/<id>.html (no string keys), so they need no
# translation. They are built for English only, listed in the sitemap, and carry no hreflang alternates.
EN_ONLY = [("how", "how-chairline-plays.html")]
EN_ONLY_META = {
    "how": {
        "title": "How Chairline plays: a 3D ski resort tycoon for iPhone",
        "desc": "Real captures from Chairline: build lifts, runs, roads and a base village, set prices and read what guests think. Free to start, no ads, plays offline.",
        "og": "assets/og-how.jpg",
    },
}
MAIL_SUBJECT = {
    "support": "Chairline support",
    "crash": "Chairline crash",
    "press": "Chairline press",
    "privacy": "Chairline privacy",
    "terms": "Chairline",
}
# Apple counts a campaign token (ct) only when the link also carries the provider token (pt). Read pt once in App
# Store Connect (Apps > Analytics > Acquisition > Campaigns, "Generate a campaign link"), put it here, rebuild.
PT = ""
CHAIRLINE_ID = "6840454168"
SNOWLINE_ID = "6834599728"
SNOWLINE_PUZZLE_PPID = "83811722-57b2-4877-b52c-92951601dca7"  # Snowline custom page "Puzzle Planners"


def store_link(app_id, ct, ppid=None):
    """App Store link with an optional custom product page and a campaign token (and pt once it is set)."""
    query = (["pt=" + PT] if PT else []) + (["ppid=" + ppid] if ppid else []) + ["ct=" + ct]
    return "https://apps.apple.com/app/id%s?%s" % (app_id, "&amp;".join(query))


EXTERNAL = {
    "appstore": store_link(CHAIRLINE_ID, "cl-site"),
    "snowline": store_link(SNOWLINE_ID, "cl-site-snowline", SNOWLINE_PUZZLE_PPID),
    "versus": "https://jakeintech.github.io/snowline-site/snowline-or-chairline.html",
    "howplays": "https://jakeintech.github.io/chairline-site/how-chairline-plays.html",
    "refund": "https://reportaproblem.apple.com",
    "apple_privacy": "https://www.apple.com/legal/privacy/",
    "github_privacy": "https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement",
    "eula": "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/",
}
ENTITIES = {"\u00a9": "&copy;", "\u00d7": "&times;"}


class BuildError(Exception):
    pass


def load_languages():
    return json.loads((ROOT / "i18n" / "languages.json").read_text(encoding="utf-8"))


def load_strings(code):
    path = ROOT / "i18n" / (code + ".json")
    if not path.exists():
        raise BuildError("missing string table i18n/%s.json" % code)
    return json.loads(path.read_text(encoding="utf-8"))


def esc(text, quote=False):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    if quote:
        text = text.replace('"', "&quot;")
    for char, entity in ENTITIES.items():
        text = text.replace(char, entity)
    return text


def page_file(page_id):
    return dict(PAGES + EN_ONLY)[page_id]


def page_href(page_id):
    """Link to a page from a page in the same directory."""
    return "./" if page_id == "index" else page_file(page_id)


def page_url(lang, page_id):
    path = (lang["dir"] + "/" if lang["dir"] else "")
    return SITE + path + ("" if page_id == "index" else page_file(page_id))


def out_path(lang, page_id):
    return ROOT / lang["dir"] / page_file(page_id) if lang["dir"] else ROOT / page_file(page_id)


def relative_page(from_lang, to_lang, page_id):
    """Relative link from a page in from_lang to the same page in to_lang."""
    start = from_lang["dir"] or "."
    target = to_lang["dir"] or "."
    rel = posixpath.relpath(target, start)
    if page_id == "index":
        return rel + "/"
    return (rel + "/" if rel != "." else "") + page_file(page_id)


class Renderer:
    def __init__(self, languages, lang, strings, english):
        self.languages = languages
        self.lang = lang
        self.strings = strings
        self.english = english
        self.page = None
        self.used = set()

    def get(self, key):
        self.used.add(key)
        if key not in self.strings:
            raise BuildError("%s: missing string %r" % (self.lang["code"], key))
        return self.strings[key]

    # ---- inline markup
    TOKEN = re.compile(r"(\[\[.+?\]\]|\*\*.+?\*\*)")

    def inline(self, text):
        out = []
        for part in self.TOKEN.split(text):
            if part.startswith("[["):
                out.append(self.link(part[2:-2]))
            elif part.startswith("**"):
                out.append("<strong>%s</strong>" % esc(part[2:-2]))
            else:
                out.append(esc(part))
        return "".join(out)

    def link(self, inner):
        target, _, label = inner.partition("|")
        if target.startswith("mail:"):
            kind = target[5:]
            if kind not in MAIL_SUBJECT:
                raise BuildError("unknown mail kind %r" % kind)
            href = "mailto:%s?subject=%s" % (EMAIL, MAIL_SUBJECT[kind].replace(" ", "%20"))
            return '<a href="%s">%s</a>' % (href, esc(label or EMAIL))
        if target.startswith("ext:"):
            kind = target[4:]
            if kind not in EXTERNAL:
                raise BuildError("unknown external link %r" % kind)
            return '<a href="%s">%s</a>' % (EXTERNAL[kind], esc(label))
        if target == "english":
            english = self.languages[0]
            return '<a href="%s" hreflang="en" lang="en">%s</a>' % (
                relative_page(self.lang, english, self.page), esc(label))
        if target in dict(PAGES + EN_ONLY):
            return '<a href="%s">%s</a>' % (page_href(target), esc(label))
        raise BuildError("unknown link target %r" % target)

    # ---- computed values
    def head_alternates(self):
        if self.page in dict(EN_ONLY):
            return '<link rel="alternate" hreflang="en" href="%s">' % page_url(self.lang, self.page)
        lines = []
        for lang in self.languages:
            lines.append('<link rel="alternate" hreflang="%s" href="%s">' % (lang["hreflang"], page_url(lang, self.page)))
        lines.append('<link rel="alternate" hreflang="x-default" href="%s">' % page_url(self.languages[0], self.page))
        return "\n".join(lines)

    def og_locale(self):
        lines = ['<meta property="og:locale" content="%s">' % self.lang["og_locale"]]
        for lang in self.languages:
            if lang["og_locale"] != self.lang["og_locale"]:
                lines.append('<meta property="og:locale:alternate" content="%s">' % lang["og_locale"])
        return "\n".join(lines)

    def json_ld(self):
        data = {
            "@context": "https://schema.org",
            "@type": "VideoGame",
            "name": self.get("site.name"),
            "alternateName": "Chairline",
            "description": self.get("index.ld_desc"),
            "image": SITE + "assets/og.png",
            "url": page_url(self.lang, "index"),
            "applicationCategory": "GameApplication",
            "genre": ["Simulation", "Strategy"],
            "operatingSystem": "iOS 18.0 or later",
            "gamePlatform": ["iPhone"],
            "playMode": "SinglePlayer",
            "inLanguage": self.lang["hreflang"],
            "author": {"@type": "Person", "name": "Jake Williams"},
        }
        body = json.dumps(data, indent=2, ensure_ascii=False)
        return '<script type="application/ld+json">\n%s\n</script>\n' % body.replace("</", "<\\/")

    def switcher(self):
        lines = ['  <nav class="lang" aria-label="%s">' % esc(self.get("common.lang_aria"), True)]
        for lang in self.languages:
            current = ' aria-current="true"' if lang is self.lang else ""
            lines.append('    <a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (
                relative_page(self.lang, lang, "index" if self.page in dict(EN_ONLY) else self.page), lang["hreflang"], lang["hreflang"], current, esc(lang["name"])))
        lines.append("  </nav>")
        return "\n".join(lines) + "\n"

    def legal_note(self):
        if self.lang["dir"] == "" or self.page not in LEGAL:
            return ""
        return '  <p class="legal-note">%s</p>\n' % self.inline(self.get("common.english_governs"))

    def computed(self, name):
        page = self.page
        if name == "lang":
            return self.lang["hreflang"]
        if name == "base":
            return "../" if self.lang["dir"] else ""
        if page in EN_ONLY_META and name in ("title", "desc", "ogtitle", "ogdesc"):
            meta = EN_ONLY_META[page]
            return esc(meta["title"] if name in ("title", "ogtitle") else meta["desc"], name != "title")
        if name == "ogimage":
            return SITE + (EN_ONLY_META[page]["og"] if page in EN_ONLY_META else "assets/og.png")
        if name == "store":
            return store_link(CHAIRLINE_ID, "cl-site-" + page)
        if name == "store_tycoon":
            return store_link(CHAIRLINE_ID, "cl-site-" + page, "96847afe-c592-4a64-a7eb-921bbfef60e0")
        if name == "title":
            return esc(self.get(page + ".title"))
        if name == "desc":
            return esc(self.get(page + ".desc"), True)
        if name == "ogtitle":
            key = page + ".ogtitle"
            return esc(self.get(key if key in self.strings else page + ".title"), True)
        if name == "ogdesc":
            key = page + ".ogdesc"
            return esc(self.get(key if key in self.strings else page + ".desc"), True)
        if name == "url":
            return page_url(self.lang, page)
        if name == "alternates":
            return self.head_alternates()
        if name == "og_locale":
            return self.og_locale()
        if name == "extra_head":
            return self.json_ld() if page == "index" else ""
        if name == "switcher":
            return self.switcher()
        if name == "legal_note":
            return self.legal_note()
        raise BuildError("unknown computed value @%s" % name)

    # ---- templates
    PLACEHOLDER = re.compile(r"\{\{\s*([^}|]+?)\s*(?:\|\s*(\w+)\s*)?\}\}")

    def template(self, name):
        text = (ROOT / "templates" / (name + ".html")).read_text(encoding="utf-8")
        return re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", lambda m: self.template(m.group(1)), text)

    def fill(self, match):
        key, filt = match.group(1), match.group(2)
        if key.startswith("@cur:"):
            return ' aria-current="page"' if self.page == key[5:] else ""
        if key.startswith("@"):
            return self.computed(key[1:])
        value = self.get(key)
        if filt == "a":
            return esc(value, True)
        if filt:
            raise BuildError("unknown filter %r" % filt)
        return self.inline(value)

    def render(self, page_id):
        self.page = page_id
        text = self.template("_head") + self.template(page_file(page_id)[:-5]) + self.template("_foot")
        text = self.PLACEHOLDER.sub(self.fill, text)
        if "{{" in text:
            raise BuildError("%s/%s: unresolved placeholder" % (self.lang["code"], page_id))
        return text


def sitemap(languages):
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for page_id, _ in PAGES:
        for lang in languages:
            lines.append("  <url>")
            lines.append("    <loc>%s</loc>" % page_url(lang, page_id))
            for other in languages:
                lines.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (other["hreflang"], page_url(other, page_id)))
            lines.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % page_url(languages[0], page_id))
            lines.append("  </url>")
    for page_id, _ in EN_ONLY:
        lines.append("  <url>")
        lines.append("    <loc>%s</loc>" % page_url(languages[0], page_id))
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def build_all(only=None):
    """Return ({Path: text}, [warnings]) for every output file."""
    languages = load_languages()
    english = load_strings(languages[0]["code"])
    files, warnings = {}, []
    for lang in languages:
        if only and lang["code"] not in only:
            continue
        strings = english if lang is languages[0] else load_strings(lang["code"])
        renderer = Renderer(languages, lang, strings, english)
        for page_id, _ in PAGES + (EN_ONLY if lang is languages[0] else []):
            files[out_path(lang, page_id)] = renderer.render(page_id)
        unused = sorted(set(strings) - renderer.used - ({"common.english_governs"} if lang is languages[0] else set()))
        if unused:
            warnings.append("%s: unused strings: %s" % (lang["code"], ", ".join(unused)))
    files[ROOT / "sitemap.xml"] = sitemap(languages)
    return files, warnings


def main(argv):
    check = "--check" in argv
    only = None
    if "--lang" in argv:
        only = argv[argv.index("--lang") + 1].split(",")
    try:
        files, warnings = build_all(only)
    except BuildError as error:
        print("build: %s" % error, file=sys.stderr)
        return 1
    for warning in warnings:
        print("warning: " + warning, file=sys.stderr)
    stale = []
    for path, text in sorted(files.items()):
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old != text:
            stale.append(path)
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
    rel = lambda p: p.relative_to(ROOT).as_posix()
    if check:
        for path in stale:
            print("out of date: " + rel(path), file=sys.stderr)
        return 1 if stale else 0
    print("built %d files, %d changed" % (len(files), len(stale)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
