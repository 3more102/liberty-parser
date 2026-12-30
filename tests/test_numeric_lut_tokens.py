"""Liberty numeric LUT setters preserve signed scientific notation slots."""
from pathlib import Path

import pytest

from liberty_parser import LP


@pytest.mark.parametrize("old", [
    "1E+3, -2.5e-02, +.3, 4.",
    "+1.0E+00, 2e-4, -.5, 9.",
    "1, 2, 3, 4",
])
def test_index_slot_replacement(tmp_path: Path, old):
    source = tmp_path / "source.lib"
    dest = tmp_path / "dest.lib"
    text = f'library(test) {{\n  index_1 ("{old}");\n}}\n'
    source.write_text(text)
    lib = LP(str(source))
    cell = lib.navigate_single("library")
    values = ["-0.25", "1e+2", "3.5", "+4"]
    cell.set_vals("index_1", values)
    assert cell.get_vals("index_1") == values
    lib.write_liberty(str(dest))
    expected = 'library(test) {\n  index_1 ("-0.25, 1e+2, 3.5, +4");\n}\n'
    assert dest.read_text() == expected
    assert LP(str(dest)).navigate_single("library").get_vals("index_1") == values


def test_matrix_slot_replacement(tmp_path):
    source = tmp_path / "source.lib"
    dest = tmp_path / "dest.lib"
    source.write_text('library(test) {\n  values ("+1.0E+00, 2e-4", \\\n      "-.5, 9.");\n}\n')
    lib = LP(str(source))
    cell = lib.navigate_single("library")
    matrix = [["-1.2", "+3.5E+2"], ["0", "6e-4"]]
    cell.set_LU_matrix("values", matrix)
    assert cell.get_LU_matrix("values") == matrix
    lib.write_liberty(str(dest))
    assert dest.read_text() == 'library(test) {\n  values ("-1.2, +3.5E+2", \\\n      "0, 6e-4");\n}\n'
    assert LP(str(dest)).navigate_single("library").get_LU_matrix("values") == matrix
