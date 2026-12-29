"""Regression for literal strings passed to the Liberty value editor."""
import pytest

from liberty_parser import LP


@pytest.mark.parametrize("value", [
    r"file\path", r"code\1", r"prefix\nend", r"ab\bcd", r"one\\two",
    "new value", "plain_123",
])
@pytest.mark.parametrize("via_parent", [False, True])
def test_set_val_preserves_literal_backslashes(value, via_parent, tmp_path):
    text = 'library (test) { cell (c) { comment : "old"; } }'
    source = tmp_path / "input.lib"
    source.write_text(text)
    parsed = LP(str(source))
    cell = parsed.navigate_single("library", "cell:c")
    if via_parent:
        cell.set_val("comment", value)
    else:
        cell.navigate_single("comment").set_val(value)
    assert cell.get_val("comment") == value
    out = tmp_path / "output.lib"
    parsed.write_liberty(str(out))
    assert out.read_text() == text.replace("old", value)
    assert LP(str(out)).navigate_single("library", "cell:c").get_val("comment") == value
