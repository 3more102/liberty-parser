from pathlib import Path
import pytest
from liberty_parser import LP


def fixture(tmp_path, nested):
    file = tmp_path / "source.lib"
    body = ("cell(A) {\n  area : 1;\n }\n "
            "cell(B) {\n  area : 2;\n }\n "
            "cell(C) {\n  area : 3;\n }") if nested else (
            "alpha : 1;\n beta : 2;\n gamma : 3;")
    file.write_text("library(test) {\n " + body + "\n}\n")
    root = LP(str(file))
    return root, root.navigate_single("library")


@pytest.mark.parametrize("nested", [False, True])
def test_reinserted_node_does_not_poison_other_removal(tmp_path, nested):
    root, lib = fixture(tmp_path, nested)
    selectors = ("cell:A","cell:B","cell:C") if nested else ("alpha","beta","gamma")
    a,b,c = [lib.navigate_single(k) for k in selectors]
    a.remove_block()
    lib.add_block(a, insert_ndx=0)
    b.remove_block()
    assert lib.navigate_single(selectors[0]).lib_dict is a.lib_dict
    assert lib.navigate_single(selectors[1]) is None
    assert lib.navigate_single(selectors[2]).lib_dict is c.lib_dict
    output=tmp_path/"result.lib"
    root.write_liberty(str(output))
    actual=LP(str(output)).navigate_single("library")
    assert actual.navigate_single(selectors[0]) is not None
    assert actual.navigate_single(selectors[1]) is None
    assert actual.navigate_single(selectors[2]) is not None


def test_wrapper_identity_and_repeated_detach(tmp_path):
    root,lib=fixture(tmp_path,False)
    a=lib.navigate_single("alpha")
    alias=LP(a)
    alias.remove_block()
    assert lib.navigate_single("alpha") is None
    a.remove_block()  # already detached, no unrelated mutation
    assert lib.navigate_single("beta") is not None
    lib.add_block(a, insert_ndx=0)
    lib.navigate_single("gamma").remove_block()
    assert lib.navigate_single("alpha") is not None
    assert lib.navigate_single("gamma") is None


def test_ordinary_removal_no_persistent_marker(tmp_path):
    root,lib=fixture(tmp_path,False)
    a=lib.navigate_single("alpha")
    a.remove_block()
    assert "to_remove" not in a.lib_dict
    assert lib.navigate_single("alpha") is None
    assert lib.navigate_single("beta") is not None
