import pytest

from liberty_parser import LP


@pytest.mark.parametrize("name", [
    "CELL",
    "CELL(A)",
    "CELL)A(",
    "CELL(A(B))",
    "CELL (A; B) {C}",
    r'CELL\"(A)',
    r'CELL\\(A)',
])
def test_quoted_group_arguments_roundtrip(tmp_path, name):
    # The ')' terminating a group argument is not one within a quoted name.
    src = tmp_path / "input.lib"
    out = tmp_path / "output.lib"
    text = f'library (demo) {{\n  cell ("{name}") {{ area : 1; }}\n}}\n'
    src.write_text(text)
    lib = LP(str(src))
    cell = lib.navigate_single("library", "cell")
    assert cell.get_val() == name
    assert cell.get_val("area") == "1"
    lib.write_liberty(str(out))
    assert out.read_bytes() == src.read_bytes()


@pytest.mark.parametrize("arg", ["plain", "A(B)", "A)B(", "A)B;C"])
def test_quoted_complex_argument_roundtrip(tmp_path, arg):
    src = tmp_path / "input.lib"
    out = tmp_path / "output.lib"
    text = f'library(demo) {{ complex_attribute("{arg}", "next"); area: 1; }}\n'
    src.write_text(text)
    lib = LP(str(src))
    attr = lib.navigate_single("library", "complex_attribute")
    assert attr.lib_dict["N"] == f'"{arg}", "next"'
    assert lib.get_val("library") == "demo"
    assert lib.navigate_single("library").get_val("area") == "1"
    lib.write_liberty(str(out))
    assert out.read_bytes() == src.read_bytes()
