# Contributing

- A rule has one home (`CONTRACT.md`, section 5). Change it there, not in a copy.
- A rule is added after a concrete failure. State the failure as a general pattern in the
  rule; keep the story of who hit it out of the repository. Open an issue first.
- Before a pull request: `python tools/check_portability.py`, `python tools/check_rules.py`,
  `python tools/build_routes.py --check`, `python -m pytest tools/tests`.
- No personal names, local paths, project case histories or unpublished results in rule text.
- Prose and rules stay in English.
