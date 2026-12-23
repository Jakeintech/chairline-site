#!/usr/bin/env python3
"""Check the built site. Python 3 standard library only.

    python3 tools/check.py                 run every check
    python3 tools/check.py --accept-english  make the current English pages the new baseline (after an intended English edit)

Checks:
  1. the committed pages are exactly what tools/build.py makes (sitemap included)
  2. every page exists for every language, and nothing else sits in a language directory
  3. every string table has exactly the keys of en.json, no empty values, the same inline markup as the English
  4. every page is well formed (html.parser, balanced tags), has the right <html lang>, title, description,
     canonical, og:locale, hreflang for every language plus x-default, and a language switcher
  5. every internal link, image, stylesheet and anchor resolves; every hreflang target and sitemap URL exists
  6. nothing loads from another company: no external stylesheet, script, image, font, frame or @import,
     and no script src at all
  7. translated legal pages carry the "English governs" line
  8. the English pages equal tools/baseline-en/ apart from the additions i18n makes (hreflang, og:locale, switcher)
     (the English-only guides get checks 4 to 6 as far as they apply, plus one h1 and JSON-LD that parses)
  9. site rules: no price anywhere, the illustration disclaimer on every page, no tool attribution in any file
"""
from __future__ import annotations

import difflib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

ROOT = build.ROOT
SITE = build.SITE
BASELINE = ROOT / "tools" / "baseline-en"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
LOADERS = {("link", "href"): {"stylesheet", "icon", "apple-touch-icon", "preload", "prefetch", "modulepreload", "manifest"},
           ("img", "src"): None, ("script", "src"): None, ("source", "src"): None, ("iframe", "src"): None,
           ("video", "src"): None, ("audio", "src"): None, ("video", "poster"): None, ("embed", "src"): None,
           ("object", "data"): None}
failures = []


def fail(message):
    failures.append(message)


def rel(path):
    return Path(path).relative_to(ROOT).as_posix()


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors = [], []
        self.tags = []          # (tag, attrs dict) in document order
        self.ids = set()
        self.title = ""
        self._in_title = False
        self.lang = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if "id" in attrs:
            if attrs["id"] in self.ids:
                self.errors.append("duplicate id %r" % attrs["id"])
            self.ids.add(attrs["id"])
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "title":
            self._in_title = True
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append("unexpected </%s> (open: %s)" % (tag, "/".join(self.stack[-3:])))
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
            return
        self.stack.pop()
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data

    def close(self):
        super().close()
        if self.stack:
            self.errors.append("unclosed tags: %s" % "/".join(self.stack))

    def meta(self, key, value):
        for tag, attrs in self.tags:
            if tag == "meta" and attrs.get(key) == value:
                return attrs.get("content")
        return None

    def links(self, rel_value):
        return [attrs for tag, attrs in self.tags if tag == "link" and rel_value in (attrs.get("rel") or "").split()]


def parse(path):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    page.close()
    return page


def url_to_path(url):
    """Map a site URL to the file that serves it, or None."""
    if not url.startswith(SITE):
        return None
    tail = url[len(SITE):]
    path = ROOT / tail
    if tail == "" or tail.endswith("/"):
        path = path / "index.html"
    return path


def resolve(from_path, href):
    """Resolve a relative href found in from_path to (file path, fragment)."""
    parsed = urlparse(href)
    target = unquote(parsed.path)
    if not target:
        return from_path, parsed.fragment
    base = from_path.parent
    path = (base / target).resolve() if not target.startswith("/") else (ROOT / target.lstrip("/")).resolve()
    if target.endswith("/") or path.is_dir():
        path = path / "index.html"
    return path, parsed.fragment


# ---------------------------------------------------------------------------------------------- checks

def check_sync():
    files, warnings = build.build_all()
    for warning in warnings:
        fail("build warning: " + warning)
    for path, text in files.items():
        if not path.exists():
            fail("missing file: " + rel(path))
        elif path.read_text(encoding="utf-8") != text:
            fail("out of date, run tools/build.py: " + rel(path))
    return files


def check_layout(languages):
    expected = {build.out_path(lang, page_id) for lang in languages for page_id, _ in build.PAGES}
    for lang in languages:
        if not lang["dir"]:
            continue
        for path in (ROOT / lang["dir"]).glob("**/*"):
            if path.is_file() and path not in expected:
                fail("unexpected file in a language directory: " + rel(path))
    for path in expected:
        if not path.exists():
            fail("missing page: " + rel(path))


TOKEN = re.compile(r"\[\[(.+?)\]\]|\*\*")


def tokens(text):
    out = []
    for match in TOKEN.finditer(text):
        if match.group(1) is None:
            out.append("**")
        else:
            target = match.group(1).partition("|")[0]
            out.append("[[" + target + "]]")
    return sorted(out)


