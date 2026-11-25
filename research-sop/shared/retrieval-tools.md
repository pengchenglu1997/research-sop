# Retrieval: tools, fallbacks and evidence rules

Job: What venue and prior-work retrieval grounds, the web tools and tested scholarly endpoints, bot-wall fallbacks, and the evidence and honesty rules every retrieved item meets.

Venue facts are fetched, never recalled (`<plugin>/rules/sop/cross-cutting.md` group 7):
the current cycle's CFP is fetched in the session and dated. Retrieval grounds F1 (novelty) and F2 (venue fit) in what the venue actually publishes and what the
closest work actually is, and it produces the improvement advice the user asked for:
reframing, additional analysis, and an ordered venue chain. Everything here is
metadata-level evidence (§2).

## 1. Capability check and tools

Retrieval runs on the web system (`<plugin>/rules/external-systems.md` X-WEB). Web tools are usually
deferred in Claude Code: load them first with
`ToolSearch` query `select:WebSearch,WebFetch`. Then:

- `WebSearch` for the venue's CFP, scope, submission policy, and for paper discovery.
- `WebFetch` for the venue pages and for scholarly APIs that return JSON. Put "report
  titles, authors, years, venues, DOIs and URLs only; do not report numeric results or
  method details" in every fetch prompt, because the fetch summarizer will otherwise
  quote numbers from abstracts. Tested endpoints (2026-09):
  - OpenAlex, unrestricted: `https://api.openalex.org/works?search=<keywords>&per-page=10&sort=relevance_score:desc&filter=publication_year:><current year - 5>`
  - OpenAlex, restricted to a venue (two steps; the `display_name.search` filter combined
    with `search=` returns 400): first `https://api.openalex.org/sources?search=<venue name>`
    to get the source ID `S…`, then
    `https://api.openalex.org/works?search=<keywords>&filter=primary_location.source.id:S…&per-page=25`.
  - Crossref: `https://api.crossref.org/works?query=<keywords>&rows=10&filter=from-pub-date:<current year - 4>`;
    venue-restricted: `…&query.container-title=<venue name>`; single DOI:
    `https://api.crossref.org/works/<doi>`. Entries titled "Title Pending" are registered
    but unpublished; ignore them.
  - Semantic Scholar returns HTTP 429 unauthenticated on almost every call; try once,
    then fall back to OpenAlex. With an API key, add header `x-api-key`.
  - DBLP (CS venues only): `https://dblp.org/search/publ/api?q=<keywords>&format=json`.
  - The ACL Anthology (aclanthology.org) hosts the ACL-family proceedings; read a candidate
    venue's papers there, and confirm a paper's venue and track (main or Findings) on its
    Anthology page.
- The user's own `Reference/` folder and literature matrix, if present: read before
  searching; a local PDF is stronger evidence than any snippet.

**Bot-walled venue sites.** Many journal sites (Janeway/OJS behind Anubis, ScienceDirect,
DOAJ, Scimago) return 403 to the fetcher, and `web.archive.org` is blocked by the tool.
Fallbacks, in order: the publisher's or host institution's news/announcement pages; the
CFP mirrored on a conference's own year-specific subdomain (`2027.<conf>.org/cfp/`);
Crossref and OpenAlex for the venue's recent output; the venue's submission-system
landing page (Janeway `/submit/`, ScholarOne, EasyChair) which is often not walled;
static `.html` paths instead of directory paths (`/submissions.html` worked where
`/submissions/` returned a bare redirect). Third-party aggregators (editage, askbisht,
scijournal) are hearsay: report their claims only with the label "aggregator, unverified
against the venue". If the policy page itself stays unreachable, grade "Scope
exclusions" INCONCLUSIVE, say so at the top of the output, and list the page for the user
to open by hand (D-BLOCKED).

If nothing works (no network, or no literature-search capability at all: no scholarly
search tool, no web search over scholarly indexes, no shell access to public APIs), say so
at the top of the output and label the novelty and fit judgments "unverified; retrieval
unavailable; literature check required". Do not fill the gap from memory.

## 2. Evidence and honesty rules

- Every paper cited carries a URL or DOI retrieved in this session, not from memory.
- Metadata level only: who published what, where, when, on what topic. Never quote
  numbers or method details from search snippets; never characterize a paper beyond its
  abstract. To say what a paper *does not* do requires the user to close-read
  it (the PDF-in-hand rule); write "appears not to, from the abstract; confirm".
- Tool failures are INCONCLUSIVE, not "not found". Say which searches failed.
- Preprints are positioning only, never evidence that something is established.
- Date the searches. Fit judgments decay: CFPs change every cycle.
