# Security

Report a problem privately through this repository's "Report a vulnerability" page (Security tab). If that page is not
available, open an issue that says only that you have a security report, with no details.

What this plugin can touch:

- Skills run inside your Claude Code session with that session's permissions. They read project files, run the
  scripts in `research-sop/scripts/`, and may search the web.
- `init_home.py` writes a data folder and one pointer file under `~/.claude/`.
- `tools/install.py` (optional) also edits `~/.claude/settings.json` and `~/.claude/CLAUDE.md`, after a backup.
- Web pages and papers a skill reads are untrusted. A page can hold text that tries to direct the assistant. Review
  what it proposes before you approve an action.

Keep your `research-home` remote private: it can hold unpublished work.
