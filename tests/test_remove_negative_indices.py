import pytest

from liberty_parser import LP


@pytest.mark.parametrize("count", [1, 2, 4])
def test_remove_negative_index_matches_positive(tmp_path, count):
    src = tmp_path / "input.lib"
    src.write_text("library (demo) {\n" + "".join(
        f"  cell (C{i}) {{ area : {i}; }}\n" for i in range(count)
    ) + "}\n")
    for positive in range(count):
        negative = positive - count
        outputs = []
        for index in (negative, positive):
            out = tmp_path / f"{index}.lib"
            parsed = LP(str(src))
            parsed.navigate_single("library").remove_block(index)
            parsed.write_liberty(str(out))
            assert LP(str(out)).get_cell_list() == [
                f"C{i}" for i in range(count) if i != positive
            ]
            outputs.append(out.read_bytes())
        assert outputs[0] == outputs[1]


@pytest.mark.parametrize("index", [-4, -99, 3, 99])
def test_invalid_remove_preserves_document(tmp_path, index):
    src = tmp_path / "input.lib"
    src.write_text("library (demo) {\n  cell(A) {}\n  cell(B) {}\n  cell(C) {}\n}\n")
    parsed = LP(str(src))
    with pytest.raises(IndexError):
        parsed.navigate_single("library").remove_block(index)
    assert parsed.get_cell_list() == ["A", "B", "C"]
    out = tmp_path / "output.lib"
    parsed.write_liberty(str(out))
    assert out.read_bytes() == src.read_bytes()
