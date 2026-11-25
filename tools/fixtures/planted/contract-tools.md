# Planted CONTRACT §4 block for check_portability.py --self-test (contract tool names)

The self-test runs the CONTRACT §4 tool-name scan on this file instead of CONTRACT.md. Each
paragraph names a folder, then the files that must exist there; "(planned ...)" exempts a name.

## 4. Tools and their names

`scripts/`: `calib_measure.py`, `verify_quotes.py`,
`no_such_script.py`. <!-- expect: missing_tool -->

`deep-research/workflows/`: `tech-inspiration.js`, `README.md`; procedure in
`deep-research/units/tech-inspiration-setup.md` and `tech-inspiration-streams.md`. <!-- expect: none -->

Kit tools (`tools/`): `check_portability.py`, `release.py`, `fresh_project_test.py` (planned, gate G7),
`fixtures/`, `no_such_tool.py`. <!-- expect: missing_tool -->

## 5. Not scanned

`tools/`: `nothing_here.py` <!-- expect: none -->
