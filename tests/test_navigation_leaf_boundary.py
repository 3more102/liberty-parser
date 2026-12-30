import pytest
from liberty_parser import LP

TEXT='''library (demo) {
  area : 9;
  cell (A) {
    area : 1;
    direction : input;
    pin (P) { direction : output; }
  }
  cell (B) {
    area : 2;
    direction : output;
  }
}'''


@pytest.mark.parametrize("method,empty",[("navigate",[]),("navigate_single",None),("navigate_singles",None)])
def test_matched_attribute_cannot_descend_into_siblings(method,empty):
    lib=LP(TEXT)
    assert getattr(lib,method)("library","area","cell")==empty
    assert getattr(lib,method)("library","cell:A","direction","pin")==empty


def test_mixed_block_and_leaf_filter_only_descends_into_block():
    lib=LP(TEXT)
    hits=lib.navigate("library","{RE}^(cell|area)$","area")
    assert [hit.get_val() for hit in hits]==["1","2"]
    hit=lib.navigate_single("library","{RE}^(cell|area)$","area")
    assert hit.get_val()=="1"


def test_regular_hierarchy_and_direct_leaf_relative_lookup_preserved():
    lib=LP(TEXT)
    assert lib.navigate_single("library","cell:A","pin:P","direction").get_val()=="output"
    leaf=lib.navigate_single("library","cell:A","area")
    assert leaf.navigate_single("direction").get_val()=="input"
    assert leaf.navigate_single("pin","direction").get_val()=="output"


def test_failed_leaf_descent_cannot_accidentally_select_node_for_edit(tmp_path):
    source=tmp_path/"original.lib";dest=tmp_path/"after.lib";source.write_text(TEXT)
    lib=LP(str(source))
    bogus=lib.navigate_single("library","area","cell:A","direction")
    if bogus is not None:
        bogus.set_val("changed")
    lib.write_liberty(str(dest))
    assert bogus is None
    assert source.read_bytes()==dest.read_bytes()
