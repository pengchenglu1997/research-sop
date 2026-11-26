# Security

Report a problem privately through this repository's "Report a vulnerability" page (Security tab). If that page is not
available, open an issue that says only that you have a security report, with no details.

What this plugin can touch:

- Skills run inside your Claude Code session with that session's permissions. They read project files, run the
  scripts in `research-sop/scripts/`, and may search the web.
- A SessionStart hook runs `scripts/session_start.py`, which reads `rules/red-lines.md` and prints it into the
  session; it writes nothing.
- `init_home.py` writes a data folder and one pointer file under `~/.claude/`.
- `init_library.py` (optional) creates a literature-library folder, runs `git init` in it and writes one pointer
  file, `~/.claude/library-root`. It never overwrites a file; a folder that is not empty needs `--existing`.
- An MCP server you add yourself (a Zotero server, for example; `docs/zotero-obsidian.md`) is not part of this
  plugin. It runs with its own permissions, and the plugin's rules about it are rules a model is asked to
  follow, not a technical block.
- `tools/install.py` (optional) also edits `~/.claude/settings.json` and `~/.claude/CLAUDE.md`, after a backup.
- Web pages and papers a skill reads are untrusted. A page can hold text that tries to direct the assistant. Review
  what it proposes before you approve an action.

Keep your `research-home` and library remotes private: they can hold unpublished work and, for platform data,
other people's posts (`research-sop/rules/platform-data.md`).
