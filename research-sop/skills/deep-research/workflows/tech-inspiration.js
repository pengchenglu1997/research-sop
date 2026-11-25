export const meta = {
  name: 'tech-inspiration',
  description: 'Technical-inspiration scan of lab reports, system cards, industry research and talks: discover, verify, select and gap-fill (mode discover); close-read and quote-check (mode read); synthesize, report and verify the report (mode synthesize). Every project fact from args; dry_run returns the prompts',
  whenToUse: 'The tech-inspiration mode of deep-research (research SOP Phase 1, optional). Procedure: <plugin>/skills/deep-research/units/tech-inspiration-setup.md and the three tech-inspiration units beside it; args and run order: <plugin>/skills/deep-research/workflows/README.md',
  phases: [
    { title: 'Discover', detail: 'one extract-class agent per stream; searches and refusals recorded' },
    { title: 'Verify', detail: 'independent re-open of every candidate (extract class)' },
    { title: 'Select', detail: 'core set, reserve, dropped, gaps and the download list (judge class)' },
    { title: 'Gap-fill', detail: 'search and verify the gaps the selector named (extract class)' },
    { title: 'Finalize', detail: 'second selection over the enlarged pool (judge class)' },
    { title: 'Read', detail: 'one reader per document: lesson card with verbatim quotes' },
    { title: 'Quotes', detail: 'verify_quotes.py over every quote of a card, run by a fetch-class agent' },
    { title: 'Synthesize', detail: 'one synthesis per theme; cards by path; coverage asserted' },
    { title: 'Report', detail: 'lessons by line, citing card rank and lesson id (judge class)' },
    { title: 'Verify-report', detail: 'verify_quotes.py and check_numbers.py over the report (fetch class), then an overclaim read (judge class)' },
  ],
}

// Every project fact comes from args (schema in README.md beside this file). The script
// has no file access: agents read earlier stages by path, and the orchestrating session
// writes the returned objects to disk (README, "How the session writes files").
const A = typeof args === 'string' ? JSON.parse(args) : (args || {})
const DRY = A.dry_run === true
const slash = p => String(p).replace(/\\/g, '/')
const PLUGIN = slash(A.plugin_root || '~/.claude/research-kit/research-sop').replace(/\/+$/, '')
const HOME_ROOT = A.home_root ? slash(A.home_root).replace(/\/+$/, '') : ''
const MODE = A.mode || 'discover'
const PROC = `${PLUGIN}/skills/deep-research/units/tech-inspiration-setup.md`
const PROC_RULES = `${PLUGIN}/skills/deep-research/units/tech-inspiration-agent-rules.md`
const PROC_READ = `${PLUGIN}/skills/deep-research/units/tech-inspiration-reading.md`

// ---------------------------------------------------------------- workers: class, model and effort per call kind
// Each call kind takes the worker class that <plugin>/rules/workers.json names under
// workflows.<WF_KEY> and runs on that class's model. The session passes the parsed file as
// args.workers; the copy below is used only when it does not. args.models overrides the
// model of a call kind, args.effort its effort. A call kind without a model, or with a
// forbidden one, stops the run.
// workers:begin (generated from rules/workers.json; tools/tests/test_workers.py asserts it is equal)
const WORKERS_FALLBACK = {
  "classes": {
    "script": { "worker": "script", "model": null },
    "fetch": { "worker": "agent", "model": "haiku" },
    "extract": { "worker": "agent", "model": "sonnet" },
    "judge": { "worker": "agent", "model": "opus" },
    "own-work": { "worker": "headless", "model": "opus" }
  },
  "forbidden_models": ["fable"],
  "workflows": {
    "tech-inspiration": { "discover": "extract", "verify": "extract", "select": "judge", "gapfill": "extract", "finalize": "judge", "read": "extract", "read_anchor": "judge", "quotes": "fetch", "synth": "judge", "report": "judge", "report_check": "fetch", "overclaim": "judge" }
  }
}
// workers:end
const WF_KEY = 'tech-inspiration'
const CALL_KINDS = ['discover', 'verify', 'select', 'gapfill', 'finalize', 'read', 'read_anchor', 'quotes', 'synth', 'report', 'report_check', 'overclaim']
function resolveWorkers(given, overrides) {
  const wpath = `${PLUGIN}/rules/workers.json`
  const src = given == null ? 'the fallback copy of rules/workers.json in this script' : 'args.workers'
  const W = given == null ? WORKERS_FALLBACK : given
  if (!W || typeof W !== 'object' || !W.classes || typeof W.classes !== 'object' || !W.workflows || typeof W.workflows !== 'object') {
    throw new Error(`Invalid args: workers must be the parsed content of ${wpath} (an object with classes and workflows)`)
  }
  const map = W.workflows[WF_KEY]
  if (!map || typeof map !== 'object') throw new Error(`Invalid args: ${src} has no workflows.${WF_KEY} (see ${wpath})`)
  const lacking = CALL_KINDS.filter(k => !(k in map))
  if (lacking.length) throw new Error(`Invalid args: ${src}: workflows.${WF_KEY} lacks the call kind(s) ${lacking.join(', ')}`)
  const ov = overrides == null ? {} : overrides
  if (typeof ov !== 'object' || Array.isArray(ov)) throw new Error('Invalid args: models must be an object {call kind: model name}')
  const bad = Object.entries(ov).filter(([k, v]) => !CALL_KINDS.includes(k) || typeof v !== 'string' || !v)
  if (bad.length) throw new Error(`Invalid args: models.${bad.map(([k]) => k).join(', models.')}: keys are ${CALL_KINDS.join(', ')}, values a model name (each overrides a call kind's class default from ${wpath})`)
  const forbidden = (Array.isArray(W.forbidden_models) ? W.forbidden_models : []).map(m => String(m).toLowerCase())
  const out = {}
  for (const kind of CALL_KINDS) {
    const cls = String(map[kind])
    const c = W.classes[cls]
    if (!c || typeof c !== 'object') throw new Error(`Invalid args: ${src}: workflows.${WF_KEY}.${kind} names the class '${cls}', which is not in classes`)
    if (c.worker !== 'agent') throw new Error(`Invalid args: ${src}: the call kind '${kind}' takes the class '${cls}', whose worker is '${c.worker}', not a workflow agent`)
    const model = Object.prototype.hasOwnProperty.call(ov, kind) ? ov[kind] : c.model
    if (typeof model !== 'string' || !model) throw new Error(`no model for the call kind '${kind}' (class '${cls}', from ${src}): every call names its model (${PLUGIN}/rules/workers.md rule 2)`)
    const hit = forbidden.find(f => model.toLowerCase().includes(f))
    if (hit) throw new Error(`the model '${model}' for the call kind '${kind}' is forbidden (forbidden_models in ${wpath}: ${hit})`)
    out[kind] = { class: cls, model, from: Object.prototype.hasOwnProperty.call(ov, kind) ? 'args.models' : given == null ? 'fallback' : 'args.workers' }
  }
  return out
}
const WORKERS = resolveWorkers(A.workers, A.models)
function modelOf(kind) {
  const w = WORKERS[kind]
  if (!w || typeof w.model !== 'string' || !w.model) throw new Error(`no model resolved for the call kind '${kind}'`)
  return w.model
}
if (A.workers == null) log(`args.workers not given: the classes come from the copy of ${PLUGIN}/rules/workers.json inside this script`)
const EFFORT_DEFAULT = { discover: 'medium', verify: 'low', select: 'xhigh', gapfill: 'medium', finalize: 'xhigh', read: 'high', read_anchor: 'xhigh', quotes: 'low', synth: 'high', report: 'xhigh', report_check: 'low', overclaim: 'high' }
const EFFORTS = ['low', 'medium', 'high', 'xhigh', 'max']
const badEffort = Object.entries(A.effort || {}).filter(([k, v]) => !CALL_KINDS.includes(k) || !EFFORTS.includes(v))
if (badEffort.length) throw new Error(`Invalid args: effort.${badEffort.map(([k]) => k).join(', effort.')}: keys are ${CALL_KINDS.join(', ')}, values ${EFFORTS.join(', ')}`)
const EFF = Object.assign({}, EFFORT_DEFAULT, A.effort || {})
// The options of one agent call: its call kind's model and effort, always both.
const callOpts = (o, kind) => Object.assign({}, o, { model: modelOf(kind), effort: EFF[kind] })
const pad2 = n => (n < 10 ? `0${n}` : `${n}`)
const slug = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')
function dupes(list) {
  const seen = new Set()
  const d = new Set()
  for (const k of list) { if (seen.has(k)) d.add(k); seen.add(k) }
  return [...d]
}
const yearOf = d => parseInt(String(d).split('-')[0], 10)

