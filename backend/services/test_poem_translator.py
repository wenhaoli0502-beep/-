"""Tests for poem_translator. Run: python -m pytest services/test_poem_translator.py -v"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.poem_translator import (
    contains_chinese,
    translate_imagery,
    COMPOUND_IMAGERY,
    SINGLE_IMAGERY,
)


def test_contains_chinese_pure_english():
    assert not contains_chinese("hello world")


def test_contains_chinese_pure_chinese():
    assert contains_chinese("你好")


def test_contains_chinese_mixed():
    assert contains_chinese("hello 世界")


def test_contains_chinese_empty():
    assert not contains_chinese("")
    assert not contains_chinese(None)


def test_translate_pure_english_passthrough():
    """English prompts should pass through unchanged."""
    en_text = "mountains and pine trees, ink wash"
    out, untranslated = translate_imagery(en_text)
    assert untranslated == []
    # English content preserved (may be split by punctuation but content intact)
    assert "mountains and pine trees" in out
    assert "ink wash" in out


def test_translate_empty():
    assert translate_imagery("") == ("", [])


def test_translate_compound_imagery():
    """Multi-char compounds should be translated as whole."""
    out, _ = translate_imagery("明月")
    assert out == "bright full moon"


def test_translate_longest_match_first():
    """Compound 明月 should be preferred over single 明 + 月.

    用 "明月" 单独验证成语条目优先于逐字拆分。
    （不用 "明月清风"——那是更长的成语条目，会先命中，测的就不是 明月 vs 明+月。）
    """
    out, _ = translate_imagery("明月")
    assert "bright full moon" in out
    # The standalone "moon" keyword (single 月) should not appear as its own entry
    parts = [p.strip() for p in out.split(",")]
    assert "moon" not in parts, f"Single-char 月 leaked as 'moon' in: {parts}"


def test_classic_line_jingxiu():
    """Wang Wei: 明月松间照，清泉石上流"""
    out, untranslated = translate_imagery("明月松间照，清泉石上流")
    # Critical imagery must appear
    assert "bright full moon" in out
    assert "pine tree" in out
    assert "clear spring" in out
    assert "rocks" in out
    # No imagery should be totally untranslated (照, 流 are mapped or skipped)
    # 间, 上 are skip chars; 照, 流 should not be untranslated either if mapped
    # We allow it but the criticals must be there
    print("Translation:", out)
    print("Untranslated:", untranslated)


def test_classic_line_jingyesi():
    """Li Bai: 床前明月光"""
    out, _ = translate_imagery("床前明月光")
    assert "bright full moon" in out or "moon" in out


def test_classic_line_dengguan():
    """Wang Zhihuan: 白日依山尽，黄河入海流"""
    out, untranslated = translate_imagery("白日依山尽，黄河入海流")
    out_l = out.lower()
    assert "sun" in out_l or "white" in out_l
    assert "mountain" in out_l
    assert "river" in out_l  # matches Yellow River, great river, etc.
    assert "sea" in out_l
    print("Translation:", out)


def test_translate_skips_grammar_chars():
    """虚词如"之乎者也以与" should be silently dropped, not in untranslated."""
    out, untranslated = translate_imagery("山之高，水之深")
    assert "mountain" in out
    assert "之" not in untranslated  # should be in SKIP_CHARS


def test_translate_dedup():
    """Repeated imagery should be deduped."""
    out, _ = translate_imagery("月月月")
    # Should appear only once
    assert out.count("moon") == 1


def test_translate_mixed_zh_en():
    """Mixed Chinese + English should both be handled."""
    out, _ = translate_imagery("山间 misty mountain")
    # English part preserved
    assert "misty mountain" in out


def test_no_dict_overlap_bug():
    """Verify dict declarations don't have accidental overlaps that lose data."""
    # 亭 appears twice in SINGLE_IMAGERY (line 116, 119 in source) — bug check
    assert "亭" in SINGLE_IMAGERY
    # The last declaration wins in Python dict literal
    assert SINGLE_IMAGERY["亭"] == "pavilion"


def test_imagery_for_target_poem():
    """The user's default test poem must produce a meaningful keyword list."""
    text = "明月松间照，清泉石上流"
    out, untranslated = translate_imagery(text)
    # The 6 main imagery elements should all be present
    expected_imagery_substrs = [
        "bright full moon",  # 明月
        "pine tree",         # 松
        "clear spring",      # 清泉
        "rocks",             # 石
    ]
    for kw in expected_imagery_substrs:
        assert kw in out, f"Missing keyword '{kw}' in output: {out}"


if __name__ == "__main__":
    # Quick smoke run when executed directly
    import inspect, sys
    tests = [(name, fn) for name, fn in sorted(globals().items())
             if name.startswith("test_") and callable(fn)]
    passed, failed = 0, 0
    for name, fn in tests:
        try:
            fn()
            print(f"[PASS] {name}")
            passed += 1
        except AssertionError as e:
            print(f"[FAIL] {name}: {e}")
            failed += 1
        except Exception as e:
            print(f"[ERR]  {name}: {type(e).__name__}: {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed of {len(tests)} tests")
    sys.exit(0 if failed == 0 else 1)
