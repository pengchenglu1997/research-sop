# Tech-inspiration mode: hard rules for every agent and the search budget

Job: The rules every agent of a scan obeys, and search-budget accounting.

## 1. Hard rules for every agent

1. **Real documents only.** A candidate is listed only if the agent opened it in this
   session (its canonical page, or a search-result page showing its text) and copied one
   sentence verbatim as `evidence_quote`. Could not open: `opened=false`, empty quote,
   never a quote from memory. A document remembered but not opened is not listed.
2. **Canonical sources.** The arXiv abstract page, the organisation's own research or blog
   page, the official PDF, the conference or event page, an official transcript. For a
   talk, a text source (transcript, the speaker's own post or slides); video only: give
   the video URL and leave `text_source_url` empty.
3. **PDFs.** Never fetch a URL that ends in `.pdf` with the page fetcher. A HEAD request
   (`curl -sIL "<url>" | grep -i content-length`) gives `size_bytes`; the content is read
   from the abstract or HTML page. Downloads follow `<plugin>/rules/behaviour-rules.md`
   rule 7 (the list also gives each file's library file name and text kind); every other
   stage that does not need the files proceeds meanwhile.
4. **Blocked pages are INCONCLUSIVE.** A bot wall, 403, rate limit or certificate error is
   reported as such (`<plugin>/rules/literature-protocol.md` and this skill's citation protocol grade
   it), and the block stands (`<plugin>/rules/behaviour-rules.md` rule 6). Any string in `searched` or `failed_or_blocked` that
   contains `r.jina.ai`, `web.archive.org`, `curl -k`, `--insecure` or a browser
   user-agent fails the run; the script checks this before the results are used.
5. **The years.** Search explicitly for the session's year and the previous one; training
   data is stale. Prefer the last three years; an older item enters only when it defines
   the practice, with the reason stated.
6. **Top teams** are the organisations in the args (the default list is in the streams
   file). An organisation outside the list enters with `why_this_source`.
7. **Separation.** Discovery and verification of a stream are two agents; the verifier
   assumes nothing the discoverer wrote is true and re-opens every item. Sub-agents
   spawned from a project session are not clean (`<plugin>/rules/workers.md` rule 4); the prompts carry the facts they need by path and tell them
   to use nothing else, and the delivery note discloses the run mode.

## 2. Search-budget accounting

Each stream reports `searches_used` (queries actually run), `searches_refused` (queries
the tool or the agent refused, with the reason) and `failed_or_blocked` (fetches that
failed). The script tabulates them per stream and puts the table in the selector's prompt,
so a thin stream is read as "under-searched" or "blocked" rather than "nothing exists".
`search_budget` sets the ceiling per stream; a stream that returns fewer than the
template's target count says why in `notes`.
