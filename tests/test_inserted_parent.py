"""Parent navigation and removal after public insertion APIs."""
import pytest

from liberty_parser import LP


@pytest.mark.parametrize("kind", ["simple", "complex", "text", "file"])
def test_inserted_nodes_have_destination_parent(tmp_path, kind):
    source = tmp_path / "source.lib"
    source.write_text("library(test) {\n  cell(OLD) {\n    area : 1;\n  }\n}\n")
    root = LP(str(source))
    library = root.navigate_single("library")

    if kind == "simple":
        library.add_simple("time_unit", '"1ns"')
        added = library.navigate_single("time_unit")
        assert added.get_val() == "1ns"
        path = ("time_unit",)
    elif kind == "complex":
        library.add_complex("define", "x, cell, float")
        added = library.navigate_single("define")
        assert added.get_val() == "x, cell, float"
        path = ("define",)
    else:
        text = "cell(NEW) {\n  pin(A) {\n    direction : input;\n  }\n}\n"
        if kind == "file":
            extra = tmp_path / "extra.lib"
            extra.write_text(text)
            text = str(extra)
        library.add_blocks(text)
        added = library.navigate_single("cell:NEW")
        leaf = added.navigate_single("pin:A", "direction")
        assert leaf.get_val() == "input"
        assert leaf.navigate_to_base().lib_dict is root.lib_dict
        path = ("cell:NEW",)

    assert added.navigate_to_base().lib_dict is root.lib_dict
    # Remove via the inserted node, not a manually tracked destination index.
    added.remove_block()
    assert library.navigate_single(*path) is None

    out = tmp_path / "out.lib"
    root.write_liberty(str(out))
    parsed = LP(str(out))
    assert parsed.navigate_single("library", *path) is None
    assert parsed.navigate_single("library", "cell:OLD", "area").get_val() == "1"
