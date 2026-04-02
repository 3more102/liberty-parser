"""Basic usage examples for liberty_parser."""

from liberty_parser import LP, is_block, is_simple_attribute

# --- 1. Parse a Liberty file ---
lib = LP("../tests/sample.lib")

# --- 2. List all cells ---
print(lib.get_cell_list())
# ['INV_X1', 'AND2_X1', 'DFFS_X2']

# --- 3. Get pins for a specific cell ---
print(lib.get_pin_list(cell="INV_X1"))
# ['A', 'ZN']

# --- 4. Get pins for all cells at once ---
all_pins = lib.get_pin_list()
for cell_name, pins in all_pins.items():
    print(f"  {cell_name}: {', '.join(pins)}")

# --- 5. Read a library-level attribute ---
library = lib.navigate_single('library')
print(library.get_val('time_unit'))
# 1ns

# --- 6. Navigate to a specific pin and read its direction ---
zn = lib.navigate_single('library', 'cell:INV_X1', 'pin:ZN', 'direction')
print(zn.get_val())
# output

# --- 7. Edit a value in-place ---
lib.navigate_single('library', 'time_unit').set_val('2ns')
print(lib.navigate_single('library', 'time_unit').get_val())
# 2ns

# --- 8. Write the (possibly edited) library back to disk ---
lib.write_liberty("/tmp/sample_modified.lib")

# --- 9. Re-parse the written file to verify round-trip ---
lib2 = LP("/tmp/sample_modified.lib")
print(lib2.get_cell_list())
# ['INV_X1', 'AND2_X1', 'DFFS_X2']

# --- 10. Navigate using regex filters ---
for template in lib.navigate('library', '{RE}_template$'):
    print(f"Template: {template.get_val()}")
# Template: delay_template_3x3

# --- 11. Parse a Liberty snippet from a string (no file needed) ---
snippet = 'library (mini) { voltage_unit : "1V"; nom_voltage : 1.8; }'
mini = LP(snippet)
print(mini.navigate_single('library', 'nom_voltage').get_val())
# 1.8