def check_tables(languages):
    english = build.load_strings(languages[0]["code"])
    for lang in languages[1:]:
        strings = build.load_strings(lang["code"])
        for key in english:
            if key not in strings:
                fail("%s: missing string %s" % (lang["code"], key))
        for key in strings:
            if key not in english:
                fail("%s: extra string %s" % (lang["code"], key))
        for key, value in strings.items():
            if key not in english:
                continue
            if not value.strip():
                fail("%s: empty string %s" % (lang["code"], key))
            if "{{" in value or "<" in value:
                fail("%s: %s contains template or HTML syntax" % (lang["code"], key))
            if tokens(value) != tokens(english[key]):
                fail("%s: %s has different inline markup from English" % (lang["code"], key))


def check_pages(languages):
    pages = {}
    for lang in languages:
        for page_id, _ in build.PAGES:
            path = build.out_path(lang, page_id)
            if not path.exists():
                continue
            page = parse(path)
            pages[path] = (lang, page_id, page)
            name = rel(path)
            for error in page.errors:
                fail("%s: not well formed: %s" % (name, error))
            if page.lang != lang["hreflang"]:
                fail("%s: <html lang> is %r, expected %r" % (name, page.lang, lang["hreflang"]))
            if not page.title.strip():
                fail(name + ": empty <title>")
            if not (page.meta("name", "description") or "").strip():
                fail(name + ": no meta description")
            canon = [a.get("href") for a in page.links("canonical")]
            if canon != [build.page_url(lang, page_id)]:
                fail("%s: canonical is %r, expected %r" % (name, canon, build.page_url(lang, page_id)))
            if page.meta("property", "og:locale") != lang["og_locale"]:
                fail(name + ": og:locale is wrong")
            if page.meta("property", "og:url") != build.page_url(lang, page_id):
                fail(name + ": og:url is wrong")
            alts = {a.get("hreflang"): a.get("href") for a in page.links("alternate")}
            want = {other["hreflang"]: build.page_url(other, page_id) for other in languages}
            want["x-default"] = build.page_url(languages[0], page_id)
            if alts != want:
                fail("%s: hreflang set is wrong" % name)
            for hreflang, href in alts.items():
                target = url_to_path(href)
                if target is None or not target.exists():
                    fail("%s: hreflang %s target does not exist: %s" % (name, hreflang, href))
            switcher = [a for tag, a in page.tags if tag == "a" and a.get("hreflang") and a.get("lang")]
            if len([a for a in switcher if "aria-current" in a]) != 1:
                fail(name + ": language switcher has no single current language")
            if page_id in build.LEGAL and lang["dir"]:
                if 'class="legal-note"' not in path.read_text(encoding="utf-8"):
                    fail(name + ": translated legal page without the 'English governs' line")
    return pages


def check_english_only(english):
    """The guides: well formed, one h1, and FAQ data that parses. Links, loads and prices are checked with the rest."""
    pages = {}
    for page_id, _ in build.EN_ONLY:
        path = build.out_path(english, page_id)
        if not path.exists():
            continue
        page = parse(path)
        pages[path] = (english, page_id, page)
        for error in page.errors:
            fail("%s: not well formed: %s" % (rel(path), error))
        if sum(tag == "h1" for tag, _ in page.tags) != 1:
            fail(rel(path) + ": needs exactly one h1")
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', path.read_text(encoding="utf-8"), re.S):
            try:
                json.loads(block)
            except ValueError as error:
                fail("%s: JSON-LD does not parse: %s" % (rel(path), error))
    return pages


def check_links(pages):
    docs = {}
    for path, (_, _, page) in pages.items():
        docs[path.resolve()] = page
    for path, (_, _, page) in pages.items():
        name = rel(path)
        for tag, attrs in page.tags:
            for attr in ("href", "src", "data", "poster"):
                value = attrs.get(attr)
                if value is None:
                    continue
                if tag == "link" and attr == "href" and (attrs.get("rel") or "") in ("canonical", "alternate"):
                    continue
                if re.match(r"^(https?:|mailto:|tel:)", value):
                    if value.startswith("http://"):
                        fail("%s: insecure link %s" % (name, value))
                    continue
                if value.startswith("//") or value.startswith("data:"):
                    fail("%s: unexpected URL form %s" % (name, value))
                    continue
                target, fragment = resolve(path, value)
                if not target.exists():
                    fail("%s: broken link %s" % (name, value))
                    continue
                if fragment:
                    other = docs.get(target.resolve())
                    ids = other.ids if other else None
                    if ids is not None and fragment not in ids:
                        fail("%s: no anchor #%s in %s" % (name, fragment, rel(target)))
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for url in re.findall(r"<loc>(.*?)</loc>|href=\"(.*?)\"", sitemap):
        url = url[0] or url[1]
        target = url_to_path(url)
        if target is None or not target.exists():
            fail("sitemap.xml: URL does not exist: " + url)


