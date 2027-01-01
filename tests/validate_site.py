#!/usr/bin/env python3
"""Minimal, dependency-free checks for the static GitHub Pages site."""

from __future__ import annotations

import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
PRIVACY = ROOT / "privacy-policy" / "index.html"
PRIVACY_DE = ROOT / "privacy-policy" / "de" / "index.html"
PRIVACY_ES = ROOT / "privacy-policy" / "es" / "index.html"
PRIVACY_URL = "https://pawelwielga.github.io/panstwa-miasta-website/privacy-policy/"

SCREENSHOTS = (
    "assets/screenshots/1.3.0/poczekalnia.webp",
    "assets/screenshots/1.3.0/odpowiedzi.webp",
    "assets/screenshots/1.3.0/ocenianie.webp",
    "assets/screenshots/1.3.0/podium.webp",
    "assets/screenshots/1.3.0/kategorie.webp",
)

REQUIRED_FILES = (
    "index.html",
    "styles.css",
    "design-tokens.css",
    "design-system.json",
    "script.js",
    "robots.txt",
    "sitemap.xml",
    "privacy-policy/index.html",
    "privacy-policy/de/index.html",
    "privacy-policy/es/index.html",
    "privacy-policy/styles.css",
    "assets/brand/wordmark.webp",
    "assets/brand/icon-48.png",
    "assets/brand/icon-192.png",
    "assets/brand/apple-touch-icon.png",
    "assets/brand/background-left.webp",
    "assets/brand/background-right.webp",
    "assets/fonts/roboto-regular.woff2",
    "assets/fonts/roboto-bold.woff2",
    "assets/fonts/roboto-black.woff2",
    "assets/og-image.png",
    *SCREENSHOTS,
)

REQUIRED_META_NAMES = {"description", "viewport", "twitter:card"}
REQUIRED_META_PROPERTIES = {
    "og:title",
    "og:description",
    "og:url",
    "og:image",
}
GOOGLE_PLAY_URL = "https://play.google.com/store/apps/details?id=app.dihor.panstwamiasta"
PRODUCTION_WEB_CLIENT_URL = "https://pawelwielga.github.io/panstwa-miasta-play/"
CONTACT_EMAIL_LINK = "mailto:panstwamiasta.kontakt@gmail.com"
CONTACT_LINKS = (
    "https://www.youtube.com/@DIHOR-PanstwaMiasta",
    "https://www.facebook.com/profile.php?id=61597629849122",
    "https://www.tiktok.com/@pastwa.miasta0",
    "https://www.instagram.com/panstwa.miasta.dihor/",
    CONTACT_EMAIL_LINK,
)
OBSOLETE_WEB_CLIENT_HOST = "play.panstwamiasta.dihor.pl"
# The page is written for players, so protocol names belong in the privacy policy only.
TECHNICAL_TERMS = ("PeerJS", "WebRTC", "TURN", "LAN", "P2P", "klient WWW")


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.duplicate_ids: set[str] = set()
        self.links: list[str] = []
        self.meta_names: set[str] = set()
        self.meta_properties: set[str] = set()
        self.canonical: str | None = None
        self.has_meta_refresh = False
        self.html_lang: str | None = None
        self.h1_count = 0
        self.images_without_alt: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            if element_id in self.ids:
                self.duplicate_ids.add(element_id)
            self.ids.add(element_id)

        if tag == "html":
            self.html_lang = values.get("lang")
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "a" and values.get("href"):
            self.links.append(values["href"] or "")
        elif tag in {"img", "script", "link"}:
            ref = values.get("src") or values.get("href")
            if ref:
                self.links.append(ref)

        if tag == "img" and "alt" not in values:
            self.images_without_alt.append(values.get("src") or "")

        if tag == "meta":
            name = values.get("name")
            prop = values.get("property")
            equiv = (values.get("http-equiv") or "").lower()
            if name:
                self.meta_names.add(name)
            if prop:
                self.meta_properties.add(prop)
            if equiv == "refresh":
                self.has_meta_refresh = True

        if tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href")


def resolve_local_path(reference: str) -> Path | None:
    parsed = urlparse(reference)
    if parsed.scheme or parsed.netloc or reference.startswith(("mailto:", "tel:")):
        return None

    path = parsed.path
    if not path or path == "/":
        return INDEX

    if path.startswith("/"):
        path = path[1:]

    target = ROOT / path
    if path.endswith("/"):
        target /= "index.html"
    return target


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)


