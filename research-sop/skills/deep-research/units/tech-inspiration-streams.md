# Tech-inspiration mode: the six stream templates

Job: The slots the stream templates take from the args, the six templates, the default organisation list and gap streams.

Companion to `tech-inspiration-setup.md`. Each
discovery agent runs one stream. The workflow script
(`<plugin>/skills/deep-research/workflows/tech-inspiration.js`) holds the same six
templates and fills the slots from the args; the kit's test suite checks that the keys here
and in the script agree. A run may replace a template through `streams[]` in the args
(`{key, brief}`) or add a per-stream `must_check` list without touching the template.

## Slots

| Slot | Filled from | Example value |
|---|---|---|
| `{phenomenon}` | `args.phenomenon` | "how models recommend and rank cultural items" |
| `{orgs}` | `args.orgs` (default list below) | the organisation list, comma-separated |
| `{years}` | `args.session_date`: that year and the previous one | "2026 and 2025" |
| `{must_check}` | `args.must_check[<stream key>]`, optional | named documents the agent confirms exist and finds a text source for |
| `{target}` | `args.target_per_stream` (default 12–15) | the candidate count the stream aims at |

Every brief ends with the same instructions: search widely (several queries per
organisation, explicitly for `{years}`), open each candidate, record every query in
`searched`, every refused query in `searches_refused` and every failed fetch in
`failed_or_blocked`, and return `{target}` candidates; a candidate that could not be opened
is listed only if it is certainly real, with `opened=false`.

## The templates

### `model-reports`

Frontier and major-lab model technical reports, system cards and model cards from
`{orgs}`, read for their evaluation methodology on `{phenomenon}`: contamination analysis,
variance across seeds and prompts, human evaluation protocols, judge validation,
multilingual and cultural evaluations, knowledge and recall evaluations, and reporting
habits (what is headlined, what is footnoted). Cover the current generation of each lab's
reports for `{years}` and the foundational report each lab still cites. `{must_check}`

### `data-and-knowledge`

Pretraining data curation and what models store, from `{orgs}`: quality filters and
classifiers as the decision on what text reaches the weights, data provenance audits,
training-data attribution and tracing, and memorization or knowledge-capacity science,
read for what they imply about `{phenomenon}`. Prefer the lab's own data report over a
secondary description. `{must_check}`

### `eval-science`

Evaluation science and harness sensitivity from `{orgs}` and the evaluation groups in the
list: reproducible-evaluation write-ups, evaluation standards, error bars and statistical
treatment of evals, judge validity and judge bias, prompt and format sensitivity,
leaderboard critiques, expert-rubric evaluations, and the infrastructure noise of agentic
evals, read for methods that transfer to measuring `{phenomenon}`. `{must_check}`

### `real-world-use`

Lab research that measures real-world use, values and social effects of deployed
assistants, from `{orgs}`: usage studies, value and preference measurement in the wild,
affective use, sycophancy and persona work, political-bias measurement, sociotechnical
safety evaluation, and any lab study of assistants recommending products, media or
cultural items, read for designs that bear on `{phenomenon}`. `{must_check}`

### `recsys-industry`

Industry recommender and platform research from the platforms in `{orgs}` on diversity,
popularity bias, concentration, feedback loops and model-based recommendation: field
experiments, system descriptions, foundation-model-for-recommendation posts, and
published ranking or diversity work, read for what they measured and how it applies to
`{phenomenon}`. Include a pre-`{years}` item when it defines the practice, and say why.
`{must_check}`

### `talks-essays`

Important talks, essays, interviews and speeches by leading researchers and lab leaders
from `{orgs}` in `{years}` and the two years before, that bear on evaluation, verification,
data, and `{phenomenon}`. Confirm each exists and find a text source (official transcript,
the speaker's own post or slides); for a translation record the translator, the original
venue and date, and whether it is abridged. `{must_check}`

## Default organisation list (`args.orgs`)

Frontier and major labs: OpenAI, Anthropic, Google DeepMind and Google Research, Meta FAIR
and Meta GenAI, Microsoft Research, Apple, NVIDIA, AI2, EleutherAI, Hugging Face,
DeepSeek, Alibaba Qwen, Moonshot, ByteDance Seed, Zhipu, Mistral, Cohere.
Platforms: Spotify, Netflix, YouTube, TikTok and ByteDance, Amazon, Pinterest.
Evaluation groups: Stanford CRFM and HAI, Epoch AI, METR, UK AISI, LMArena.

Edit the list per run in the args; the streams read `{orgs}` and nothing else. An
organisation outside the list enters a candidate list only with `why_this_source` filled.
A regional quota (for example "at least two talks-essays items from the labs of one
region, when verified ones exist") is set in `args.regional_quota` and applied by the
selector, never by a stream.

## Gap streams

The selector names at most `args.max_gaps` gaps as short search briefs (an organisation, a
theme, a year, a kind of evidence). Each runs as a stream with key `gap-<n>`, the brief as
its text, the already-found titles listed (a title list only, never the pool's JSON) and a
target of 5–8 candidates, followed by its own verifier. Gap streams report searches and blocked fetches
like any other stream, and those counts reach the second selection round.

