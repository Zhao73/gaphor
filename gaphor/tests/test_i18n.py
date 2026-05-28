import gettext

import pytest

from gaphor.i18n import _resolve_language, translated_ui_string, translation


@pytest.mark.parametrize(
    ("lang", "expected"),
    [
        ("zh_CN", "zh_Hans"),
        ("zh_CN.UTF-8", "zh_Hans"),
        ("zh_SG", "zh_Hans"),
        ("zh_Hans_CN", "zh_Hans"),
        ("zh_Hans", "zh_Hans"),
        ("zh-Hans-CN", "zh_Hans"),
        ("zh_CN@euro", "zh_Hans"),
        ("zh_TW", "zh_TW"),
        ("en_US.UTF-8", "en_US"),
        ("", ""),
    ],
)
def test_resolve_language(lang, expected):
    assert _resolve_language(lang) == expected


def test_translation_zh_cn_loads_simplified_chinese():
    trans = translation("zh_CN")
    assert isinstance(trans, gettext.GNUTranslations)
    assert trans.gettext("Package") == "包"


@pytest.mark.parametrize("lang", ["C", "zh_CHS"])
def test_translation_unparsed_locale_falls_back_to_english(lang):
    trans = translation(lang)
    assert isinstance(trans, gettext.NullTranslations)
    assert trans.gettext("Package") == "Package"


def test_ui_builder_builds_from_resources():
    ui_xml = translated_ui_string("gaphor.diagram", "propertypages.ui")

    assert "translatable=" not in ui_xml
