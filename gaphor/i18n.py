"""Internationalization (i18n) support for Gaphor.

Translate text into your native language using the gettext() function.
"""

from __future__ import annotations

import functools
import gettext as _gettext
import importlib.resources
import locale
import logging
import os
import sys

import defusedxml.ElementTree as etree
from babel import Locale
from babel.core import UnknownLocaleError

log = logging.getLogger(__name__)

localedir = importlib.resources.files("gaphor") / "locale"


def _get_os_language() -> str:
    """Get the default language in Windows or macOS.

    Inspired by https://github.com/nicotine-plus/nicotine-plus
    locale.getlocale() fails to get the correct language if the region
    is set different from the language.
    """
    if sys.platform == "darwin":
        from Cocoa import NSUserDefaults

        defaults = NSUserDefaults.standardUserDefaults()
        langs = defaults.objectForKey_("AppleLanguages")
        if language := langs.objectAtIndex_(0):
            assert isinstance(language, str)
            return language.replace("-", "_")
    elif sys.platform == "win32":
        import ctypes

        windll = ctypes.windll.kernel32
        if language := locale.windows_locale.get(windll.GetUserDefaultUILanguage()):
            return language
    return ""


def _catalog_name(loc: Locale) -> str:
    """Map a parsed Babel locale to a gettext catalog directory name."""
    if loc.language == "zh" and loc.script == "Hans":
        return "zh_Hans"
    if loc.territory:
        return f"{loc.language}_{loc.territory}"
    if loc.script:
        return f"{loc.language}_{loc.script}"
    return str(loc.language)


def _resolve_language(lang: str) -> str:
    """Map a locale string to a gettext catalog name, with a POSIX fallback."""
    if not lang:
        return ""
    tag = lang.replace("-", "_")
    try:
        return _catalog_name(Locale.parse(tag))
    except (UnknownLocaleError, ValueError):
        return tag.partition("@")[0].partition(".")[0]


@functools.lru_cache(maxsize=2)
def translation(lang: str) -> _gettext.GNUTranslations | _gettext.NullTranslations:
    """Load translations for *lang*, falling back to English when missing."""
    lang = _resolve_language(lang)
    try:
        return _gettext.translation(
            "gaphor", localedir=str(localedir), languages=[lang, "C"]
        )
    except FileNotFoundError as e:
        if lang.lower() not in ("c", "c.utf-8", "en_us", "en_us.utf-8"):
            log.warning(f"No translations were found for language {lang}: {e}")
    return _gettext.NullTranslations()


def force_english_locale():
    """Force English locale, instead of OS language."""
    global gettext
    gettext = translation("en_US.UTF-8").gettext


gettext = translation(os.getenv("LANG") or _get_os_language()).gettext


def i18nize(message):
    """Pick up text for internationalization without actually translating it, like gettext() does."""
    return message


@functools.cache
def translated_ui_string(package: str, ui_filename: str) -> str:
    """Return UI XML from *package* with translatable strings passed through gettext."""
    with (importlib.resources.files(package) / ui_filename).open(
        encoding="utf-8"
    ) as ui_file:
        ui_xml = etree.parse(ui_file)
    for node in ui_xml.findall(".//*[@translatable='yes']"):
        node.text = gettext(node.text) if node.text else ""
        del node.attrib["translatable"]
    return etree.tostring(ui_xml.getroot(), encoding="unicode", method="xml")  # type: ignore[no-any-return]
