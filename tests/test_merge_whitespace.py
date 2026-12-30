"""Merge identity must not depend on Liberty token spacing."""
from liberty_parser import LP
import pytest


@pytest.mark.parametrize("left,right", [
    ("area : 1;", "area:2;"),
    ("area\t: 1;", "area : 2;"),
    ("area:1;", "area  :2;"),
])
def test_merge_simple_attribute_spacing(left, right, tmp_path):
    src = tmp_path / "input.lib"
    src.write_text("library(test) {%s}" % left)
    lib = LP(str(src)).navigate_single("library")
    lib.merge_blocks(right)
    target = tmp_path / "output.lib"
    lib.navigate_to_base().write_liberty(str(target))
    parsed = LP(str(target)).navigate_single("library")
    assert [x.get_val() for x in parsed.navigate(r"{RE}^area\s*$")] == ["2"]


@pytest.mark.parametrize("left,right", [
    ("cell (A) { area:1; }", "cell(A){area:2;}"),
    ("cell(A){area:1;}", "cell\t( A ){area : 2;}"),
])
def test_merge_named_block_spacing(left, right, tmp_path):
    src = tmp_path / "input.lib"
    src.write_text("library(test) {%s}" % left)
    lib = LP(str(src)).navigate_single("library")
    lib.merge_blocks(right)
    target = tmp_path / "output.lib"
    lib.navigate_to_base().write_liberty(str(target))
    cells = LP(str(target)).navigate_single("library").navigate(r"{RE}^cell\s*$")
    assert len(cells) == 1
    assert cells[0].get_val() == "A"
    assert [x.get_val() for x in cells[0].navigate(r"{RE}^area\s*$")] == ["2"]


def test_merge_complex_type_spacing(tmp_path):
    src = tmp_path / "input.lib"
    src.write_text('library(test) { values ("1, 2"); }')
    lib = LP(str(src)).navigate_single("library")
    lib.merge_blocks('values("3, 4");')
    target = tmp_path / "output.lib"
    lib.navigate_to_base().write_liberty(str(target))
    parsed = LP(str(target)).navigate_single("library")
    assert [x.get_vals() for x in parsed.navigate("values")] == [["3", "4"]]

def test_distinct_attributes_and_named_groups_stay_distinct(tmp_path):
    src = tmp_path / "input.lib"
    src.write_text("library(test){area :1; leakage_power:3; cell(A) { area:1; } cell(B) {area:4;}}")
    lib=LP(str(src)).navigate_single("library")
    lib.merge_blocks("cell(B){area:2;}")
    target=tmp_path/"output.lib"
    lib.navigate_to_base().write_liberty(str(target))
    parsed=LP(str(target)).navigate_single("library")
    assert parsed.navigate_single("area").get_val()=="1"
    assert parsed.navigate_single("leakage_power").get_val()=="3"
    assert {x.get_val() for x in parsed.navigate("cell")}=={"A","B"}
