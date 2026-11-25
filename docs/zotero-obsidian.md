# Zotero and Obsidian (optional)

The plugin ships no MCP server. Everything works without Zotero or Obsidian: each project keeps
its papers in its own `Reference/` folder. Set these up if you want one literature library across
projects.

## Obsidian: the literature library

An Obsidian vault is a folder of Markdown files, so the assistant reads and writes it as files. No
Obsidian MCP server is needed, and neither is Obsidian itself.

```
python <plugin folder>/scripts/init_library.py --dry-run
python <plugin folder>/scripts/init_library.py                 # makes ~/research-library
```

`--library DIR` picks another folder; add `--existing` for a vault that already has files. Nothing
is overwritten. The script writes one pointer line, `~/.claude/library-root`; delete that file to
disconnect the library. In Obsidian, choose "Open folder as vault".

`_system/CONTRACT.md` in the library states its layout, the form of a quote row, and what the
assistant may change. It is yours to edit. The assistant reads it before each use.

Quotes are checked against the PDF's pages (`pip install pymupdf`):

```
python <plugin folder>/scripts/verify_quotes.py --ledger ledgers/<citekey>.md --pdf <file.pdf>
```

Only rows the script marks verbatim count as quotes. A scanned PDF with no text layer cannot be
checked.

## Zotero: an MCP connector

Any Zotero MCP connector you connect to Claude Code can serve. The kit was used with
[zotero-mcp](https://github.com/54yyyu/zotero-mcp), a separate project with its own licence (its
server is MIT according to its README). We have not audited its code, and its commands may change:
follow its README where it differs from this page.

1. In Zotero 7 or later: Settings, Advanced, allow other applications on this computer to
   communicate with Zotero. Keep Zotero open.
2. Install the server: `uv tool install zotero-mcp-server` or `pip install zotero-mcp-server`.
3. Add it to Claude Code, then start a new session and check `/mcp`:

```
claude mcp add --scope user zotero -e ZOTERO_LOCAL=true -- zotero-mcp
```

If `/mcp` shows it failed to connect, the command is usually not on your PATH: `claude mcp remove
zotero -s user`, then add it again with the full path (`uv tool dir --bin` prints the folder;
quote a path with spaces).

Writing is off until you enable it in the connector; its README says how (Zotero 10 or later for
local writes). The kit's own limit is stricter than a connector's: the assistant may add items and
attachments, tagged `intake-<date>`, and may not edit or delete an existing item
(`research-sop/rules/external-systems.md`, X-ZOTERO). That limit is a rule the model is asked to
follow, not a technical block. To block it, leave writing off.

Never put an API key in a repository or in a chat.