// ---------------------------------------------------------------- args check
const problems = []
if (!['discover', 'read', 'synthesize'].includes(MODE)) problems.push(`mode must be discover, read or synthesize (got ${MODE})`)
if (!/^\d{4}-\d{2}-\d{2}$/.test(String(A.session_date || ''))) problems.push('session_date (YYYY-MM-DD) is required')
if (!A.out_dir) problems.push('out_dir (the run folder, e.g. outputs/literature/tech-inspiration-<date>) is required')
const rawLines = Array.isArray(A.lines) ? A.lines : []
if (!rawLines.length) problems.push('lines must list the project lines as {key, desc} (project profile §lines)')
for (const [i, l] of rawLines.entries()) if (!l || !l.key || !l.desc) problems.push(`lines[${i}] needs key and desc`)
if (dupes(rawLines.filter(Boolean).map(l => String(l.key))).length) problems.push('duplicate line keys')
if (rawLines.some(l => l && l.key && !/^[a-z0-9_]+$/.test(String(l.key)))) problems.push('line keys are slugs: lower case, digits and underscore')
const rawThemes = Array.isArray(A.themes) ? A.themes.map(String) : []
if (MODE !== 'read' && !rawThemes.length) problems.push('themes must list the theme names the selector balances across')
if (dupes(rawThemes).length) problems.push('duplicate themes')
const rawLayers = Array.isArray(A.layers) ? A.layers : []
for (const [i, l] of rawLayers.entries()) if (!l || !l.key || !l.desc) problems.push(`layers[${i}] needs key and desc`)
if (MODE === 'discover') {
  if (!A.phenomenon) problems.push('phenomenon (one sentence: what the scan is about) is required')
  if (!A.why) problems.push('why (one sentence: why a technical scan is wanted now) is required')
  if (A.already_in_library != null && A.already_in_library !== 'auto' && !Array.isArray(A.already_in_library)) problems.push("already_in_library is 'auto' or a list of short citations")
  if ((A.already_in_library == null || A.already_in_library === 'auto') && !A.inspiration_index && !A.home_root) problems.push("home_root (the research-home path) or inspiration_index is required when already_in_library is 'auto'")
  if (Array.isArray(A.streams)) for (const [i, s] of A.streams.entries()) if (!s || !s.key || !s.brief) problems.push(`streams[${i}] needs key and brief`)
  if (A.regional_quota && (!A.regional_quota.group || !A.regional_quota.min)) problems.push('regional_quota needs group and min (and optionally theme)')
}
if (MODE !== 'discover' && !A.reading_list) problems.push('reading_list (path of the reading list JSON, one entry per rank with its txt path) is required')
if (MODE === 'read') {
  const rk = Array.isArray(A.ranks) ? A.ranks : (Number.isInteger(A.n_docs) ? Array.from({ length: A.n_docs }, (_, i) => i + 1) : [])
  if (!rk.length) problems.push('ranks (the ranks to read) or n_docs is required')
  if (rk.some(r => !Number.isInteger(r) || r < 1)) problems.push('ranks must be positive integers')
  if (dupes(rk).length) problems.push('duplicate ranks')
}
if (MODE === 'synthesize') {
  const ci = Array.isArray(A.cards_index) ? A.cards_index : []
  if (!ci.length) problems.push('cards_index (from cards-index.json: [{rank, id, theme, file, lessons: [{id, status}]}]) is required')
  for (const [i, c] of ci.entries()) {
    if (!c || !Number.isInteger(c.rank) || !c.theme || !c.file || !Array.isArray(c.lessons)) problems.push(`cards_index[${i}] needs rank, theme, file and lessons`)
    else if (!rawThemes.includes(String(c.theme))) problems.push(`cards_index[${i}] theme '${c.theme}' is not in themes`)
  }
  if (dupes(ci.filter(c => c && Number.isInteger(c.rank)).map(c => c.rank)).length) problems.push('duplicate ranks in cards_index')
  if (!A.cards_file) problems.push('cards_file (path of cards.json) is required')
}
if (A.synthesis_tier != null) problems.push('synthesis_tier is no longer read: the syntheses run in the class rules/workers.json names (workflows.tech-inspiration.synth); raise effort.synth or set models.synth instead')
if (problems.length) throw new Error(`Invalid args for tech-inspiration:\n- ${problems.join('\n- ')}\nSee ${PLUGIN}/skills/deep-research/workflows/README.md`)

// ---------------------------------------------------------------- normalized inputs
const OUT = slash(A.out_dir).replace(/\/+$/, '')
const LINES = rawLines.map(l => ({ key: String(l.key), desc: String(l.desc) }))
const LINE_KEYS = LINES.map(l => l.key)
const THEMES = rawThemes
const LAYERS = rawLayers.map(l => ({ key: String(l.key), desc: String(l.desc) }))
const LAYER_KEYS = LAYERS.map(l => l.key)
const RESEARCHER = A.researcher_file ? slash(A.researcher_file) : ''
const PROFILE = A.project_profile_file ? slash(A.project_profile_file) : ''
const LANG = A.language || 'English'
const YEAR = yearOf(A.session_date)
const YEARS = `${YEAR} and ${YEAR - 1}`
const CORE = Object.assign({ min: 25, max: 35 }, A.core_size || {})
const MIN_PER_THEME = Number.isInteger(A.min_per_theme) ? A.min_per_theme : 3
const MAX_GAPS = Number.isInteger(A.max_gaps) ? A.max_gaps : 4
const SEARCH_BUDGET = Number.isInteger(A.search_budget) ? A.search_budget : 40
const TARGET = A.target_per_stream || '12-15'
const INDEX_FILE = slash(A.inspiration_index || `${HOME_ROOT}/inspiration-index.md`)
const LIB_README = slash(A.library_readme || 'Reference/README.md')
const STREAMS_DIR = `${OUT}/streams`
const CARDS_DIR = slash(A.cards_dir || `${OUT}/cards`)
const QUOTES_DIR = slash(A.quote_dir || `${OUT}/quote-checks`)
const SYNTH_DIR = slash(A.syntheses_dir || `${OUT}/syntheses`)
const REPORT_FILE = slash(A.report_file || `${OUT}/report-draft.md`)
const VERIF_FILE = slash(A.verification_file || `${OUT}/report-verification.md`)
const CORRECTED_FILE = slash(A.corrected_file || `${OUT}/report-corrected.md`)

const DEFAULT_ORGS = 'OpenAI, Anthropic, Google DeepMind and Google Research, Meta FAIR and Meta GenAI, Microsoft Research, Apple, NVIDIA, AI2, EleutherAI, Hugging Face, DeepSeek, Alibaba Qwen, Moonshot, ByteDance Seed, Zhipu, Mistral, Cohere; platforms: Spotify, Netflix, YouTube, TikTok and ByteDance, Amazon, Pinterest; evaluation groups: Stanford CRFM and HAI, Epoch AI, METR, UK AISI, LMArena'
const ORGS = Array.isArray(A.orgs) ? A.orgs.join(', ') : (A.orgs || DEFAULT_ORGS)

// The six templates mirror units/tech-inspiration-streams.md (the kit test checks the keys).
const TEMPLATES = {
  'model-reports': 'Frontier and major-lab model technical reports, system cards and model cards from {orgs}, read for their evaluation methodology on {phenomenon}: contamination analysis, variance across seeds and prompts, human evaluation protocols, judge validation, multilingual and cultural evaluations, knowledge and recall evaluations, and reporting habits (what is headlined, what is footnoted). Cover the current generation of each lab\'s reports for {years} and the foundational report each lab still cites.',
  'data-and-knowledge': 'Pretraining data curation and what models store, from {orgs}: quality filters and classifiers as the decision on what text reaches the weights, data provenance audits, training-data attribution and tracing, and memorization or knowledge-capacity science, read for what they imply about {phenomenon}. Prefer the lab\'s own data report over a secondary description.',
  'eval-science': 'Evaluation science and harness sensitivity from {orgs} and the evaluation groups in the list: reproducible-evaluation write-ups, evaluation standards, error bars and statistical treatment of evals, judge validity and judge bias, prompt and format sensitivity, leaderboard critiques, expert-rubric evaluations, and the infrastructure noise of agentic evals, read for methods that transfer to measuring {phenomenon}.',
  'real-world-use': 'Lab research that measures real-world use, values and social effects of deployed assistants, from {orgs}: usage studies, value and preference measurement in the wild, affective use, sycophancy and persona work, political-bias measurement, sociotechnical safety evaluation, and any lab study of assistants recommending products, media or cultural items, read for designs that bear on {phenomenon}.',
  'recsys-industry': 'Industry recommender and platform research from the platforms in {orgs} on diversity, popularity bias, concentration, feedback loops and model-based recommendation: field experiments, system descriptions, foundation-model-for-recommendation posts, and published ranking or diversity work, read for what they measured and how it applies to {phenomenon}. Include a pre-{years} item when it defines the practice, and say why.',
  'talks-essays': 'Important talks, essays, interviews and speeches by leading researchers and lab leaders from {orgs} in {years} and the two years before, that bear on evaluation, verification, data, and {phenomenon}. Confirm each exists and find a text source (official transcript, the speaker\'s own post or slides); for a translation record the translator, the original venue and date, and whether it is abridged.',
}
const MUST = A.must_check || {}
const fill = (key, text) => {
  const mc = Array.isArray(MUST[key]) && MUST[key].length ? ` Documents to confirm and find a text source for: ${MUST[key].join('; ')}.` : ''
  return text.replace(/\{orgs\}/g, ORGS).replace(/\{phenomenon\}/g, String(A.phenomenon || '')).replace(/\{years\}/g, YEARS) + mc
}
const STREAMS = Array.isArray(A.streams) && A.streams.length
  ? A.streams.map(s => ({ key: slug(s.key), brief: fill(slug(s.key), String(s.brief)) }))
  : Object.keys(TEMPLATES).map(k => ({ key: k, brief: fill(k, TEMPLATES[k]) }))

// ---------------------------------------------------------------- schemas (enums from args)
const S = { type: 'string' }
const I = { type: 'integer' }
const B = { type: 'boolean' }
const SA = { type: 'array', items: S }
const LINE_ENUM = { type: 'array', items: { type: 'string', enum: LINE_KEYS } }
const LAYER_ENUM = LAYER_KEYS.length ? { type: 'array', items: { type: 'string', enum: LAYER_KEYS } } : null
const DOC_TYPES = ['tech_report', 'system_card', 'model_card', 'research_paper', 'blog_post', 'talk', 'essay', 'interview', 'dataset_report']
const CITABLE = ['peer-reviewed', 'preprint', 'system card', 'technical report', 'blog post', 'talk (translation)', 'interview (translation)', 'essay']

