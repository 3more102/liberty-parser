"""Lookup-table index maps respect the documented library context."""
from liberty_parser import LP


def fixture():
    return LP("""library (alpha) {
      lu_table_template (delay) {
        variable_1 : input_net_transition;
        variable_2 : total_output_net_capacitance;
      }
      power_lut_template (power) {
        variable_1 : total_output_net_capacitance;
        variable_2 : input_transition_time;
      }
    }
    library (beta) {
      lu_table_template (delay) {
        variable_1 : total_output_net_capacitance;
        variable_2 : input_net_transition;
      }
    }""")


def test_first_library_scope():
    lib = fixture().navigate_single("library:alpha")
    assert lib.map_LU_indexes() == {
        "delay": {"tran": "1", "cap": "2"},
        "power": {"tran": "2", "cap": "1"},
    }


def test_second_library_scope_not_sibling():
    lib = fixture().navigate_single("library:beta")
    assert lib.map_LU_indexes() == {"delay": {"cap": "1", "tran": "2"}}


def test_empty_library():
    lib = LP("library (empty) { technology : cmos; }")
    assert lib.navigate_single("library").map_LU_indexes() == {}


def test_root_mapping_unchanged():
    assert fixture().map_LU_indexes() == {
        "delay": {"cap": "1", "tran": "2"},
        "power": {"tran": "2", "cap": "1"},
    }
