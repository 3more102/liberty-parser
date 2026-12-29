import pytest

from liberty_parser import LP


@pytest.mark.parametrize("from_file", [False, True])
def test_pin_lists_exclude_pin_relationship_attributes(tmp_path, from_file):
    text = """
library (mini) {
    cell (X) {
        pin_equal (A, B);
        pin (A) { direction : input; }
        pg_pin (VDD) { pg_type : primary_power; }
        pin_opposite (A, Z);
        pin (B) { direction : input; }
        pin (Z) { direction : output; }
    }
    cell (Y) {
        pin (C) { direction : input; }
        pg_pin (VSS) { pg_type : primary_ground; }
    }
}
"""
    if from_file:
        source = tmp_path / "test.lib"
        source.write_text(text)
        lib = LP(str(source))
    else:
        lib = LP(text)
    assert lib.get_pin_list() == {
        "X": ["A", "VDD", "B", "Z"],
        "Y": ["C", "VSS"],
    }
    assert lib.get_pin_list("X") == ["A", "VDD", "B", "Z"]
    cell = lib.navigate_single("library", "cell:X")
    assert cell.get_pin_list() == ["A", "VDD", "B", "Z"]
    assert cell.navigate_single("pin_equal").get_val() == "A, B"
    assert cell.navigate_single("pin_opposite").get_val() == "A, Z"