def main() -> int:
    errors: list[str] = []

    for relative in REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            fail(f"Missing required file: {relative}", errors)

    if not INDEX.is_file():
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    html = INDEX.read_text(encoding="utf-8")
    tokens = (ROOT / "design-tokens.css").read_text(encoding="utf-8")
    design_system = json.loads((ROOT / "design-system.json").read_text(encoding="utf-8"))
    parser = SiteParser()
    parser.feed(html)

    if parser.html_lang != "pl":
        fail('The document language must be lang="pl".', errors)
    if parser.h1_count != 1:
        fail(f"Expected exactly one H1, found {parser.h1_count}.", errors)
    if parser.duplicate_ids:
        fail(f"Duplicate IDs: {sorted(parser.duplicate_ids)}", errors)
    if parser.has_meta_refresh:
        fail("The home page must not redirect with meta refresh.", errors)
    if parser.canonical != "https://pawelwielga.github.io/panstwa-miasta-website/":
        fail(f"Unexpected canonical URL: {parser.canonical!r}", errors)

    missing_meta_names = REQUIRED_META_NAMES - parser.meta_names
    missing_meta_properties = REQUIRED_META_PROPERTIES - parser.meta_properties
    if missing_meta_names:
        fail(f"Missing meta names: {sorted(missing_meta_names)}", errors)
    if missing_meta_properties:
        fail(f"Missing Open Graph properties: {sorted(missing_meta_properties)}", errors)

    for reference in parser.links:
        if reference.startswith("#"):
            fragment = reference[1:]
            if fragment and fragment not in parser.ids:
                fail(f"Broken fragment link: {reference}", errors)
            continue

        target = resolve_local_path(reference)
        if target is not None and not target.exists():
            fail(f"Broken local reference: {reference} -> {target.relative_to(ROOT)}", errors)

    if "design-tokens.css" not in parser.links:
        fail("index.html must load the pinned design token stylesheet.", errors)
    if design_system.get("localCopy") != "design-tokens.css":
        fail("design-system.json must identify design-tokens.css as the local copy.", errors)
    if f"@{design_system.get('version')}" not in html:
        fail("The design-system marker in index.html must match design-system.json.", errors)

    design_commit = design_system.get("commit")
    if not isinstance(design_commit, str) or len(design_commit) != 40:
        fail("design-system.json must pin a full 40-character commit SHA.", errors)
    elif design_commit not in tokens:
        fail("design-tokens.css must identify the pinned design-system commit.", errors)

    for variable in (
        "--pm-color-primary",
        "--pm-color-background",
        "--pm-color-text-primary",
        "--pm-radius-standard",
    ):
        if variable not in tokens:
            fail(f"Missing shared token in design-tokens.css: {variable}", errors)

    for screenshot_path in SCREENSHOTS:
        if screenshot_path not in parser.links:
            fail(f"The landing page does not use current screenshot: {screenshot_path}", errors)
    if parser.images_without_alt:
        fail(f"Images without an alt attribute: {parser.images_without_alt}", errors)
    for term in TECHNICAL_TERMS:
        if term in html:
            fail(f"The landing page uses a technical term: {term}", errors)

    for contact_link in CONTACT_LINKS:
        if contact_link not in parser.links:
            fail(f"The landing page is missing a contact link: {contact_link}", errors)

    if GOOGLE_PLAY_URL not in html:
        fail("The landing page must expose the public Google Play URL.", errors)
    if "Pobierz z Google Play" not in html:
        fail("The landing page must clearly offer the Google Play download.", errors)
    if "beta" in html.lower():
        fail("The landing page still contains obsolete beta-release wording.", errors)
    for obsolete_store_text in (
        "Wkrótce w Google Play",
        "Aplikacja nie ma jeszcze publicznej karty Google Play",
        "Aplikacja na Androida pojawi się w Google Play",
    ):
        if obsolete_store_text in html:
            fail(f"Obsolete Google Play availability text remains: {obsolete_store_text}", errors)

    if PRODUCTION_WEB_CLIENT_URL not in html:
        fail("The production browser client URL must be exposed on the landing page.", errors)
    if OBSOLETE_WEB_CLIENT_HOST in html:
        fail("The obsolete browser client host must not be presented on the landing page.", errors)

    policies = (
        (PRIVACY, "pl", PRIVACY_URL, "de/", "styles.css"),
        (PRIVACY_DE, "de", PRIVACY_URL + "de/", "../", "../styles.css"),
        (PRIVACY_ES, "es-MX", PRIVACY_URL + "es/", "../", "../styles.css"),
    )
    for path, lang, canonical, language_link, stylesheet in policies:
        if not path.is_file():
            continue
        policy_html = path.read_text(encoding="utf-8")
        policy = SiteParser()
        policy.feed(policy_html)
        if policy.html_lang != lang or policy.h1_count != 1:
            fail(f"The {lang} privacy policy must declare its language and have one H1.", errors)
        if policy.canonical != canonical or policy.has_meta_refresh:
            fail(f"The {lang} privacy policy must be served directly at {canonical}.", errors)
        for reference in (language_link, stylesheet):
            if reference not in policy.links or not (path.parent / reference).exists():
                fail(f"The {lang} privacy policy is missing a working link to {reference}.", errors)
        if CONTACT_EMAIL_LINK not in policy.links:
            fail(f"The {lang} privacy policy must give the contact e-mail address.", errors)
        for term in ("PeerJS", "WebRTC", "ExpressTURN", "GitHub Pages", "FOREGROUND_SERVICE_CONNECTED_DEVICE"):
            if term not in policy_html:
                fail(f"The {lang} privacy policy must mention {term}.", errors)
        if "FOREGROUND_SERVICE_DATA_SYNC" in policy_html or "1 lipca 2026" in policy_html:
            fail(f"The {lang} privacy policy still contains outdated release information.", errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print(
        f"Validated {len(REQUIRED_FILES)} required files, "
        f"{len(parser.ids)} IDs and {len(parser.links)} references."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
