"""Exercise Liberty text containing slash characters without filesystem access."""

import pytest

from liberty_parser import LP


@pytest.mark.parametrize(
    "source, navigation, expected",
    [
        ('cell(INV) { note : "V/A"; }', ("cell", "note"), "V/A"),
        ('note : "V/A";', ("note",), "V/A"),
        ('library(test) { /* comment */ cell(INV) { note : "x"; } }',
         ("library", "cell", "note"), "x"),
        ('/* heading */\ncell(INV) { note : "dir/file.lib"; }',
         ("cell", "note"), "dir/file.lib"),
    ],
)
def test_inline_slash_text_matches_file(tmp_path, source, navigation, expected):
    path = tmp_path / "sample.lib"
    path.write_text(source)
    assert LP(str(path)).navigate_single(*navigation).get_val() == expected
    assert LP(source).navigate_single(*navigation).get_val() == expected


def test_missing_path_still_raises(tmp_path):
    for path in (tmp_path / "missing.lib", tmp_path / "nested" / "missing"):
        with pytest.raises(FileNotFoundError):
            LP(str(path))


def test_existing_path_with_delimiters_still_reads_file(tmp_path):
    path = tmp_path / "cell(foo) {odd}.lib"
    path.write_text('cell(INV) { note : "V/A"; }')
    assert LP(str(path)).navigate_single("cell", "note").get_val() == "V/A"


def test_comment_only_inline_text_matches_file(tmp_path):
    from liberty_parser import is_comment

    text = "/* a comment with dir/file and V/A */"
    path = tmp_path / "comment.lib"
    path.write_text(text)
    for lib in (LP(str(path)), LP(text)):
        assert is_comment(lib.lib_dict["E"][0])


def test_missing_nested_path_with_parentheses(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for path in (tmp_path / "cell(foo)" / "missing.lib", "cell(foo)/missing.lib"):
        with pytest.raises(FileNotFoundError):
            LP(str(path))
