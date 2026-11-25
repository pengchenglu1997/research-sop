# Review forms: fetch, cache, default

Job: Fetching the venue's review form, the default form when it cannot be fetched, and where fetched forms are cached.

A simulated review is only as realistic as the form it fills in. Scores mean nothing on an
invented scale, and a venue's form encodes what it actually rewards.

## 1. Fetch first

For the current cycle, fetch: the reviewer guidelines, the review form fields, the scoring
scale and what each point means, the stated acceptance criteria, the review model
(double-anonymous, single, open), and the confidence scale if any. Load the web tools with
`ToolSearch` `select:WebSearch,WebFetch`. Sources in order: the venue's reviewer or PC
page; the CFP; the parent publisher's author and reviewer kit (AAAI for ICWSM, ACM for
CHI, CSCW, FAccT, JCDL, Wiley for JASIST); the conference's review-process blog post or
mentoring page, which often reproduces the form verbatim; the submission system's public
help pages. Bot-wall fallbacks are in
`<plugin>/shared/retrieval-tools.md` §1.

Record URL and fetch date. Start from the cached row (§3), re-fetch when it is older than one
cycle, and write what you fetched back to the cache.

## 2. Default form (use only when the venue's cannot be fetched; say so at the top)

```
Summary of the submission (5–8 sentences, in the reviewer's own words)
Strengths (numbered)
Weaknesses (numbered, major first; each quoting the manuscript)
Against the venue's recent bar (one line per axis: originality and significance,
  identification, robustness, transparency, interpretive depth, framing, length and
  structure)
Questions for the authors
Minor issues
Overall score, 1–5   (1 strong reject, 2 reject, 3 borderline, 4 accept, 5 strong accept)
Reviewer confidence, 1–5
Recommendation (one sentence)
```

Review length 600 to 1,200 words. Prose plus numbered points, no headings the form does
not have.

## 3. The cache

Fetched forms are data, and they live in the research-home: `<home>/venues/forms.md`, one row
per venue. Read the venue's row before fetching (a venue profile's own "Review form and scale"
line governs over the row); after a fetch, write the row there with the URL and the fetch
date. Nothing is written into this file or anywhere else under `<plugin>`.

When a fetched form has no numeric scale (common for humanities-facing journals), do not
invent one: the reviewer returns a recommendation in the venue's own vocabulary, and the
AC's decision uses that vocabulary too.
