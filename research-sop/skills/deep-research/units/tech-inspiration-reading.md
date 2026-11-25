# Tech-inspiration mode: lessons and reading rules

Job: Lesson cards (one borrowable practice each, with labels) and the reading rules.

## 1. Lessons: one borrowable practice each, with labels

A lesson is **one** concrete, borrowable practice or finding: a method, a check, a
reporting habit, or a number with its context. Praise, summaries and lists of topics are
not lessons. Each lesson card field set:

- `practice`: stated so a researcher could apply it, one sentence for the practice and one
  for how it applies to the named line.
- `quote`, `locator`: one verbatim quote (eight to sixty words, the file's spelling and
  symbols kept) with a page or section locator; the quote check is a script, not a reading.
- `transfer`: `direct` (the source measures the construct the line uses) or `analogy` (a
  neighbouring construct, such as factual recall standing in for cultural knowledge, or
  verbatim memorization for exposure).
- `numbers[]`, each with `evidence_type`: `empirical`, `simulated`, `worked_example`
  (parameters the authors chose), `model_implied`, `authors_reading` (of a rubric or a
  policy). A number enters only from the opened text with its table or page; when a
  document states one quantity twice, both values are recorded and the body or table value
  is cited.
- `citable_as` (on the card): `peer-reviewed`, `preprint`, `system card`, `technical
  report`, `blog post`, `talk (translation)`, `interview (translation)`, `essay`. A blog
  post summarising a paper is cited as the blog post unless the paper was opened.
- `self_report`: true when a developer reports on its own models.
- `claim_type` for talks, essays and interviews: `argued`, `anecdote`, `forecast`,
  `editors_summary`. An editors' summary is never quoted as the speaker.
- `our_inference`: anything the reader adds beyond the source (an extension of a term, a
  mapping onto the project's objects) is marked so and is never cited to the source.
- `secondhand`: a pipeline or result fact the source reports about another system is
  marked secondhand with the primary named.
- `translation`: translator, original venue and date, and whether it is abridged.

## 2. Reading rules

- Read the text file itself (offsets, grep); for a long document read the named sections
  plus the abstract and introduction and any section a lesson depends on, and state the
  ranges read in `read_scope`.
- Before stating a design, re-read the control arm, the population and the outcome
  definitions in the methods; a discovery claim that the text contradicts is marked
  `corrected` with the correct statement and its quote, and `not_found` when the text does
  not support it.
- Test any mapping of a source's concept onto the project's objects against the source's
  own examples before writing it as a lesson.
- Group sources by organisation and author team; overlapping teams count as one line of
  evidence in a synthesis.
- Items post-dating a tested model's training are flagged in `caveats`.