const CAND = {
  type: 'object',
  properties: Object.assign({
    id: { type: 'string', description: 'short slug: org-year-shorttitle' },
    title: S, org: S, authors_or_speaker: S,
    date: { type: 'string', description: 'YYYY-MM or YYYY-MM-DD as the item gives it' },
    doc_type: { type: 'string', enum: DOC_TYPES },
    canonical_url: S, pdf_url: S, text_source_url: S,
    opened: B, evidence_quote: S,
    size_bytes: { type: ['integer', 'null'] },
    already_in_library: B,
    lines: LINE_ENUM,
    technical_lesson: S, why_this_source: S,
  }, LAYER_ENUM ? { layers: LAYER_ENUM } : {}),
  required: ['id', 'title', 'org', 'date', 'doc_type', 'canonical_url', 'opened', 'evidence_quote', 'lines', 'technical_lesson'],
}
const DISC = {
  type: 'object',
  properties: {
    stream: S,
    file: { type: 'string', description: 'the file this result was written to' },
    candidates: { type: 'array', items: CAND },
    searched: { type: 'array', items: S, description: 'queries actually run' },
    searches_used: I,
    searches_refused: { type: 'array', items: S, description: 'queries the tool or the agent refused, with the reason' },
    failed_or_blocked: { type: 'array', items: S },
    notes: S,
  },
  required: ['stream', 'file', 'candidates', 'searched', 'searches_used', 'searches_refused', 'failed_or_blocked'],
}
const VER = {
  type: 'object',
  properties: {
    stream: S,
    file: S,
    results: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: S,
          status: { type: 'string', enum: ['verified', 'corrected', 'inconclusive', 'fabricated'] },
          confirmed_title: S, confirmed_org: S, confirmed_date: S, confirmed_url: S, pdf_url: S,
          size_bytes: { type: ['integer', 'null'] },
          quote_found: B,
          text_available: { type: 'string', enum: ['pdf', 'html', 'transcript', 'video_only', 'none'] },
          corrections: S, notes: S,
        },
        required: ['id', 'status', 'quote_found', 'text_available'],
      },
    },
    failed_or_blocked: { type: 'array', items: S },
  },
  required: ['stream', 'file', 'results', 'failed_or_blocked'],
}
const SEL = {
  type: 'object',
  properties: {
    file: S,
    core: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: S, rank: I,
          theme: { type: 'string', enum: THEMES },
          reason: S,
          proposed_filename: { type: 'string', description: 'author-year-shorttitle-suffix.pdf; suffix techreport, systemcard, modelcard, blog, talk, essay, interview, arxiv, or the venue' },
          source_url: S, size_bytes: { type: ['integer', 'null'] },
          text_kind: { type: 'string', enum: ['pdf', 'html', 'transcript'] },
          read_depth: { type: 'string', enum: ['full', 'named_sections'] },
          sections_to_read: S,
        },
        required: ['id', 'rank', 'theme', 'reason', 'proposed_filename', 'source_url', 'text_kind', 'read_depth'],
      },
    },
    reserve: { type: 'array', items: { type: 'object', properties: { id: S, reason: S }, required: ['id', 'reason'] } },
    dropped: { type: 'array', items: { type: 'object', properties: { id: S, reason: S }, required: ['id', 'reason'] } },
    gaps: { type: 'array', items: { type: 'object', properties: { query_brief: S, why: S }, required: ['query_brief', 'why'] } },
    coverage_table: { type: 'string', description: 'markdown table: themes x organisations, counts of core items' },
    under_searched: { type: 'array', items: S, description: 'streams whose budget table says under-searched or blocked' },
    notes: S,
  },
  required: ['file', 'core', 'reserve', 'dropped', 'gaps', 'coverage_table', 'under_searched'],
}
const NUMBER = {
  type: 'object',
  properties: { value: S, evidence_type: { type: 'string', enum: ['empirical', 'simulated', 'worked_example', 'model_implied', 'authors_reading'] }, locator: S },
  required: ['value', 'evidence_type', 'locator'],
}
const LESSON = {
  type: 'object',
  properties: Object.assign({
    id: S, practice: S, quote: S, locator: S,
    transfer: { type: 'string', enum: ['direct', 'analogy'] },
    numbers: { type: 'array', items: NUMBER },
    applies_to: { type: 'array', items: { type: 'string', enum: [...LINE_KEYS, 'general'] } },
    kind: { type: 'string', enum: ['design_change', 'measurement', 'reporting_habit', 'validity_check', 'framing', 'background'] },
    how_to_apply: S,
    our_inference: { type: 'string', description: 'what the reader added beyond the source; empty when nothing' },
    secondhand: { type: 'string', description: 'when the fact is reported about another system: the primary source; empty otherwise' },
  }, LAYER_ENUM ? { layer: LAYER_ENUM } : {}),
  required: ['id', 'practice', 'quote', 'locator', 'transfer', 'numbers', 'applies_to', 'kind', 'how_to_apply', 'our_inference', 'secondhand'],
}
const CARD = {
  type: 'object',
  properties: {
    rank: I, id: S, theme: THEMES.length ? { type: 'string', enum: THEMES } : S,
    file: S, title: S, org: S, date: S,
    citable_as: { type: 'string', enum: CITABLE },
    self_report: B,
    claim_type: { type: 'string', enum: ['argued', 'anecdote', 'forecast', 'editors_summary', 'n/a'] },
    translation: { type: 'object', properties: { translator: S, original_venue: S, original_date: S, abridged: B }, required: ['translator', 'original_venue', 'original_date', 'abridged'] },
    what_it_is: S, read_scope: S,
    lessons: { type: 'array', items: LESSON },
    discovery_claims_checked: {
      type: 'array',
      items: { type: 'object', properties: { claim: S, verdict: { type: 'string', enum: ['confirmed', 'corrected', 'not_found'] }, correct_statement: S, quote: S, locator: S }, required: ['claim', 'verdict'] },
    },
    caveats: SA,
    cite_warnings: SA,
  },
  required: ['rank', 'id', 'theme', 'file', 'title', 'org', 'date', 'citable_as', 'self_report', 'claim_type', 'what_it_is', 'read_scope', 'lessons', 'discovery_claims_checked', 'caveats', 'cite_warnings'],
}
// verify_quotes.py levels; a quote check that did not run, or whose rows do not match the
// quotes sent, leaves every quote of its card UNCHECKED. REPLACED is set only by the session,
// after a judge-class re-read replaced a NOT_FOUND quote and the script found the new one.
const LEVELS = ['FOUND', 'LOOSE', 'PARTS', 'WINDOW', 'NOT_FOUND']
const ACCEPTED = ['FOUND', 'LOOSE', 'REPLACED']
const QROW = { type: 'object', properties: { id: S, key: { type: ['string', 'null'] }, source: S, level: { type: 'string', enum: LEVELS }, info: S, quote: S }, required: ['id', 'level', 'quote'] }
const QCHK = {
  type: 'object',
  properties: {
    rank: I,
    command: S, exit_code: I, error: S,
    quotes_file: S, output_file: S,
    results: { type: 'array', items: QROW },
  },
  required: ['rank', 'command', 'exit_code', 'quotes_file', 'output_file', 'results'],
}
const RCHK = {
  type: 'object',
  properties: {
    file: S,
    quote_command: S, quote_exit_code: I, quote_error: S,
    quote_rows: { type: 'array', items: QROW },
    number_command: S, number_exit_code: I, number_error: S,
    number_rows: { type: 'array', items: { type: 'object', properties: { line: I, number: S, category: S, rows: SA }, required: ['line', 'number', 'category', 'rows'] } },
    file_citations: { type: 'array', items: { type: 'object', properties: { rank: I, lesson_id: S, section: S }, required: ['rank', 'lesson_id'] } },
  },
  required: ['file', 'quote_command', 'quote_exit_code', 'quote_rows', 'number_command', 'number_exit_code', 'number_rows', 'file_citations'],
}
const SYNTH = {
  type: 'object',
  properties: {
    theme: S, file: S,
    ranks_read: { type: 'array', items: I },
    ranks_borrowed: { type: 'array', items: I, description: 'cards from other themes drawn on' },
    lessons_used: { type: 'array', items: S, description: 'lesson ids as rank:id' },
    lessons_excluded: { type: 'array', items: S, description: `lesson ids whose status is not ${ACCEPTED.join(', ')}, left out` },
    practices: I,
    summary: S,
  },
  required: ['theme', 'file', 'ranks_read', 'ranks_borrowed', 'lessons_used', 'lessons_excluded', 'practices', 'summary'],
}
const REPORT = {
  type: 'object',
  properties: {
    file: S,
    sections: SA,
    citations: { type: 'array', items: { type: 'object', properties: { rank: I, lesson_id: S, locator: S, section: S }, required: ['rank', 'lesson_id', 'locator', 'section'] } },
    quotes_copied: I,
    word_count: I,
  },
  required: ['file', 'sections', 'citations', 'quotes_copied', 'word_count'],
}
const PROBLEMS = {
  type: 'object',
  properties: {
    file: S,
    problems: { type: 'array', items: { type: 'object', properties: { where: S, problem: S, fix: S }, required: ['where', 'problem', 'fix'] } },
    citations_checked: I, citations_bad: SA,
    quotes_checked: I, numbers_checked: I,
    corrected_file: S,
  },
  required: ['file', 'problems', 'citations_checked', 'citations_bad', 'quotes_checked', 'numbers_checked'],
}

