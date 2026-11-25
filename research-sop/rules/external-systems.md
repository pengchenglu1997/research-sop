# External systems: what the assistant may read and write outside the session

The kit reaches a few systems outside the session. None is needed for the plugin to load, but
some steps cannot run without theirs; the Fallback column says which. Each system has one row
here, and skill text cites the row by its id: "the email system
(`<plugin>/rules/external-systems.md` X-MAIL), when connected".

| Id | System | Reached by | Rights | Fallback when absent |
|---|---|---|---|---|
| X-WEB | web search and fetch; scholarly search tools and APIs (OpenAlex, Crossref, Semantic Scholar, DBLP, arXiv, the ACL Anthology, Google Scholar); publisher and venue pages | a scholarly search tool or the session's web tools, else shell access to the public APIs | read | name what could not be retrieved and mark the claim "unverified". A step whose output is the retrieval does not run without it: a deep-research survey, the venue reconnaissance of an idea's venue fit |
| X-ZOTERO | the researcher's reference manager | an MCP connector, when connected | read: search, metadata, attachments, annotations. Write, where the researcher has turned local writes on (the library records it): adds items and attachments to My Library, each batch tagged `intake-<date>`; never edits or deletes an existing item | the PDFs in the project's `Reference/`, and X-LIBRARY |
| X-LIBRARY | the researcher's cross-project literature library (a git repository and Obsidian vault) | the path in `~/.claude/library-root` | read; write the notes and properties its `_system/CONTRACT.md` names, after reading it | the project's `Reference/` alone |
| X-MAIL | the researcher's email | an MCP connector, when connected | read only: a decision letter or reviews the researcher names; never sends, drafts, forwards, labels, moves or deletes mail. Sending is the researcher's, a submission by email included | the researcher pastes the letter |
| X-CLI | headless `claude` sessions | the CLI, started by `<plugin>/scripts/isolated_run.py`, or by the kit's rule-pilot runner during a retro | the calling step sets the flags: blind filings and simulated reviewers run with no tools and no memory (`isolated_run.py`); retro rule pilots run with read tools and the user's settings, from a temporary folder outside the home directory | in-session, labelled as such (`<plugin>/rules/workers.md` §3) |
| X-PORTAL | submission, registration and preprint systems (conference portals, OpenReview, OSF, arXiv) | the researcher; the assistant may read a page the researcher opens in a browser tool, fetch a hosted file, or query the host's public API to check it | read; every upload, form save or submit is the researcher's, or the assistant's on the researcher's explicit approval of that one action | the researcher reports what the page shows |
| X-COMPUTE | a compute cluster | the project's own records; no kit step names one | as the project's records state | none: no step of the kit needs one |

- Skill text names the row, never a connector's tool or server id: those ids differ between
  machines (the kit's lint refuses an MCP tool id or a UUID in skill text, and an `X-` id this
  table does not define).
- A step whose system is absent uses the fallback and says so in its record.
- The rights column binds even when a connector offers more.
