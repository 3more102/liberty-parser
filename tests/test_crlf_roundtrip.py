"""Round-trip existing line terminators rather than platform defaults."""
import pytest

from liberty_parser import LP


@pytest.mark.parametrize(
    "separators",
    [(b"\r\n",), (b"\n", b"\r\n"), (b"\n",)],
)
def test_existing_line_endings_roundtrip(tmp_path, separators):
    lines = [
        b"/* header",
        b" * comment */",
        b"library (demo) {",
        b"\tcell (INV) {",
        b"\t  area : 2.5;",
        b"\t  pin (A) { direction : input; }",
        b"\t}",
        b"}",
        b"",
    ]
    raw = b"".join(
        data + (separators[i % len(separators)] if i < len(lines) - 1 else b"")
        for i, data in enumerate(lines)
    )
    original = tmp_path / "source.lib"
    original.write_bytes(raw)
    lib = LP(str(original))
    assert lib.get_cell_list() == ["INV"]
    assert lib.get_pin_list("INV") == ["A"]
    out = tmp_path / "out.lib"
    lib.write_liberty(str(out))
    assert out.read_bytes() == raw
    lib.navigate_single("library", "cell:INV", "area").set_val("3.5")
    lib.write_liberty(str(out))
    assert out.read_bytes() == raw.replace(b"2.5", b"3.5")
    assert LP(str(out)).navigate_single("library", "cell:INV", "area").get_val() == "3.5"


def test_original_library_fixture_with_crlf(tmp_path):
    from pathlib import Path

    fixture = Path(__file__).with_name("sample.lib")
    raw = fixture.read_bytes().replace(b"\n", b"\r\n")
    original = tmp_path / "sample.lib"
    output = tmp_path / "output.lib"
    original.write_bytes(raw)
    lib = LP(str(original))
    assert set(lib.get_cell_list()) == {"INV_X1", "AND2_X1", "DFFS_X2"}
    lib.write_liberty(str(output))
    assert output.read_bytes() == raw