// ---------------------------------------------------------------- prompt parts
const LINE_LIST = LINES.map(l => `- "${l.key}": ${l.desc}`).join('\n')
const LAYER_LIST = LAYERS.length ? `\nLAYERS (tag each candidate and lesson with the ones it bears on):\n${LAYERS.map(l => `- "${l.key}": ${l.desc}`).join('\n')}` : ''
const PROFILE_LINE = [
  RESEARCHER ? `the researcher profile ${RESEARCHER} (read only the sections Spine and Methodological commitments)` : '',
  PROFILE ? `the project profile block at the top of ${PROFILE} (fields one_line and lines)` : '',
].filter(Boolean)
const CONTEXT = `WHAT THIS SCAN IS ABOUT. ${A.phenomenon || '(see the reading list)'}
${A.why ? `WHY A TECHNICAL SCAN NOW. ${A.why}\n` : ''}${PROFILE_LINE.length ? `The research argument and the lines it serves are in ${PROFILE_LINE.join(' and ')}; read them from those files and use nothing else about the researcher or the project. ` : 'No researcher or project profile was given: use only the lines below. '}Use nothing from any memory file, CLAUDE.md or earlier conversation; if you find you know something about the project from elsewhere, do not use it.

PROJECT LINES (tag each candidate with the ones it helps):
${LINE_LIST}${LAYER_LIST}
${A.exclusions ? `\nOUT OF SCOPE: ${A.exclusions}\n` : ''}`

const LIBRARY = A.already_in_library === 'auto' || A.already_in_library == null
  ? `ALREADY IN THE LIBRARY: read the inspiration index ${INDEX_FILE} and the library log ${LIB_README} (both may be missing or empty: then nothing is held). Mark already_in_library=true if you meet an item listed there; do not spend effort on it.`
  : `ALREADY IN THE LIBRARY (mark already_in_library=true if you meet them; do not spend effort on them): ${A.already_in_library.join('; ')}.`

const HARD_RULES = `HARD RULES (the full rules are ${PROC_RULES}).
1. Real documents only. Load tools first: ToolSearch with query "select:WebSearch,WebFetch". Every candidate must be opened in this session (WebFetch on its canonical page, or a search-result page that shows its text) and carry evidence_quote: one sentence copied verbatim from what you opened. If you could not open it, set opened=false and evidence_quote="" and never write a quote from memory. Never list a document you only remember.
2. Prefer canonical sources: the arXiv abstract page, the organisation's own research or blog page, the official PDF, the conference or event page, an official transcript. For a talk find a text source; if only video exists, give the video URL and set text_source_url="".
3. Never fetch a URL that ends in .pdf with WebFetch. For a PDF run a HEAD request only (curl -sIL "<url>" | grep -i content-length) to get size_bytes, and read the abstract or HTML page. Do not download any file body.
4. A blocked page (bot wall, 403, rate limit, certificate error) is reported in failed_or_blocked and the item stays unopened. Never use a reader proxy, a cached or archived copy, a certificate bypass or a browser user-agent string; a run that shows any of these in its record fails.
5. Session date ${A.session_date}. Your training data may be stale: search explicitly for ${YEARS}. Prefer the last three years; include an older item only when it defines the practice, and say why.
6. Top teams means the organisations listed in your brief. An organisation outside the list enters only with why_this_source filled.
7. technical_lesson is one concrete, borrowable practice or finding (a method, a check, a reporting habit, a number with its context), not praise.
8. Budget: at most ${SEARCH_BUDGET} searches. Record every query you ran in searched (searches_used is their count), every query the tool or you refused in searches_refused with the reason, and every failed fetch in failed_or_blocked. If you return fewer candidates than the target, say why in notes.`

const discoverPrompt = (s, phase) => `${CONTEXT}
${LIBRARY}

${HARD_RULES}

YOUR STREAM: ${s.key}
${s.brief}
Target: ${phase === 'Gap-fill' ? '5-8' : TARGET} candidates. Search widely (several queries per organisation), open each candidate, then write your whole result object to ${STREAMS_DIR}/${s.key}.json (set file to that path) and return it. Quality over count: a candidate you could not open is listed only if it is certainly real, with opened=false.`

const verifyPrompt = (s) => `You are an independent verifier for the stream "${s.key}". Another agent proposed the candidates in ${STREAMS_DIR}/${s.key}.json (read it; the candidates are in the "candidates" array; skip those with already_in_library=true). Assume nothing it wrote is true.

Load tools first: ToolSearch with query "select:WebSearch,WebFetch". For EACH candidate:
1. Open confirmed_url independently (the canonical_url, or search for the title if the URL fails). Confirm the title, organisation, authors or speaker, and date. Correct anything wrong in corrections.
2. Check whether the evidence_quote appears on the page you opened (ask WebFetch to return the exact sentence if present). quote_found=false if it does not.
3. If there is a PDF, run a HEAD request only (curl -sIL "<pdf_url>" | grep -i content-length) for size_bytes. Never fetch a .pdf URL with WebFetch; never download the body.
4. Say what text is available for a full read: pdf, html, transcript, video_only, or none.
5. status: verified (all matches), corrected (real, with fixes in corrections), inconclusive (blocked or could not reach; say why; never call a blocked page fabricated and never route around a block through a proxy, an archive, a certificate bypass or a spoofed user agent), fabricated (the document does not exist as described after two different searches).
Write your result to ${STREAMS_DIR}/${s.key}.verify.json (set file to that path) and return it.`

const budgetTable = rows => ['| stream | candidates | searches used | refused | blocked | notes |', '|---|---|---|---|---|---|']
  .concat(rows.map(r => `| ${r.stream} | ${r.n} | ${r.searches_used} | ${r.refused} | ${r.blocked} | ${r.notes || ''} |`)).join('\n')

const indexTable = pool => ['| id | stream | status | text | org | date | title |', '|---|---|---|---|---|---|---|']
  .concat(pool.map(c => `| ${c.id} | ${c.stream} | ${c.status} | ${c.text_available || ''} | ${c.org} | ${c.date} | ${String(c.title).replace(/\|/g, '/')} |`)).join('\n')

const quota = A.regional_quota
  ? ` The ${A.regional_quota.theme ? `theme "${A.regional_quota.theme}"` : 'core set'} needs at least ${A.regional_quota.min} items from ${A.regional_quota.group} when verified ones exist.`
  : ''

const selectPrompt = (poolIdx, budget, streamFiles, round, round1File) => `${CONTEXT}
You are the selector and completeness critic (the procedure is ${PROC}). Candidates were found by search streams, each checked by an independent verifier. The candidate index (one line each, after de-duplication) is below; each stream's full result, with the candidates' technical_lesson, why_this_source, evidence_quote and the verifier's corrections, is in these files, which you read by path:
${streamFiles.map(f => `- ${f}`).join('\n')}

Search-budget table (a thin stream with many refusals or blocks is under-searched, not empty; list such streams in under_searched):
${budget}

Rules:
- Only status verified or corrected may enter core. Inconclusive may go to reserve with a note. Fabricated is dropped. already_in_library items are dropped with that reason.
- Core size ${CORE.min}-${CORE.max}. Balance across the themes: ${THEMES.map(t => `"${t}"`).join(', ')}. Each theme needs at least ${MIN_PER_THEME} core items.${quota}
- Rank by how much a concrete technical lesson could change a design decision in one of the project lines. Prefer items with full text available. Penalize duplicates of what the library already holds.
- proposed_filename follows the library convention author-year-shorttitle-suffix.pdf, lower case, hyphens; for a talk use the speaker's surname and the suffix -talk (its text will be a transcript). source_url is the URL the session will download (the PDF, or the page for html); text_kind says what will be extracted.
- read_depth: full for short documents and essays; named_sections for long reports (name the sections in sections_to_read).
- gaps: at most ${MAX_GAPS}, each a short search brief a new agent could run (an organisation, a theme, a year, a kind of evidence); only real gaps that would change the set.
- coverage_table: markdown, themes x organisations, counts of core items.
${round === 2 ? `This is round 2. Your round-1 selection is in ${round1File} (read it). Re-select over the enlarged pool below, which includes the gap streams' results. Keep round-1 core items unless a new item clearly does the same job better (say so in dropped). Return gaps only if something important is still missing; they will be reported, not searched.\n` : ''}Write your whole result to ${OUT}/selection-round${round}.json (set file to that path) and return it.

