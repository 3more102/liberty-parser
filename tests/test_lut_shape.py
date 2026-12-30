import pytest

from liberty_parser import LP


def make_table():
    return LP('cell_rise(t) { values("1, 2, 3", "4, 5, 6"); }').navigate_single("cell_rise")


@pytest.mark.parametrize("matrix", [
    [[1, 2, 3, 4, 5, 6]],
    [[1, 2], [3, 4], [5, 6]],
    [[1, 2, 3, 4], [5, 6]],
    [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
    [[1, 2, 3], [4, 5]],
    [],
])
def test_reject_shape_change_without_mutation(matrix):
    table = make_table()
    node = table.navigate_single("values")
    before = node.get_val()
    with pytest.raises(ValueError, match="shape"):
        table.set_LU_matrix("values", matrix)
    assert node.get_val() == before
    assert node.get_LU_matrix() == [["1", "2", "3"], ["4", "5", "6"]]


@pytest.mark.parametrize("use_nav", [False, True])
def test_preserve_valid_shape_with_iterators(use_nav):
    table = make_table()
    node = table.navigate_single("values")
    matrix = (iter(row) for row in [[7, 8, 9], [10, 11, 12]])
    if use_nav:
        table.set_LU_matrix("values", matrix)
    else:
        node.set_LU_matrix(matrix)
    assert node.get_LU_matrix() == [["7", "8", "9"], ["10", "11", "12"]]