def check_no_external_loads(pages):
    for path, (_, _, page) in pages.items():
        name = rel(path)
        for tag, attrs in page.tags:
            if tag == "script" and "src" in attrs:
                fail("%s: loads a script" % name)
            for (t, attr), rels in LOADERS.items():
                if tag != t or attr not in attrs:
                    continue
                if rels is not None and not (set((attrs.get("rel") or "").split()) & rels):
                    continue
                if re.match(r"^(https?:)?//", attrs[attr]):
                    fail("%s: <%s> loads %s from outside" % (name, tag, attrs[attr]))
            if "style" in attrs and re.search(r"url\(\s*['\"]?(https?:)?//", attrs["style"]):
                fail(name + ": inline style loads from outside")
    css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
    if re.search(r"@import|@font-face|url\(\s*['\"]?(https?:)?//", css):
        fail("assets/site.css: @import, @font-face or an external url()")
    svg = (ROOT / "assets" / "mountain.svg").read_text(encoding="utf-8")
    for match in re.findall(r"(?:href|src)=\"(https?://[^\"]+)\"", svg):
        fail("assets/mountain.svg: loads %s" % match)


# English baseline: what the pages were before i18n added its own lines.
STRIP = [
    (re.compile(r'<link rel="alternate"[^\n]*\n'), ""),
    (re.compile(r'<meta property="og:locale[^\n]*\n'), ""),
    (re.compile(r'  <nav class="lang".*?</nav>\n', re.S), ""),
    (re.compile(r'\n  "inLanguage": "en",'), ""),
]


def english_core(text):
    for pattern, repl in STRIP:
        text = pattern.sub(repl, text)
    return text


def check_english(accept):
    for page_id, name in build.PAGES:
        current = english_core((ROOT / name).read_text(encoding="utf-8"))
        baseline = BASELINE / name
        if accept:
            BASELINE.mkdir(exist_ok=True)
            baseline.write_text(current, encoding="utf-8")
            continue
        if not baseline.exists():
            fail("no English baseline for " + name)
            continue
        old = baseline.read_text(encoding="utf-8")
        if old != current:
            diff = "".join(list(difflib.unified_diff(old.splitlines(True), current.splitlines(True), "baseline/" + name, name, n=0))[:12])
            fail("English page changed since the baseline (python3 tools/check.py --accept-english if intended): %s\n%s" % (name, diff))


def check_rules(pages):
    price = re.compile(r"[$€£¥]\s?\d|\d\s?[$€£¥]|\bUSD\b|\bEUR\b|\b\d+[.,]\d{2}\s?(?:dollars?|euros?)\b|\b2[.,]99\b", re.I)
    for path, (lang, page_id, page) in pages.items():
        text = path.read_text(encoding="utf-8")
        visible = re.sub(r"<script.*?</script>|<style.*?</style>", "", text, flags=re.S)
        match = price.search(visible)
        if match:
            fail("%s: a price appears (%r); the site shows no price" % (rel(path), match.group(0)))
        strings = build.load_strings(lang["code"])
        if "<p>" + build.esc(strings["site.footer"]) + "</p>" not in text:
            fail(rel(path) + ": the footer disclaimer is missing")
    banned = re.compile(r"Claude|Anthropic|Co-Authored|generated (?:with|by) (?:an? )?AI", re.I)
    skip = {ROOT / "tools" / "check.py"}
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path in skip:
            continue
        if path.suffix.lower() not in {".html", ".css", ".json", ".md", ".py", ".xml", ".txt", ".svg"}:
            continue
        if banned.search(path.read_text(encoding="utf-8", errors="ignore")):
            fail(rel(path) + ": contains a tool attribution")


def main(argv):
    languages = build.load_languages()
    accept = "--accept-english" in argv
    try:
        check_sync()
    except build.BuildError as error:
        fail("build: %s" % error)
        files = {}
    check_layout(languages)
    check_tables(languages)
    pages = check_pages(languages)
    english_only = check_english_only(languages[0])
    check_links({**pages, **english_only})
    check_no_external_loads({**pages, **english_only})
    check_english(accept)
    check_rules({**pages, **english_only})
    if failures:
        for message in failures:
            print("FAIL " + message)
        print("%d problem(s)" % len(failures))
        return 1
    if accept:
        print("English baseline updated")
    print("ok: %d languages, %d pages, all checks passed" % (len(languages), len(pages)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