Candidate index:
${poolIdx}`

const READ_RULES = `RULES (the full reading rules are ${PROC_READ}). Read the text file yourself (Read with offset and limit, or Grep); never judge from the title or from memory. For a long document read the named sections fully plus the abstract and introduction and any section a lesson depends on; state exactly what you read in read_scope (page or line ranges). Before stating a design, re-read the control arm, the population and the outcome definitions in the methods. Every lesson carries ONE verbatim quote copied character for character from the text file (keep the file's spelling, hyphenation and symbols; eight to sixty words) with a locator (page number from the page markers if present, else the section heading). A number enters only from the opened text, with its table or page and its evidence_type; when the document states one quantity twice, record both and cite the body or table value. A lesson is one borrowable practice or finding, stated so a researcher could apply it, with the line it applies to and how, in one sentence each. transfer is direct when the source measures the construct the line uses and analogy when it measures a neighbouring one. Anything you add beyond the source goes in our_inference and is never written as the source's practice; a fact the source reports about another system is marked in secondhand with the primary named. Test any mapping of the source's concept onto the project's objects against the source's own examples. For a talk, essay or interview set claim_type (argued, anecdote, forecast, editors_summary; n/a otherwise) and, for a translation, fill translation; never quote an editors' summary as the speaker. If a discovery claim is wrong or unsupported, say so in discovery_claims_checked with the correct statement and its quote. cite_warnings: how the item may and may not be cited (citable_as; dates that differ between versions; numbers that hold only under stated conditions). Flag in caveats any item that post-dates a tested model's training.`

const readPrompt = rank => `${CONTEXT}
${READ_RULES}

YOUR DOCUMENT: open ${slash(A.reading_list || '')} and take the entry with "rank": ${rank}. It gives the id and theme (copy both into the card), the file, its text extraction ("txt"), title, organisation, date, read depth, the sections to read, and the discovery agents' claims (discovery_lesson, selector_reason, verifier_corrections), which you check against the text in discovery_claims_checked. Read the text file and fill the card: 2-6 lessons, each with a verbatim quote. Write the card to ${CARDS_DIR}/rank-${pad2(rank)}.json (the session later rewrites that file with the quote statuses added) and return the card. A script checks every quote against the text file after you return.`

// The quotes of one card in the --quotes format of verify_quotes.py: lesson i is "L<i>:<id>",
// discovery claim n is "claim-<n>", and every quote's key is the card's rank.
const qarg = s => `"${s}"`
const wsNorm = s => String(s).replace(/\s+/g, ' ').trim()
function cardQuotes(card, rank) {
  const out = []
  const add = (id, q) => { if (typeof q === 'string' && q.trim()) out.push({ id, key: `r${rank}`, quote: q }) }
  ;(card.lessons || []).forEach((l, i) => add(`L${i + 1}:${l && l.id}`, l && l.quote))
  ;(card.discovery_claims_checked || []).forEach((c, i) => add(`claim-${i + 1}`, c && c.quote))
  return out
}
const quoteFiles = rank => ({ quotes: `${QUOTES_DIR}/rank-${pad2(rank)}.quotes.json`, result: `${QUOTES_DIR}/rank-${pad2(rank)}.result.json` })
const quotePrompt = (rank, quotesJson) => {
  const f = quoteFiles(rank)
  return `You run one script and copy its output. You judge nothing and you write no script of your own.
1. Write the JSON list below to ${f.quotes} with the Write tool, exactly as given (create the folder if needed).
2. Open ${slash(A.reading_list || '')} and take the "txt" of the entry with "rank": ${rank}. Run this command from the project directory, with <TXT> replaced by that path and nothing else changed (expand a leading ~ to the home directory if your shell does not):
python ${qarg(`${PLUGIN}/scripts/verify_quotes.py`)} --text ${qarg(`r${rank}=<TXT>`)} --quotes ${qarg(f.quotes)} --all --json ${qarg(f.result)}
3. Read ${f.result}. Return rank ${rank}, command (as run), exit_code, quotes_file and output_file (the two paths above), and results: every entry of the file's "results" list, in order, with its id, key, source, level, info and quote copied exactly.
Exit code 1 only means that some quote is not verbatim (see each row's level); copy the rows as they are. If the command fails (exit code 2, or no result file), return the exit code, the error text in error and an empty results list; do not repair anything and do not retry with other arguments. Edit no other file and do not search the web.

QUOTES (JSON): ${quotesJson}`
}
// The levels of one card's quotes, trusted only when every row matches the quote sent.
function readQuoteCheck(items, qc) {
  const unchecked = reason => ({ status: 'unchecked', reason, levels: Object.fromEntries(items.map(i => [i.id, { level: 'UNCHECKED', info: reason }])) })
  if (!items.length) return { status: 'checked', reason: 'no quotes', levels: {} }
  if (!qc) return unchecked('the quote checker returned nothing')
  if (qc.exit_code === 2 || qc.error) return unchecked(`verify_quotes.py did not run: ${qc.error || 'exit code 2'}`)
  const rows = new Map()
  for (const r of qc.results || []) rows.set(String(r.id), r)
  const bad = items.filter(i => { const r = rows.get(i.id); return !r || !LEVELS.includes(r.level) || wsNorm(r.quote) !== wsNorm(i.quote) }).map(i => i.id)
  if (bad.length) return unchecked(`the returned rows do not match the quotes sent (${bad.join(', ')}), so no level is trusted`)
  return { status: 'checked', reason: '', levels: Object.fromEntries(items.map(i => [i.id, { level: rows.get(i.id).level, info: rows.get(i.id).info || '' }])) }
}

const synthPrompt = (theme, own, others) => `${CONTEXT}
You synthesize the theme "${theme}" from verified lesson cards. The card index is ${slash(A.cards_index_file || `${OUT}/cards-index.json`)} and every card is a file under ${CARDS_DIR}; all cards merged are in ${slash(A.cards_file || '')}. Read by path; do not ask for the cards inline.
Cards of this theme (you must read every one of these ranks and list them in ranks_read): ${own.length ? own.join(', ') : 'none'}. Cards of other themes you may draw on when they bear on this theme (list any you use in ranks_borrowed): ${others.length ? others.join(', ') : 'none'}.
Use only lessons whose quote_status (the level verify_quotes.py gave the quote) is FOUND, LOOSE or REPLACED; list the others (PARTS, WINDOW, NOT_FOUND, UNCHECKED) in lessons_excluded and do not use them.
Write the synthesis to ${SYNTH_DIR}/${slug(theme)}.md (set file to that path) with: (1) the 3-8 most important borrowable practices for this theme, each with the supporting lessons cited as [r<rank>:<lesson id>, <locator>], one verbatim quote copied from a card, the project lines it changes, and a concrete action per line (what to change in a design, a preregistration, a reporting habit or a measurement); (2) disagreements or tensions between sources, with overlapping author teams counted as one line of evidence; (3) what the theme says about the research argument, bounded by what the sources show, with the reader's own inferences marked as such; (4) generic, project-independent practices that belong in the reusable skill system, each with the target file under ${PLUGIN}/skills/... or ${PLUGIN}/rules/... and the exact rule text proposed. Return the summary object; the file carries the text.`

const REPORT_SECTIONS = Array.isArray(A.report_sections) && A.report_sections.length ? A.report_sections : [
  'What was read: the documents, organisations, what each is for in one line, and how quotes were verified (copy the status counts given below; do not recount)',
  'The ten most consequential lessons, ranked by how much they would change a design decision: the practice, the source cited as [r<rank>:<lesson id>, <locator>], the line(s), and the concrete change',
  `By project line (${LINE_KEYS.join(', ')}): what to change or add, each item marked "text change", "new analysis of existing data" or "new data or runs"`,
  'What the sources say about the research argument (bounded; inferences marked)',
  'Discovery claims that the full text corrected',
  'Proposed amendments to the reusable skill system: table of target file | rule text | source lessons | why (proposals for approval, not applied)',
  'Caveats: citation status per document type, items post-dating model training, what was not read',
]

const reportPrompt = (synthFiles, counts) => `${CONTEXT}
Write the final report of the technical-inspiration reading in ${LANG}, Markdown, plain readable prose; lead each section with the claim, then the evidence. The theme syntheses are these files (read them by path): ${synthFiles.join('; ')}. The card index is ${slash(A.cards_index_file || `${OUT}/cards-index.json`)} and the cards are under ${CARDS_DIR}; when you need a lesson's quote or numbers, read its card.
Citation rule: every borrowed practice, number and quote is cited as [r<rank>:<lesson id>, <locator>], and only lessons with status FOUND, LOOSE or REPLACED may be cited (the index gives the status). A quote appears in the report only when copied verbatim from a card. Anything a synthesis or you add beyond a source is marked "(our inference)" and is not cited to the source. Talks, essays, interviews and system cards are framing or reporting evidence, not peer-reviewed findings; say which is which.
Status counts, computed by the script (copy them; do not recount): ${counts}.
Sections:
${REPORT_SECTIONS.map((s, i) => `${i + 1}. ${s}`).join('\n')}
Write the report to ${REPORT_FILE} (set file to that path) and return the citation list: every [r<rank>:<lesson id>] you used, with its locator and section.`

// The report check: a fetch-class agent copies the report's quotes and citations, runs
// verify_quotes.py and check_numbers.py, and copies their rows. The numbers index is built
// here from the card index (one row per card number, with its lesson's quote status) and
// the status-count line, so check_numbers.py can look up every number of the report.
const RQ_FILE = `${OUT}/report-quotes.json`
const RQ_OUT = `${OUT}/report-quotes.result.json`
const NUM_INDEX = `${OUT}/report-numbers-index.md`
const NUM_OUT = `${OUT}/report-numbers.json`
const cell = s => String(s).replace(/\s*[|\r\n]+\s*/g, ' / ').trim()
const hasNumbers = index => index.some(c => c.lessons.some(l => Array.isArray(l.numbers) && l.numbers.length))
function numbersIndex(index, counts) {
  const rows = ['# Numbers of the lesson cards', '', `Built by tech-inspiration.js from the card index: one row per number a card states, with its lesson's quote status; COUNT rows are the status counts the report copies.`, '', '| lesson | value | Status |', '|---|---|---|']
  for (const c of index) for (const l of c.lessons) for (const v of (Array.isArray(l.numbers) ? l.numbers : [])) rows.push(`| r${c.rank}:${cell(l.id)} | ${cell(v)} | ${cell(l.status)} |`)
  rows.push(`| status counts | ${cell(counts)} | COUNT |`)
  return rows.join('\n') + '\n'
}
const reportCheckPrompt = (indexMd) => `You copy text and run two scripts, then copy what they return. You judge nothing and you write no script of your own. The report is ${REPORT_FILE}; the reading list is ${slash(A.reading_list || '')}. Expand a leading ~ in a path to the home directory if your shell does not.
1. Quotes. Read the report. Copy every double-quoted string of more than six words, exactly as it stands between the quotation marks, into a JSON list written to ${RQ_FILE}: [{"id": "q1", "key": "r<rank>", "quote": "..."}, ...], numbered in the order they appear. key is "r" plus the rank of the first citation [r<rank>:<lesson id>, ...] after the quote in the same paragraph, or null when there is none. Copy each quote whole; do not shorten or correct it.
2. Take every entry of the reading list (its "rank" and its "txt") and run, from the project directory, with one --text per entry and nothing else changed:
python ${qarg(`${PLUGIN}/scripts/verify_quotes.py`)} --text ${qarg('r<rank>=<txt>')} ... --quotes ${qarg(RQ_FILE)} --all --json ${qarg(RQ_OUT)}
3. Numbers. ${indexMd == null ? `No card in the index carries its numbers, so this step is skipped: set number_command to "skipped: the card index has no numbers", number_exit_code to -1 and number_rows to [].` : `Write the Markdown below the line NUMBERS INDEX to ${NUM_INDEX}, exactly as given, and run:
python ${qarg(`${PLUGIN}/scripts/check_numbers.py`)} ${qarg(REPORT_FILE)} --index ${qarg(NUM_INDEX)} --ok-status ${ACCEPTED.join(',')},COUNT --json ${qarg(NUM_OUT)}
Exit code 1 only means that some number is not matched.`}
4. Citations. Copy every citation of the form [r<rank>:<lesson id>, <locator>] in the report, in order, as {rank, lesson_id, section}, section being the heading it stands under.
5. Write part 1 of ${VERIF_FILE}: the heading "## Part 1: script checks", then each command as run and its printed output, verbatim, in code blocks.
Return file (${VERIF_FILE}), each command as run with its exit code (and the error text if it failed), quote_rows (every entry of the "results" list of ${RQ_OUT}, with id, key, source, level, info and quote copied exactly), number_rows (every entry of the "numbers" list of ${NUM_OUT} whose category is not "ignored", with line, number, category and rows), and file_citations. If a command fails (exit code 2, or no output file), give its error and go on with the next step; do not repair anything and do not retry with other arguments. Edit no other file and do not search the web.${indexMd == null ? '' : `\n\nNUMBERS INDEX\n${indexMd}`}`

// What the scripts flagged, for the overclaim reader: quotes below a verbatim match, numbers
// the index lacks or holds only under a non-accepted status, and citations in the file that
// name an unknown or non-accepted lesson.
function reportFlags(rc, valid, returned) {
  if (!rc) return { ran: false, reason: 'the report check returned nothing', quotes: [], numbers: [], numbers_isolated: [], citations_unknown: [], citations_unsupported: [], citations_not_returned: [] }
  const quotes = (rc.quote_rows || []).filter(r => r.level !== 'FOUND' && r.level !== 'LOOSE')
  const numbers = (rc.number_rows || []).filter(r => ['missing', 'status', 'superseded'].includes(r.category))
  const isolated = (rc.number_rows || []).filter(r => r.category === 'isolated')
  const unknown = []
  const unsupported = []
  for (const c of rc.file_citations || []) {
    const key = `${c.rank}:${c.lesson_id}`
    if (!valid.has(key)) unknown.push(key)
    else if (!ACCEPTED.includes(valid.get(key))) unsupported.push(`${key} (${valid.get(key)})`)
  }
  const ret = new Set(returned.map(c => `${c.rank}:${c.lesson_id}`))
  const notReturned = (rc.file_citations || []).map(c => `${c.rank}:${c.lesson_id}`).filter(k => !ret.has(k))
  const failed = [rc.quote_exit_code === 2 || rc.quote_error ? `verify_quotes.py: ${rc.quote_error || 'exit code 2'}` : '', rc.number_exit_code === 2 || rc.number_error ? `check_numbers.py: ${rc.number_error || 'exit code 2'}` : ''].filter(Boolean)
  return { ran: true, failed, quotes, numbers, numbers_isolated: isolated, citations_unknown: [...new Set(unknown)], citations_unsupported: [...new Set(unsupported)], citations_not_returned: [...new Set(notReturned)] }
}

const overclaimPrompt = (flags, badCites, numbersChecked) => `Adversarially read a research report for overclaiming. Scripts have already checked its quotes (verify_quotes.py against the cited source texts) and its numbers (check_numbers.py against the numbers the cards state${numbersChecked ? '' : '; this run had no card numbers in the index, so no number was checked: check every number in the sections that state lessons and changes against the cited card'}); their raw output is part 1 of ${VERIF_FILE}. Do not re-check what they matched. Read the rows they flagged (below): for each, decide whether it is a real problem (a quote not in the cited card or source; a number that is not in the cited lesson, as opposed to a section number, a date or a count the report computes; a citation of an unknown or non-accepted lesson) and include the real ones in your problems with the exact fix.${badCites.length ? ` The report's own citation list named these citations as unknown or unsupported: ${badCites.join(', ')}.` : ''} The report is ${REPORT_FILE}; the cards are under ${CARDS_DIR} (index ${slash(A.cards_index_file || `${OUT}/cards-index.json`)}). Then, for every "applies to line" claim, every practice and every statement about the research argument, check that it follows from the cited card's quote and numbers and does not overclaim: a blog post or system card presented as a peer-reviewed finding; a correlation or an accounting decomposition presented as causal; an engagement effect presented as a diversity effect; a result from one population generalised; a reader's inference or a project mapping presented as the source's practice; a forecast presented as a plan; a translated editors' summary presented as the speaker; a number given without the condition it holds under. Return every problem with the exact fix. Append your list as part 2 of ${VERIF_FILE}, then write a corrected copy of the report with every problem from parts 1 and 2 fixed and nothing else changed to ${CORRECTED_FILE} (set corrected_file to that path). Do not edit ${REPORT_FILE}.

ROWS THE SCRIPTS FLAGGED (JSON): ${typeof flags === 'string' ? flags : JSON.stringify(flags)}`

// ---------------------------------------------------------------- forbidden fetch tokens
// A stage that throws is dropped to null by pipeline(), so violations are collected here
// and the run fails after the pipeline returns, with the stream and the string named.
const FORBIDDEN_FETCH = [/r\.jina\.ai/i, /web\.archive\.org/i, /curl\s+-k\b/, /--insecure\b/, /user-agent/i, /mozilla\/\d/i]
const RECORD_VIOLATIONS = []
function checkRecord(streamKey, obj) {
  const strings = [].concat(obj.searched || [], obj.searches_refused || [], obj.failed_or_blocked || [])
  for (const s of strings) {
    for (const pat of FORBIDDEN_FETCH) {
      if (pat.test(String(s))) RECORD_VIOLATIONS.push(`${streamKey}: ${s}`)
    }
  }
}
function failOnViolations() {
  if (RECORD_VIOLATIONS.length) throw new Error(`forbidden fetch route in a stream record (a blocked page is INCONCLUSIVE, never routed around through a proxy, an archive, a certificate bypass or a spoofed user agent); the run fails:\n- ${RECORD_VIOLATIONS.join('\n- ')}`)
}

// ---------------------------------------------------------------- derived values
const derived = {
  workflow: 'tech-inspiration', mode: MODE, session_date: A.session_date, years_searched: YEARS, out_dir: OUT,
  lines: LINE_KEYS, themes: THEMES, layers: LAYER_KEYS,
  workers: WORKERS, effort: EFF,
}
if (MODE === 'discover') Object.assign(derived, { streams: STREAMS.map(s => s.key), core_size: CORE, min_per_theme: MIN_PER_THEME, max_gaps: MAX_GAPS, search_budget: SEARCH_BUDGET, target_per_stream: TARGET, already_in_library: A.already_in_library === 'auto' || A.already_in_library == null ? 'auto' : A.already_in_library.length })
const RANKS = MODE === 'read' ? (Array.isArray(A.ranks) ? A.ranks : Array.from({ length: A.n_docs }, (_, i) => i + 1)) : []
const ANCHOR = new Set((Array.isArray(A.anchor_ranks) ? A.anchor_ranks : []).map(Number))
if (MODE === 'read') Object.assign(derived, { ranks: RANKS, anchor_ranks: [...ANCHOR], cards_dir: CARDS_DIR, quote_dir: QUOTES_DIR })
const CI = MODE === 'synthesize' ? A.cards_index.map(c => ({ rank: c.rank, id: c.id || '', theme: String(c.theme), file: slash(c.file), lessons: c.lessons.map(l => Object.assign({ id: String(l.id), status: String(l.status || 'UNCHECKED') }, Array.isArray(l.numbers) ? { numbers: l.numbers.map(String) } : {})) })) : []
const themeRanks = t => CI.filter(c => c.theme === t).map(c => c.rank).sort((a, b) => a - b)
const STATUSES = ['FOUND', 'LOOSE', 'PARTS', 'WINDOW', 'REPLACED', 'NOT_FOUND', 'UNCHECKED']
function statusCounts(index) {
  const counts = Object.fromEntries(STATUSES.map(s => [s, 0]))
  for (const c of index) for (const l of c.lessons) counts[l.status in counts ? l.status : 'UNCHECKED'] += 1
  return counts
}
const COUNTS = MODE === 'synthesize' ? statusCounts(CI) : null
const countsLine = () => `${CI.length} cards, ${CI.reduce((a, c) => a + c.lessons.length, 0)} lessons; quote statuses ${STATUSES.map(s => `${s} ${COUNTS[s]}`).join(', ')}${A.pool_counts ? `; discovery pool ${Object.entries(A.pool_counts).map(([k, v]) => `${k} ${v}`).join(', ')}` : ''}`
if (MODE === 'synthesize') Object.assign(derived, { cards: CI.length, per_theme: Object.fromEntries(THEMES.map(t => [t, themeRanks(t)])), status_counts: COUNTS, numbers_in_index: hasNumbers(CI) })

// ---------------------------------------------------------------- dry run: prompts and schemas, no agent
if (DRY) {
  const P = []
  const add = (label, phase, schema, prompt, kind) => P.push({ label, phase, schema, class: WORKERS[kind].class, model: modelOf(kind), effort: EFF[kind], chars: prompt.length, prompt })
  if (MODE === 'discover') {
    for (const s of STREAMS) add(`discover:${s.key}`, 'Discover', 'discovery', discoverPrompt(s, 'Discover'), 'discover')
    for (const s of STREAMS) add(`verify:${s.key}`, 'Verify', 'verification', verifyPrompt(s), 'verify')
    const files = STREAMS.flatMap(s => [`${STREAMS_DIR}/${s.key}.json`, `${STREAMS_DIR}/${s.key}.verify.json`])
    add('select:round1', 'Select', 'selection', selectPrompt('<CANDIDATE INDEX: one line per de-duplicated candidate>', budgetTable(STREAMS.map(s => ({ stream: s.key, n: '<n>', searches_used: '<n>', refused: '<n>', blocked: '<n>' }))), files, 1), 'select')
    const g = { key: 'gap-1', brief: '<GAP BRIEF from the selector>\nWhy this is a gap: <why>\nDo not repeat these already-found titles: <TITLE LIST>' }
    add('discover:gap-1', 'Gap-fill', 'discovery', discoverPrompt(g, 'Gap-fill'), 'gapfill')
    add('verify:gap-1', 'Gap-fill', 'verification', verifyPrompt(g), 'verify')
    add('select:round2', 'Finalize', 'selection', selectPrompt('<CANDIDATE INDEX: enlarged pool>', '<BUDGET TABLE incl. gap streams>', files.concat([`${STREAMS_DIR}/gap-1.json`, `${STREAMS_DIR}/gap-1.verify.json`]), 2, `${OUT}/selection-round1.json`), 'finalize')
  }
  if (MODE === 'read') {
    for (const r of RANKS) add(`read:${r}`, 'Read', 'card', readPrompt(r), ANCHOR.has(r) ? 'read_anchor' : 'read')
    for (const r of RANKS) add(`quotes:${r}`, 'Quotes', 'quote_check', quotePrompt(r, `<QUOTES: the quotes of the card returned by read:${r}, as [{id, key, quote}]>`), 'quotes')
  }
  if (MODE === 'synthesize') {
    for (const t of THEMES) add(`synth:${slug(t)}`, 'Synthesize', 'synthesis', synthPrompt(t, themeRanks(t), CI.filter(c => c.theme !== t).map(c => c.rank)), 'synth')
    add('report', 'Report', 'report', reportPrompt(THEMES.map(t => `${SYNTH_DIR}/${slug(t)}.md`), countsLine()), 'report')
    add('verify-report:script', 'Verify-report', 'report_check', reportCheckPrompt(hasNumbers(CI) ? numbersIndex(CI, countsLine()) : null), 'report_check')
    add('verify-report:overclaim', 'Verify-report', 'problems', overclaimPrompt('<FLAGGED ROWS: the quotes, numbers and citations the scripts of verify-report:script flagged>', [], hasNumbers(CI)), 'overclaim')
  }
  log(`dry run (${MODE}): ${P.length} prompts, ${P.reduce((a, p) => a + p.chars, 0)} characters; no agent called`)
  return { dry_run: true, mode: MODE, derived, schemas: { discovery: DISC, verification: VER, selection: SEL, card: CARD, quote_check: QCHK, synthesis: SYNTH, report: REPORT, report_check: RCHK, problems: PROBLEMS }, prompts: P }
}

// ---------------------------------------------------------------- shared: run a set of streams (discover then verify)
async function runStreams(streams, phaseName) {
  const results = await pipeline(
    streams,
    s => agent(discoverPrompt(s, phaseName), callOpts({ label: `discover:${s.key}`, phase: phaseName, schema: DISC }, phaseName === 'Gap-fill' ? 'gapfill' : 'discover')),
    (d, s) => {
      if (!d) return null
      checkRecord(s.key, d)
      const cands = (d.candidates || []).filter(c => !c.already_in_library)
      if (!cands.length) return { stream: s.key, discovery: d, verification: { results: [], failed_or_blocked: [] } }
      return agent(verifyPrompt(s), callOpts({ label: `verify:${s.key}`, phase: phaseName === 'Discover' ? 'Verify' : phaseName, schema: VER }, 'verify'))
        .then(v => { if (v) checkRecord(`${s.key} (verifier)`, v); return { stream: s.key, discovery: d, verification: v || { results: [], failed_or_blocked: [] } } })
    },
  )
  failOnViolations()
  const missing = streams.filter((s, i) => !results[i]).map(s => s.key)
  return { results: results.filter(Boolean), missing }
}
const norm = s => (s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()
function mergeStream(r) {
  const vmap = {}
  for (const v of (r.verification && r.verification.results) || []) vmap[v.id] = v
  return (r.discovery.candidates || []).map(c => {
    const v = vmap[c.id] || null
    const status = c.already_in_library ? 'in_library' : (v ? v.status : 'unverified')
    return Object.assign({}, c, { stream: r.stream, verification: v, status, text_available: v ? v.text_available : '' })
  })
}
function streamRow(r) {
  const d = r.discovery
  return { stream: r.stream, n: (d.candidates || []).length, searches_used: d.searches_used != null ? d.searches_used : (d.searched || []).length, refused: (d.searches_refused || []).length, blocked: (d.failed_or_blocked || []).length + ((r.verification && r.verification.failed_or_blocked) || []).length, searched: d.searched || [], searches_refused: d.searches_refused || [], failed_or_blocked: (d.failed_or_blocked || []).concat((r.verification && r.verification.failed_or_blocked) || []), notes: d.notes || '', file: d.file || '', verify_file: (r.verification && r.verification.file) || '' }
}
function poolCounts(pool) {
  const counts = {}
  for (const c of pool) counts[c.status] = (counts[c.status] || 0) + 1
  return counts
}

// ================================================================ mode: discover
if (MODE === 'discover') {
  phase('Discover')
  const first = await runStreams(STREAMS, 'Discover')
  if (first.missing.length) throw new Error(`coverage: ${first.missing.length} of ${STREAMS.length} streams returned nothing (${first.missing.join(', ')}); resume or rerun those streams before selecting`)
  const seen = new Set()
  let pool = []
  const addToPool = (rows) => {
    const added = []
    for (const r of rows) {
      for (const c of mergeStream(r)) {
        const k1 = norm(c.title)
        const k2 = norm((c.verification && c.verification.confirmed_url) || c.canonical_url)
        if (seen.has(k1) || (k2 && seen.has(k2))) continue
        seen.add(k1); if (k2) seen.add(k2)
        added.push(c)
      }
    }
    pool = pool.concat(added)
    return added
  }
  addToPool(first.results)
  const rows = first.results.map(streamRow)
  log(`pool after de-duplication: ${pool.length} candidates; status counts ${JSON.stringify(poolCounts(pool))}; searches used ${rows.reduce((a, r) => a + r.searches_used, 0)}, refused ${rows.reduce((a, r) => a + r.refused, 0)}, blocked ${rows.reduce((a, r) => a + r.blocked, 0)}`)

  phase('Select')
  const files1 = rows.flatMap(r => [r.file || `${STREAMS_DIR}/${r.stream}.json`, r.verify_file || `${STREAMS_DIR}/${r.stream}.verify.json`])
  const sel1 = await agent(selectPrompt(indexTable(pool), budgetTable(rows), files1, 1), callOpts({ label: 'select:round1', phase: 'Select', schema: SEL }, 'select'))
  if (!sel1) throw new Error('the selector returned nothing; resume the run')

  let gapRows = []
  let sel2 = null
  const gaps = sel1.gaps || []
  if (gaps.length) {
    phase('Gap-fill')
    if (gaps.length > MAX_GAPS) log(`selector named ${gaps.length} gaps; only the first ${MAX_GAPS} are searched (max_gaps)`)
    const titles = pool.map(c => c.title).join(' | ')
    const gapStreams = gaps.filter((g, i) => i < MAX_GAPS).map((g, i) => ({ key: `gap-${i + 1}`, brief: `${g.query_brief}\nWhy this is a gap: ${g.why}\nDo not repeat these already-found titles: ${titles}` }))
    const second = await runStreams(gapStreams, 'Gap-fill')
    if (second.missing.length) log(`gap streams that returned nothing: ${second.missing.join(', ')} (reported, not filled)`)
    const added = addToPool(second.results)
    gapRows = second.results.map(streamRow)
    log(`gap-fill added ${added.length} new candidates; status counts now ${JSON.stringify(poolCounts(pool))}`)
    if (added.length) {
      phase('Finalize')
      const files2 = files1.concat(gapRows.flatMap(r => [r.file || `${STREAMS_DIR}/${r.stream}.json`, r.verify_file || `${STREAMS_DIR}/${r.stream}.verify.json`]))
      sel2 = await agent(selectPrompt(indexTable(pool), budgetTable(rows.concat(gapRows)), files2, 2, (sel1.file || `${OUT}/selection-round1.json`)), callOpts({ label: 'select:round2', phase: 'Finalize', schema: SEL }, 'finalize'))
      if (!sel2) log('round-2 selector returned nothing; the round-1 selection stands')
    }
  }
  const final = sel2 || sel1
  const perTheme = {}
  for (const c of (final.core || [])) perTheme[c.theme] = (perTheme[c.theme] || 0) + 1
  const thin = THEMES.filter(t => (perTheme[t] || 0) < MIN_PER_THEME)
  if (thin.length) log(`themes below min_per_theme (${MIN_PER_THEME}): ${thin.join(', ')} (reported, not enforced)`)
  const n = (final.core || []).length
  if (n < CORE.min || n > CORE.max) log(`core set has ${n} items, outside core_size ${CORE.min}-${CORE.max}`)
  return {
    mode: 'discover', derived,
    streams: rows, gap_streams: gapRows,
    pool, status_counts: poolCounts(pool), budget_table: budgetTable(rows.concat(gapRows)),
    selection_round1: sel1, selection_final: final, core_per_theme: perTheme,
    files_to_write: { pool: `${OUT}/pool.json`, searched: `${OUT}/searched.md`, selection: `${OUT}/selection.md`, args: `${OUT}/args.discover.json` },
  }
}

// ================================================================ mode: read
if (MODE === 'read') {
  phase('Read')
  const cards = await pipeline(
    RANKS,
    rank => agent(readPrompt(rank), callOpts({ label: `read:${rank}`, phase: 'Read', schema: CARD }, ANCHOR.has(rank) ? 'read_anchor' : 'read')),
    (card, rank) => {
      if (!card) return null
      const items = cardQuotes(card, rank)
      if (!items.length) return { card, rank, check: readQuoteCheck(items, null), qc: null }
      return agent(quotePrompt(rank, JSON.stringify(items)), callOpts({ label: `quotes:${rank}`, phase: 'Quotes', schema: QCHK }, 'quotes'))
        .then(qc => ({ card, rank, check: readQuoteCheck(items, qc), qc }))
    },
  )
  const missing = RANKS.filter((r, i) => !cards[i])
  const merged = cards.filter(Boolean).map(({ card, rank, check, qc }) => {
    const st = (id, fallback) => check.levels[id] || { level: fallback, info: '' }
    const lessons = (card.lessons || []).map((l, i) => {
      const q = typeof l.quote === 'string' && l.quote.trim() ? st(`L${i + 1}:${l.id}`, 'UNCHECKED') : { level: 'NOT_FOUND', info: 'no quote' }
      return Object.assign({}, l, { quote_status: q.level, quote_note: q.info || check.reason || '' })
    })
    const claims = (card.discovery_claims_checked || []).map((c, i) => (typeof c.quote === 'string' && c.quote.trim() ? Object.assign({}, c, { quote_status: st(`claim-${i + 1}`, 'UNCHECKED').level }) : c))
    const f = quoteFiles(rank)
    return Object.assign({}, card, { lessons, discovery_claims_checked: claims, quote_check: { status: check.status, reason: check.reason, quotes_file: f.quotes, output_file: f.result, command: qc ? qc.command || '' : '' } })
  })
  const index = merged.map(c => ({ rank: c.rank, id: c.id || '', theme: c.theme || '', file: `${CARDS_DIR}/rank-${pad2(c.rank)}.json`, lessons: c.lessons.map(l => ({ id: l.id, status: l.quote_status, numbers: (l.numbers || []).map(n => String(n && n.value != null ? n.value : n)) })) }))
  const counts = statusCounts(index)
  const unsupported = merged.flatMap(c => c.lessons.filter(l => !ACCEPTED.includes(l.quote_status)).map(l => `${c.rank}:${l.id}`))
  log(`cards: ${merged.length}/${RANKS.length}; lessons ${index.reduce((a, c) => a + c.lessons.length, 0)}; statuses ${JSON.stringify(counts)}; unsupported ${unsupported.length} ${unsupported.join(' ')}`)
  if (missing.length) throw new Error(`coverage: cards received ${merged.length} of ${RANKS.length}; missing ranks ${missing.join(', ')}. The cards received are on disk under ${CARDS_DIR} (without quote statuses); rerun with ranks limited to the missing ones and merge both runs' cards before writing cards.json.`)
  return {
    mode: 'read', derived, cards: merged, index, status_counts: counts, unsupported, missing,
    files_to_write: { cards_dir: CARDS_DIR, cards: `${OUT}/cards.json`, index: `${OUT}/cards-index.json`, args: `${OUT}/args.read.json` },
  }
}

