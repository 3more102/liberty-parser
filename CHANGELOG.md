# Changelog

All notable changes to this project will be documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] — 2026-04-02

### Added
- Initial release.
- `LP` class — parse Liberty files or text strings into an in-memory dict model.
- `LP.parse_liberty()` — character-by-character parser; handles comments,
  simple attributes, complex attributes, and hierarchical group blocks.
- `LP.write_liberty()` — round-trip write back to file, preserving all
  original whitespace/formatting via the encoded template system.
- `LP.navigate()` / `LP.navigate_single()` / `LP.navigate_singles()` —
  hierarchical navigation with exact-match or ``{RE}regex`` filters.
- `LP.navigate_to_base()` — walk up parent pointers to the file root.
- `LP.get_val()` / `LP.get_vals()` — read simple or complex attribute values.
- `LP.get_LU_matrix()` — parse a lookup-table value string into a 2-D matrix.
- `LP.map_LU_indexes()` — build a transition/load index map from templates.
- `LP.set_val()` / `LP.set_vals()` / `LP.set_LU_matrix()` — in-place editing.
- `LP.add_simple()` / `LP.add_complex()` / `LP.add_block()` / `LP.add_blocks()` — insert new elements.
- `LP.remove_block()` / `LP.move_block()` — structural edits.
- `LP.merge_blocks()` — deep merge of two Liberty blocks.
- `LP.get_cell_list()` / `LP.get_pin_list()` — high-level convenience helpers.
- `is_comment()`, `is_simple_attribute()`, `is_complex_attribute()`, `is_block()` — element type predicates.
- CLI via `liberty-parser` / `python -m liberty_parser`.
- Optional colored output via `termcolor` (graceful fallback if not installed).
- MIT license.
