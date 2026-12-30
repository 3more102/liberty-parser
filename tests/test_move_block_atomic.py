import pytest
from liberty_parser import LP
from liberty_parser.parser import to_dct

@pytest.mark.parametrize("target,exc",[(1.0,TypeError),(float("nan"),TypeError),(-10**100,OverflowError)])
def test_failed_move_keeps_elements_and_serialization(tmp_path,target,exc):
    src=tmp_path/'in.lib'
    src.write_text("library (test) {\n  cell (a) {}\n  cell (b) {}\n  cell (c) {}\n}\n")
    root=LP(str(src));lib=root.navigate_single("library")
    elements=lib.lib_dict[to_dct['elements']]
    before=tuple(elements)
    with pytest.raises(exc):
        lib.move_block(0,target)
    assert tuple(elements)==before
    out=tmp_path/'out.lib'
    root.write_liberty(str(out))
    assert LP(str(out)).get_cell_list()==['a','b','c']

@pytest.mark.parametrize("a,b",[(0,2),(2,0),(-1,0),(0,-1),(0,0)])
def test_successful_move_preserves_existing_list_semantics(tmp_path,a,b):
    src=tmp_path/'in.lib'
    src.write_text("library (test) {\n  cell (a) {}\n  cell (b) {}\n  cell (c) {}\n}\n")
    root=LP(str(src)); lib=root.navigate_single("library")
    elements=lib.lib_dict[to_dct['elements']]
    expect=['a','b','c']; item=expect.pop(a);expect.insert(b,item)
    lib.move_block(a,b)
    assert lib.lib_dict[to_dct['elements']] is elements
    out=tmp_path/'out.lib'
    root.write_liberty(str(out))
    assert LP(str(out)).get_cell_list()==expect
