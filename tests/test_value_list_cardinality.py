import pytest
from liberty_parser import LP

def sample(tmp_path):
    p=tmp_path/"input.lib"
    p.write_text('library (demo) { lu_table_template (table) { index_1("0.1, 0.2, 0.3"); } }')
    return LP(str(p))

def target(lib):
    return lib.navigate_single("library","lu_table_template","index_1")

@pytest.mark.parametrize("vals", [[], [4], [4,5], [4,5,6,7]])
def test_reject_mismatched_replacement_without_mutation(tmp_path, vals):
    lib=sample(tmp_path); p=tmp_path/"before.lib"; q=tmp_path/"after.lib"
    lib.write_liberty(str(p))
    with pytest.raises(ValueError,match="value list length"):
        target(lib).set_vals(vals)
    lib.write_liberty(str(q))
    assert p.read_bytes()==q.read_bytes()
    assert target(LP(str(q))).get_vals()==["0.1","0.2","0.3"]

def test_equal_length_preserves_spacing_and_roundtrip(tmp_path):
    lib=sample(tmp_path)
    lib.navigate_single("library","lu_table_template").set_vals("index_1",[4,5,6])
    p=tmp_path/"changed.lib";lib.write_liberty(str(p))
    assert target(LP(str(p))).get_vals()==["4","5","6"]
    assert b'index_1("4, 5, 6")' in p.read_bytes()

def test_tuple_and_generator_replacements(tmp_path):
    lib=sample(tmp_path)
    target(lib).set_vals((7,8,9))
    assert target(lib).get_vals()==["7","8","9"]
    target(lib).set_vals(iter([1,2,3]))
    assert target(lib).get_vals()==["1","2","3"]
