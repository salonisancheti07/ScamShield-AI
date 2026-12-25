import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.adversarial_tests import (
    changed_capitalization,
    misspell,
    unusual_spacing,
    unicode_lookalike,
    zero_width,
)


def test_unicode_lookalike_changes_meaning_preserving_text():
    result = unicode_lookalike("claim reward")
    assert result != "claim reward"


def test_unusual_spacing_is_preserved_as_text():
    result = unusual_spacing("claim reward immediately")
    assert " " in result
    assert result.startswith("cl")


def test_zero_width_character_inserted():
    assert "\u200b" in zero_width("claim reward")


def test_changed_capitalization():
    assert changed_capitalization("claim reward") == "CLAIM REWARD"


def test_misspelling_preserves_message_intent():
    assert misspell("verify payment in account") == "verfy paymnt in acount"
