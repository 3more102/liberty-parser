import pytest
from liberty_parser import LP


@pytest.mark.parametrize("sep", [" ", "\t", " \t "])
@pytest.mark.parametrize("quoted", [False, True])
def test_horizontal_tabs_in_liberty_navigation(tmp_path, sep, quoted):
    def arg(value):
        if quoted:
            value = '"' + value + '"'
        return sep + value + sep

    content = (
        f"library{sep}({arg('L')}) {{ "
        f"cell{sep}({arg('C')}) {{ "
        f"area{sep}:{arg('1.5')}; "
        f"pin{sep}({arg('A')}) {{ "
        f"direction{sep}:{arg('input')}; "
        f'function{sep}:{sep}"A\tB"{sep}; '
        "} } }"
    )
    path = tmp_path / "input.lib"
    path.write_text(content)
    lib = LP(str(path))
    root = lib.navigate_single("library:L")
    assert root.get_type() == "library"
    assert root.get_val() == "L"
    cell = root.navigate_single("cell:C")
    assert cell.get_type() == "cell"
    assert lib.get_cell_list() == ["C"]
    assert cell.get_val("area") == "1.5"
    assert cell.get_pin_list() == ["A"]
    assert lib.get_pin_list("C") == ["A"]
    pin = cell.navigate_single("pin:A")
    assert pin.get_val("direction") == "input"
    assert pin.get_val("function") == "A\tB"
    assert cell.navigate("{RE}^pin$")[0].get_val() == "A"

    out = tmp_path / "output.lib"
    lib.write_liberty(str(out))
    assert out.read_bytes() == path.read_bytes()