// ================================================================ mode: synthesize
phase('Synthesize')
const synths = await parallel(THEMES.map(t => () => agent(synthPrompt(t, themeRanks(t), CI.filter(c => c.theme !== t).map(c => c.rank)), callOpts({ label: `synth:${slug(t)}`, phase: 'Synthesize', schema: SYNTH }, 'synth'))))
const synthMissing = THEMES.filter((t, i) => !synths[i])
if (synthMissing.length) throw new Error(`coverage: syntheses received ${THEMES.length - synthMissing.length} of ${THEMES.length}; missing themes ${synthMissing.join(', ')}; resume the run`)
const shortfalls = []
for (const [i, t] of THEMES.entries()) {
  const expected = themeRanks(t)
  const read = new Set((synths[i].ranks_read || []).map(Number))
  const miss = expected.filter(r => !read.has(r))
  if (miss.length) shortfalls.push(`${t}: ranks ${miss.join(', ')} not read (expected ${expected.length})`)
}
if (shortfalls.length) throw new Error(`coverage: a synthesizer skipped cards of its own theme:\n- ${shortfalls.join('\n- ')}\nRerun with resume after fixing the card files, or lower expectations only by editing cards_index.`)
log(`syntheses: ${THEMES.length}; practices ${synths.reduce((a, s) => a + (s.practices || 0), 0)}; excluded lessons ${synths.reduce((a, s) => a + (s.lessons_excluded || []).length, 0)}`)

