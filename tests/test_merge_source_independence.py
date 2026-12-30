from liberty_parser import LP
import pytest


def library(tmp_path, name, body):
    p = tmp_path / f"{name}.lib"
    p.write_text(f"library ({name}) {{\n{body}\n}}\n")
    root = LP(str(p))
    return root, root.navigate_single("library")


def serialize(root, tmp_path, name):
    p = tmp_path / name
    root.write_liberty(str(p))
    return p.read_text()


@pytest.mark.parametrize("nested", [False, True])
def test_merge_named_insert_leaves_source_independent(tmp_path, nested):
    new = 'cell (new) {\n area : 2;\n pin (A) {\n direction : input;\n }\n }'
    base, dst = library(tmp_path, "dst", 'cell (old) {\n area : 1;\n }')
    src_root, src = library(tmp_path, "src", new)
    before = serialize(src_root, tmp_path, "before.lib")
    dst.merge_blocks(src)
    cell = dst.navigate_single("cell:new")
    assert cell.navigate_to_base().lib_dict is base.lib_dict
    node = cell.navigate_single("pin:A", "direction") if nested else cell.navigate_single("area")
    assert node.navigate_to_base().lib_dict is base.lib_dict
    node.set_val("changed")
    assert serialize(src_root, tmp_path, "after.lib") == before


def test_merge_unnamed_replacement_clones_descendants(tmp_path):
    def timing(value):
        return f'cell (A) {{\n timing () {{\n related_pin : "B";\n values ("{value}");\n }}\n }}'
    base, dst = library(tmp_path, "dst", timing("1, 2"))
    src_root, src = library(tmp_path, "src", timing("3, 4"))
    before = serialize(src_root, tmp_path, "before.lib")
    dst.merge_blocks(src)
    timing_node = dst.navigate_single("cell:A", "timing")
    assert timing_node.navigate_to_base().lib_dict is base.lib_dict
    values = timing_node.navigate_single("values")
    assert values.get_vals() == ["3", "4"]
    assert values.navigate_to_base().lib_dict is base.lib_dict
    values.set_vals([9, 8])
    assert serialize(src_root, tmp_path, "after.lib") == before


def test_merge_simple_and_complex_insert_not_aliased(tmp_path):
    base, dst = library(tmp_path, "dst", 'existing : 1;')
    src_root, src = library(tmp_path, "src", 'new_attr : 2;\n voltage_map(VDD, 1.0);')
    before = serialize(src_root, tmp_path, "before.lib")
    dst.merge_blocks(src)
    for name in ("new_attr", "voltage_map"):
        el = dst.navigate_single(name)
        assert el.navigate_to_base().lib_dict is base.lib_dict
        el.remove_block()
    assert serialize(src_root, tmp_path, "after.lib") == before
