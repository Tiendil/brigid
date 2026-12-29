import pytest

from brigid.api.utils import parse_accept_language


class TestParseAcceptLanguage:

    @pytest.mark.parametrize(
        "header,expected",
        [
            ("", []),
            (" \t ", []),
            ("en", ["en"]),
            ("  zh-Hant-TW , EN-us\t", ["zh-hant-tw", "en-us"]),
            (", en, , ru, ", ["en", "ru"]),
            (";q=0.8, en", ["en"]),
        ],
    )
    def test_language_ranges(self, header: str, expected: list[str]) -> None:
        assert parse_accept_language(header) == expected

    @pytest.mark.parametrize(
        "header,expected",
        [
            ("ru;q=0.2, en, fr;q=0.8", ["en", "fr", "ru"]),
            ("ru;Q=0.1, en;q=0.9", ["en", "ru"]),
            ("ru \t; q=0.1, en;q=0.9", ["en", "ru"]),
            ("*;q=0.001, en;q=1.000", ["en", "*"]),
        ],
    )
    def test_orders_by_descending_quality(self, header: str, expected: list[str]) -> None:
        assert parse_accept_language(header) == expected

    def test_preserves_header_order_for_equal_quality(self) -> None:
        header = "fr;q=0.5, ru, de;q=0.5, en;q=1"
        assert parse_accept_language(header) == ["ru", "en", "fr", "de"]

    @pytest.mark.parametrize(
        "header,expected",
        [
            ("fr, ru; q=0", ["fr"]),
            ("en;q=0, ru;q=0.000", []),
            ("en, *;q=0", ["en"]),
        ],
    )
    def test_excludes_zero_quality_ranges(self, header: str, expected: list[str]) -> None:
        assert parse_accept_language(header) == expected

    @pytest.mark.parametrize(
        "header,expected",
        [
            ("ru-RU, ru;q=0.9, en-US;q=0.8, en;q=0.7;", ["ru-ru", "ru", "en-us", "en"]),
            ("ru;q=0.2;, en;q=0.8", ["en", "ru"]),
            ("en;", ["en"]),
        ],
    )
    def test_ignores_trailing_semicolons(self, header: str, expected: list[str]) -> None:
        assert parse_accept_language(header) == expected

    @pytest.mark.parametrize("quality", ["", "invalid", "-0.1", "1.1", "NaN", "inf"])
    def test_skips_only_the_language_with_invalid_quality(self, quality: str) -> None:
        assert parse_accept_language(f"en;q=0.3, ru;q={quality}, fr") == ["fr", "en"]