phase('Report')
const synthFiles = synths.map((s, i) => s.file || `${SYNTH_DIR}/${slug(THEMES[i])}.md`)
const report = await agent(reportPrompt(synthFiles, countsLine()), callOpts({ label: 'report', phase: 'Report', schema: REPORT }, 'report'))
if (!report) throw new Error('the report agent returned nothing; resume the run')
const valid = new Map()
for (const c of CI) for (const l of c.lessons) valid.set(`${c.rank}:${l.id}`, l.status)
const cited = report.citations || []
const unknown = [], unsupported = []
for (const c of cited) {
  const key = `${c.rank}:${c.lesson_id}`
  if (!valid.has(key)) unknown.push(key)
  else if (!ACCEPTED.includes(valid.get(key))) unsupported.push(`${key} (${valid.get(key)})`)
}
const citedRanks = new Set(cited.map(c => Number(c.rank)))
const uncited = CI.map(c => c.rank).filter(r => !citedRanks.has(r))
const citationCheck = { citations: cited.length, unknown, unsupported, cards_uncited: uncited, ok: !unknown.length && !unsupported.length }
log(`report: ${cited.length} citations; unknown ${unknown.length}; unsupported ${unsupported.length}; cards never cited ${uncited.length}${citationCheck.ok ? '' : ' (the report is not accepted while unknown or unsupported citations remain)'}`)

