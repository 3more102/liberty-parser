from liberty_parser import LP
import pytest


def lib(records):
    return LP("library (test) {\n" + "\n".join(
        f"  define({key}, {group}, {kind});" for key, group, kind in records
    ) + "\n}").navigate_single("library")


@pytest.mark.parametrize("quote", ['"', ''])
def test_distinct_first_arguments_same_second(quote):
    group = f"{quote}cell{quote}"
    a = lib([("foo", group, "string"), ("bar", group, "string")])
    a.merge_blocks(lib([("foo", group, "boolean")]))
    assert {p.lib_dict["N"] for p in a.navigate("define")} == {
        f"foo, {group}, boolean", f"bar, {group}, string"}


def test_distinct_first_arguments_not_overwritten():
    a = lib([("foo", '"cell"', "string")])
    a.merge_blocks(lib([("bar", '"cell"', "boolean")]))
    assert {p.lib_dict["N"] for p in a.navigate("define")} == {
        'foo, "cell", string', 'bar, "cell", boolean'}


def test_quoted_first_argument_embedded_comma():
    a = lib([('"a,b"', '"cell"', "string"), ('"c,d"', '"cell"', "string")])
    a.merge_blocks(lib([('"a,b"', '"cell"', "boolean")]))
    assert {p.lib_dict["N"] for p in a.navigate("define")} == {
        '"a,b", "cell", boolean', '"c,d", "cell", string'}
