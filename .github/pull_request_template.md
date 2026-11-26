## What this changes

<!-- One or two sentences. Link the issue if there is one. -->

## Checks

- [ ] `python -m pytest tools/tests -q` passes
- [ ] `python tools/check_portability.py`, `python tools/check_rules.py` and `python tools/build_routes.py --check` are clean
- [ ] A change under `research-sop/` bumps `version` in `research-sop/.claude-plugin/plugin.json` and adds a `CHANGELOG.md` entry (`python tools/check_version.py`)
- [ ] No personal data, unpublished work or other people's posts in the diff
- [ ] A new rule states where its home is (`CONTRACT.md` section 5) and is not restated elsewhere