phase('Verify-report')
const numbersChecked = hasNumbers(CI)
if (!numbersChecked) log('the card index carries no lesson numbers: check_numbers.py is skipped and the overclaim reader checks the numbers')
const script = await agent(reportCheckPrompt(numbersChecked ? numbersIndex(CI, countsLine()) : null), callOpts({ label: 'verify-report:script', phase: 'Verify-report', schema: RCHK }, 'report_check'))
const flags = reportFlags(script, valid, cited)
log(`report check: ${flags.ran ? `quotes flagged ${flags.quotes.length}, numbers flagged ${flags.numbers.length} (isolated ${flags.numbers_isolated.length}), file citations unknown ${flags.citations_unknown.length}, unsupported ${flags.citations_unsupported.length}, not in the returned list ${flags.citations_not_returned.length}${flags.failed.length ? `; failed: ${flags.failed.join('; ')}` : ''}` : flags.reason}`)
const overclaim = await agent(overclaimPrompt(flags, unknown.concat(unsupported), numbersChecked && flags.ran && !flags.failed.length), callOpts({ label: 'verify-report:overclaim', phase: 'Verify-report', schema: PROBLEMS }, 'overclaim'))
if (!script || !overclaim) log(`a verifier returned nothing (${!script ? 'script' : ''}${!script && !overclaim ? ', ' : ''}${!overclaim ? 'overclaim' : ''}); its part is missing`)
return {
  mode: 'synthesize', derived, status_counts: COUNTS,
  syntheses: synths, report, citation_check: Object.assign(citationCheck, { file: flags.ran ? { unknown: flags.citations_unknown, unsupported: flags.citations_unsupported, not_in_returned_list: flags.citations_not_returned } : null, ok: citationCheck.ok && flags.ran && !flags.citations_unknown.length && !flags.citations_unsupported.length }),
  script_check: flags,
  verification: { script, overclaim },
  files_to_write: { syntheses_dir: SYNTH_DIR, report_draft: REPORT_FILE, verification: VERIF_FILE, corrected: CORRECTED_FILE, report: `${OUT}/report.md`, args: `${OUT}/args.synthesize.json` },
}
