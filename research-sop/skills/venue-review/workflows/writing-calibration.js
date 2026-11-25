export const meta = {
  name: 'venue-writing-calibration',
  description: "Writing pass of a venue calibration study: read the venue's accepted papers through the writing skill and distil verified, borrowable lessons for the user's own drafts (all facts from args; dry_run returns the prompts)",
  whenToUse: 'Before drafting for a venue (research SOP Phase 5) or when its venue profile has no writing norms. Args and run order: <plugin>/skills/venue-review/workflows/README.md',
  phases: [
    { title: 'Read', detail: 'one reader per calibration paper: structured card, verbatim quotes' },
    { title: 'Quotes', detail: 'verify_quotes.py over every quote of the cards, the syntheses and the verified syntheses' },
    { title: 'Synthesize', detail: 'one synthesizer per aspect across all cards, mapped onto the own drafts' },
    { title: 'Verify', detail: 'adversarial check per aspect: the quotes the script flagged, norm counts, constraints' },
    { title: 'Critique', detail: 'completeness critic over the verified set' },
  ],
}

// Every venue and project fact comes from args (schema in README.md beside this file).
const A = typeof args === 'string' ? JSON.parse(args) : (args || {})
const DRY = A.dry_run === true
const slash = p => String(p).replace(/\\/g, '/')
const PLUGIN = slash(A.plugin_root || '~/.claude/research-kit/research-sop').replace(/\/+$/, '')
const HOME_ROOT = A.home_root ? slash(A.home_root).replace(/\/+$/, '') : ''

// ---------------------------------------------------------------- workers: class and model per call kind
// Each call kind takes the worker class that <plugin>/rules/workers.json names under
// workflows.<WF_KEY> and runs on that class's model. The session passes the parsed file as
// args.workers; the copy below is used only when it does not. args.models overrides the
// model of a call kind. A call kind without a model, or with a forbidden one, stops the run.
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
    "writing-calibration": { "read": "extract", "quotes": "fetch", "synth": "judge", "verify": "judge", "critic": "judge" }
  }
}
// workers:end
const WF_KEY = 'writing-calibration'
const CALL_KINDS = ['read', 'quotes', 'synth', 'verify', 'critic']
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

function dupes(list) {
  const seen = new Set()
  const d = new Set()
  for (const k of list) {
    if (seen.has(k)) d.add(k)
    seen.add(k)
  }
  return [...d]
}
function andList(xs, word = 'and') {
  if (xs.length <= 1) return xs.join('')
  return `${xs.slice(0, -1).join(', ')} ${word} ${xs[xs.length - 1]}`
}

// ---------------------------------------------------------------- args check
const V = A.venue || {}
const rawPapers = Array.isArray(A.papers) ? A.papers : []
const rawOwn = A.own == null ? [] : A.own
const rawAspects = Array.isArray(A.aspects) ? A.aspects : []
const problems = []
if (!V.name) problems.push('venue.name is required')
if (!V.cfp_text) problems.push('venue.cfp_text is required: quote the fetched CFP or author-kit clauses (page limits, what counts)')
if (!V.cfp_url) problems.push('venue.cfp_url is required')
if (!V.fetched) problems.push('venue.fetched (the fetch date) is required')
if (!V.profile && !HOME_ROOT) problems.push('venue.profile (path of the venue profile) or home_root (the research-home path) is required')
if (!A.out_dir) problems.push('out_dir (the study folder, e.g. outputs/reviews/<venue>-calibration-<date>; the quote checks are written under it) is required')
if (!rawPapers.length) problems.push('papers must list the calibration papers')
for (const [i, p] of rawPapers.entries()) if (!p || !p.key || !p.txt) problems.push(`papers[${i}] needs key and txt`)
if (!Array.isArray(rawOwn)) problems.push('own must be an array (it may be empty)')
for (const [i, o] of (Array.isArray(rawOwn) ? rawOwn : []).entries()) if (!o || !o.key || !o.text) problems.push(`own[${i}] needs key and text`)
if (!rawAspects.length) problems.push('aspects must list at least one aspect')
for (const [i, a] of rawAspects.entries()) if (!a || !a.key || !a.title || !a.scope) problems.push(`aspects[${i}] needs key, title and scope`)
if (!Array.isArray(A.lens_files) || !A.lens_files.length) problems.push('lens_files must list the rule files the readers read first: the writing rules this study measures (its object, named here and nowhere in this script)')
for (const [name, list] of [['papers', rawPapers], ['own', Array.isArray(rawOwn) ? rawOwn : []], ['aspects', rawAspects]]) {
  const d = dupes(list.filter(Boolean).map(x => String(x.key)))
  if (d.length) problems.push(`duplicate ${name} keys: ${d.join(', ')}`)
}
if (problems.length) throw new Error(`Invalid args for venue-writing-calibration:\n- ${problems.join('\n- ')}\nSee ${PLUGIN}/skills/venue-review/workflows/README.md`)

// ---------------------------------------------------------------- normalized inputs
const PAPERS = rawPapers.map(p => ({
  key: String(p.key), txt: slash(p.txt), pdf: p.pdf ? slash(p.pdf) : '', note: p.note || '', metrics: p.metrics || '',
  excluded_axes: Array.isArray(p.excluded_axes) ? p.excluded_axes.map(String) : [],
}))
const OWN = rawOwn.map(o => ({ key: String(o.key), title: o.title || '', abstract: o.abstract || '', text: slash(o.text), note: o.note || '' }))
const ASPECTS = rawAspects.map(a => ({
  key: String(a.key), title: a.title, scope: a.scope,
  skill_files: (Array.isArray(a.skill_files) ? a.skill_files : a.skill_files ? [a.skill_files] : []).map(slash),
}))
const ASPECT_KEYS = new Set(ASPECTS.map(a => a.key))
const LENS = (Array.isArray(A.lens_files) ? A.lens_files : []).map(slash)
const N = PAPERS.length
const VNAME = V.long_name ? `${V.name} (${V.long_name})` : V.name
const METRICS_FILE = A.metrics_file ? slash(A.metrics_file) : ''
const DIAG = A.diagnosis && A.diagnosis.file ? { file: slash(A.diagnosis.file), note: A.diagnosis.note || '' } : null
const OUT = slash(A.out_dir).replace(/\/+$/, '')
const QDIR = `${OUT}/quote-checks`

// Own drafts: schema enums and bar-table columns are generated from their keys.
const OWN_KEYS = OWN.map(o => o.key)
const col = k => `own_${k.replace(/[^A-Za-z0-9_]/g, '_')}`
const OWN_COLS = OWN_KEYS.map(col)
const ALL = OWN_KEYS.length === 2 ? 'both' : 'all'
const TARGETS = OWN_KEYS.length === 0 ? ['general'] : OWN_KEYS.length === 1 ? [...OWN_KEYS] : [...OWN_KEYS, ALL]
if (dupes(OWN_COLS).length || (OWN_KEYS.length > 1 && OWN_KEYS.includes(ALL))) {
  throw new Error(`Invalid args for venue-writing-calibration: own keys ${OWN_KEYS.join(', ')} collide as columns or with the target '${ALL}'`)
}

// Norm threshold: two-thirds of the applicable papers, rounded down, per aspect and per axis.
const thr = m => Math.floor((2 * m) / 3)
function applicability(asp) {
  const excluded = PAPERS.filter(p => p.excluded_axes.includes(asp.key)).map(p => p.key)
  const app = PAPERS.filter(p => !excluded.includes(p.key))
  const flagged = app.map(p => ({ key: p.key, axes: p.excluded_axes.filter(x => !ASPECT_KEYS.has(x)) })).filter(f => f.axes.length)
  return { aspect: asp.key, applicable: app.length, threshold: thr(app.length), excluded, flagged }
}
function normRule(asp) {
  const a = applicability(asp)
  let s = `at least ${a.threshold} of the ${a.applicable} applicable papers share (two-thirds, rounded down)`
  if (a.excluded.length) s += `; ${andList(a.excluded)} ${a.excluded.length > 1 ? 'do' : 'does'} not apply to this aspect and ${a.excluded.length > 1 ? 'are' : 'is'} not counted`
  if (a.flagged.length) {
    const steps = []
    for (let k = 1; k <= a.flagged.length && a.applicable - k > 0; k++) steps.push(`${thr(a.applicable - k)} of ${a.applicable - k}`)
    s += `. Where an axis does not apply to a paper, leave that paper out, count over the m papers that remain and require two-thirds of m, rounded down (${steps.join('; ')}), and say so. Papers that do not apply on some axes: ${a.flagged.map(f => `${f.key} (${f.axes.join('; ')})`).join('; ')}`
  }
  return s
}
function demoteRule(asp) {
  const a = applicability(asp)
  let s = `fewer than ${a.threshold} of the ${a.applicable} applicable papers`
  if (a.flagged.length) s += ` (or fewer than two-thirds, rounded down, of the papers that remain on an axis where ${andList(a.flagged.map(f => f.key))} ${a.flagged.length > 1 ? 'are' : 'is'} left out)`
  return s
}

// ---------------------------------------------------------------- schemas
const S = { type: 'string' }
const Q = { type: 'object', properties: { section: S, quote: S, why: S }, required: ['section', 'quote', 'why'] }
const STRS = { type: 'array', items: S }
const TARGET = { type: 'string', enum: TARGETS }

const CARD_SCHEMA = {
  type: 'object',
  properties: {
    paper: S,
    venue_evidence: S,
    paper_type: S,
    closeness_to_own: S,
    title: { type: 'object', properties: { text: S, form: S }, required: ['text', 'form'] },
    abstract: {
      type: 'object',
      properties: {
        moves: { type: 'array', items: { type: 'object', properties: { n: { type: 'integer' }, moves: S, quote: S }, required: ['n', 'moves', 'quote'] } },
        headline_after_one_read: S,
        stake_named: S,
        qualifier_handling: S,
      },
      required: ['moves', 'headline_after_one_read', 'stake_named', 'qualifier_handling'],
    },
    introduction: {
      type: 'object',
      properties: {
        first_paragraph: S, first_paragraph_quote: S,
        stake: S, gap_quote: S, rq_format: S,
        contributions: S, contributions_quote: S,
        term_definitions: S, length_note: S,
      },
      required: ['first_paragraph', 'first_paragraph_quote', 'stake', 'gap_quote', 'rq_format', 'contributions', 'contributions_quote', 'term_definitions', 'length_note'],
    },
    related_work: S,
    methods: S,
    results: {
      type: 'object',
      properties: {
        organization: S, subsection_headings: STRS,
        paragraph_openings: S, opening_quotes: STRS,
        numbers_style: S, nulls_failures: S, robustness_placement: S,
      },
      required: ['organization', 'subsection_headings', 'paragraph_openings', 'opening_quotes', 'numbers_style', 'nulls_failures', 'robustness_placement'],
    },
    exhibits: {
      type: 'object',
      properties: { figure1_role: S, caption_style: S, caption_quotes: STRS },
      required: ['figure1_role', 'caption_style', 'caption_quotes'],
    },
    discussion: {
      type: 'object',
      properties: {
        first_paragraph: S, first_paragraph_quote: S,
        structure: S, stake_landing: S,
        hedging: S, hedge_quotes: STRS,
      },
      required: ['first_paragraph', 'first_paragraph_quote', 'structure', 'stake_landing', 'hedging', 'hedge_quotes'],
    },
    limitations_ethics: {
      type: 'object',
      properties: { limitations: S, ethics: S, checklist: S, release: S },
      required: ['limitations', 'ethics', 'checklist', 'release'],
    },
    conclusion: { type: 'object', properties: { form: S, last_sentence_quote: S }, required: ['form', 'last_sentence_quote'] },
    llm_audit_practice: S,
    readability: {
      type: 'object',
      properties: { exemplary: { type: 'array', items: Q }, anti_patterns: { type: 'array', items: Q }, overall: S },
      required: ['exemplary', 'anti_patterns', 'overall'],
    },
    borrowable: {
      type: 'array',
      items: {
        type: 'object',
        properties: { target: TARGET, aspect: S, move: S, source_quote: S },
        required: ['target', 'aspect', 'move', 'source_quote'],
      },
    },
    not_to_borrow: STRS,
  },
  required: ['paper', 'venue_evidence', 'paper_type', 'closeness_to_own', 'title', 'abstract', 'introduction', 'related_work', 'methods', 'results', 'exhibits', 'discussion', 'limitations_ethics', 'conclusion', 'llm_audit_practice', 'readability', 'borrowable', 'not_to_borrow'],
}

const EVID = { type: 'array', items: { type: 'object', properties: { paper: S, quote: S }, required: ['paper', 'quote'] } }
const NORMS = {
  type: 'array',
  items: {
    type: 'object',
    properties: { id: S, norm: S, papers: STRS, count: { type: 'integer' }, counterexamples: STRS, evidence: EVID },
    required: ['id', 'norm', 'papers', 'count', 'counterexamples', 'evidence'],
  },
}
const FREE = { type: 'array', items: { type: 'object', properties: { dimension: S, spread: S, papers: STRS }, required: ['dimension', 'spread', 'papers'] } }
const BAR_PROPS = { axis: S, calibration_practice: S }
for (const c of OWN_COLS) BAR_PROPS[c] = S
BAR_PROPS.gap = S
BAR_PROPS.norm_or_free = { type: 'string', enum: ['norm', 'free variable', 'n/a'] }
const BAR = { type: 'array', items: { type: 'object', properties: BAR_PROPS, required: Object.keys(BAR_PROPS) } }
const MOVE_PROPS = { id: S, target: TARGET, priority: { type: 'string', enum: ['high', 'medium', 'low'] }, move: S, calibration_example: EVID }
if (OWN.length) {
  MOVE_PROPS.own_location = S
  MOVE_PROPS.own_quote = S
}
MOVE_PROPS.effect = S
MOVE_PROPS.cost = S
MOVE_PROPS.risk = S
const MOVES = { type: 'array', items: { type: 'object', properties: MOVE_PROPS, required: Object.keys(MOVE_PROPS) } }
const AMEND = { type: 'array', items: { type: 'object', properties: { skill_file: S, proposed_rule: S, evidence: S }, required: ['skill_file', 'proposed_rule', 'evidence'] } }

const SYN_SCHEMA = {
  type: 'object',
  properties: { aspect: S, norms: NORMS, free_variables: FREE, bar_table: BAR, moves: MOVES, skill_amendments: AMEND, caveats: S },
  required: ['aspect', 'norms', 'free_variables', 'bar_table', 'moves', 'skill_amendments', 'caveats'],
}

const VER_SCHEMA = {
  type: 'object',
  properties: {
    aspect: S,
    check_log: {
      type: 'array',
      items: {
        type: 'object',
        properties: { item_id: S, item_type: S, verdict: { type: 'string', enum: ['kept', 'corrected', 'dropped', 'demoted'] }, reason: S },
        required: ['item_id', 'item_type', 'verdict', 'reason'],
      },
    },
    quotes_checked: { type: 'integer' },
    quotes_failed: EVID,
    norms: NORMS, free_variables: FREE, bar_table: BAR, moves: MOVES, skill_amendments: AMEND,
    summary: S,
  },
  required: ['aspect', 'check_log', 'quotes_checked', 'quotes_failed', 'norms', 'free_variables', 'bar_table', 'moves', 'skill_amendments', 'summary'],
}

const CRIT_SCHEMA = {
  type: 'object',
  properties: {
    missing_aspects: { type: 'array', items: { type: 'object', properties: { aspect: S, why: S, evidence_in_cards: S }, required: ['aspect', 'why', 'evidence_in_cards'] } },
    contradictions: { type: 'array', items: { type: 'object', properties: { between: S, issue: S, resolution: S }, required: ['between', 'issue', 'resolution'] } },
    weakest_claims: { type: 'array', items: { type: 'object', properties: { aspect: S, item: S, reason: S }, required: ['aspect', 'item', 'reason'] } },
    top_ten: { type: 'array', items: { type: 'object', properties: { rank: { type: 'integer' }, lesson: S, target: S, source_aspect: S }, required: ['rank', 'lesson', 'target', 'source_aspect'] } },
    overall: S,
  },
  required: ['missing_aspects', 'contradictions', 'weakest_claims', 'top_ten', 'overall'],
}

// ---------------------------------------------------------------- quote checks: verify_quotes.py, run by a fetch-class agent
// The script builds each quotes file (verify_quotes.py --quotes format) and the command; the
// agent writes the file, runs the command and copies the result rows. The rows are checked
// here against the quotes sent: a row missing or with other text makes the whole check
// unchecked, and the verifier then reads every quote of it (rules/workers.md rule 5).
const LEVELS = ['FOUND', 'LOOSE', 'PARTS', 'WINDOW', 'NOT_FOUND']
const BRACKET_NOTE = 'bracketed text not in the source'
const isQuoteField = f => f === 'quote' || f === 'quotes' || /_quotes?$/.test(f)
const wsNorm = s => String(s).replace(/\s+/g, ' ').trim()
const fileKey = k => String(k).replace(/[^A-Za-z0-9_-]+/g, '-')
function addQuote(out, key, q, id) {
  if (typeof q === 'string' && q.trim()) out.push({ id, key: key == null ? null : String(key), quote: q })
}
// The quotes of a card or a synthesis, by the field rule of verify_quotes.py --result.
function quoteItems(obj, key, where, out = []) {
  if (Array.isArray(obj)) {
    obj.forEach((x, i) => quoteItems(x, key, `${where}[${i}]`, out))
    return out
  }
  if (!obj || typeof obj !== 'object') return out
  const k = typeof obj.paper === 'string' && 'quote' in obj ? obj.paper : key
  for (const [f, v] of Object.entries(obj)) {
    if (f === 'quotes_failed' || f === 'quote_check') continue
    if (f === 'own_quote' || f === 'our_quote') { addQuote(out, obj.target, v, `${where}.${f}`); continue }
    if (isQuoteField(f) && typeof v === 'string') addQuote(out, k, v, `${where}.${f}`)
    else if (isQuoteField(f) && Array.isArray(v) && v.every(x => typeof x === 'string')) v.forEach((x, i) => addQuote(out, k, x, `${where}.${f}[${i}]`))
    else if (v && typeof v === 'object') quoteItems(v, k, `${where}.${f}`, out)
  }
  return out
}
const zeroCounts = () => Object.fromEntries(LEVELS.map(l => [l, 0]))
const qarg = s => `"${s}"`
const ALL_SOURCES = PAPERS.map(p => ({ flag: '--text', key: p.key, path: p.txt })).concat(OWN.map(o => ({ flag: '--own', key: o.key, path: o.text })))
function quoteCommand(sources, qfile, rfile) {
  return `python ${qarg(`${PLUGIN}/scripts/verify_quotes.py`)} ${sources.map(s => `${s.flag} ${qarg(`${s.key}=${s.path}`)}`).join(' ')} --quotes ${qarg(qfile)} --all --json ${qarg(rfile)}`
}
function quoteJob(name, sources, items) {
  const qfile = `${QDIR}/${name}.quotes.json`
  const rfile = `${QDIR}/${name}.result.json`
  return { name, qfile, rfile, command: quoteCommand(sources, qfile, rfile), items }
}
function quotePrompt(job, itemsJson) {
  return `You run one script and copy its output. You judge nothing and you write no script of your own.
1. Write the JSON list below to ${job.qfile} with the Write tool, exactly as given (create the folder if needed).
2. Run this command from the project directory, unchanged (expand a leading ~ to the home directory if your shell does not):
${job.command}
3. Read ${job.rfile}. Return command (as run), exit_code, and results: every entry of the file's "results" list, in order, with its id, level, info and quote copied exactly.
Exit code 1 only means that some quote is not verbatim (see each row's level); copy the rows as they are. If the command fails (exit code 2, or no result file), return the exit code, the error text in error and an empty results list; do not repair anything and do not retry with other arguments. Edit no other file and do not search the web.

QUOTES (JSON): ${itemsJson}`
}
const QCHK_SCHEMA = {
  type: 'object',
  properties: {
    command: S, exit_code: { type: 'integer' }, error: S,
    results: { type: 'array', items: { type: 'object', properties: { id: S, level: { type: 'string', enum: LEVELS }, info: S, quote: S }, required: ['id', 'level', 'quote'] } },
  },
  required: ['command', 'exit_code', 'results'],
}
function readCheck(job, qc) {
  const base = { check: job.name, quotes_file: job.qfile, result_file: job.rfile, command: job.command, quotes: job.items.length }
  if (!job.items.length) return Object.assign(base, { status: 'checked', reason: 'no quotes', counts: zeroCounts(), levels: {}, flagged: [] })
  const unchecked = reason => Object.assign(base, {
    status: 'unchecked', reason, counts: null,
    levels: Object.fromEntries(job.items.map(i => [i.id, 'UNCHECKED'])),
    flagged: job.items.map(i => Object.assign({}, i, { level: 'UNCHECKED', info: reason })),
  })
  if (!qc) return unchecked('the quote checker returned nothing')
  if (qc.exit_code === 2 || qc.error) return unchecked(`verify_quotes.py did not run: ${qc.error || 'exit code 2'}`)
  const rows = new Map()
  for (const r of qc.results || []) rows.set(String(r.id), r)
  const bad = job.items.filter(i => {
    const r = rows.get(i.id)
    return !r || !LEVELS.includes(r.level) || wsNorm(r.quote) !== wsNorm(i.quote)
  }).map(i => i.id)
  if (bad.length) return unchecked(`the returned rows do not match the quotes sent (${bad.join(', ')}), so no level is trusted`)
  const counts = zeroCounts()
  const levels = {}
  const flagged = []
  for (const i of job.items) {
    const r = rows.get(i.id)
    counts[r.level] += 1
    levels[i.id] = r.level
    if (r.level === 'NOT_FOUND' || r.level === 'WINDOW' || (r.level === 'PARTS' && String(r.info || '').includes(BRACKET_NOTE))) flagged.push(Object.assign({}, i, { level: r.level, info: r.info || '' }))
  }
  return Object.assign(base, { status: 'checked', reason: '', counts, levels, flagged })
}
async function runQuoteJob(job, label, phase) {
  if (!job.items.length) return readCheck(job, null)
  const qc = await agent(quotePrompt(job, JSON.stringify(job.items)), { label, phase, schema: QCHK_SCHEMA, model: modelOf('quotes') })
  return readCheck(job, qc)
}
const cardJob = (p, card) => quoteJob(`card-${fileKey(p.key)}`, [{ flag: '--text', key: p.key, path: p.txt }], quoteItems(card, p.key, p.key))
const synthJob = (asp, syn) => quoteJob(`synth-${fileKey(asp.key)}`, ALL_SOURCES, quoteItems(syn, null, asp.key))
function finalJob(asp, ver, synthItems) {
  const seen = new Set(synthItems.map(i => `${i.key}\u0000${wsNorm(i.quote)}`))
  const fresh = quoteItems(ver, null, asp.key).filter(i => !seen.has(`${i.key}\u0000${wsNorm(i.quote)}`))
  return quoteJob(`verified-${fileKey(asp.key)}`, ALL_SOURCES, fresh)
}
const LEVEL_NOTE = 'quote_check gives the level verify_quotes.py assigned to each of its quotes, by quote id: FOUND and LOOSE are verbatim; PARTS is a quote with an ellipsis whose parts were all found in order; WINDOW only partly matches; NOT_FOUND was not found; UNCHECKED means the check did not run'

// ---------------------------------------------------------------- prompt parts
const OWN_WHO = OWN.length === 0 ? `a first draft for ${V.name}` : OWN.length === 1 ? `the user's own draft for ${V.name}` : `the user's ${OWN.length} own drafts for ${V.name}`
const OWN_SHORT = OWN.length === 0 ? 'a first draft' : OWN.length === 1 ? 'the own draft' : 'the own drafts'
const TARGET_TEXT = andList(TARGETS.map(t => `'${t}'`), 'or')
const TXT_LIST = PAPERS.map(p => `- ${p.key}: ${p.txt}`).join('\n')
const OWN_TEXTS = andList(OWN.map(o => `${o.key} at ${o.text}`))
const VPROFILE = slash(V.profile || `${HOME_ROOT}/venues/${String(V.name).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}.md`)

const CONSTRAINTS = `Constraints on anything proposed for ${OWN_SHORT}: (a) no number, estimate, test or finding changes; (b) real qualifiers (scope, rival explanations, limits of the design) may be moved or shortened but not deleted; (c) nothing is added to the abstract, Introduction, Results prose or Discussion without an equal cut elsewhere in the same part (net-zero); (d) the venue's rules, quoted from its CFP: ${V.cfp_text} (${V.name}; fetched ${V.fetched} from ${V.cfp_url}).`

const QUOTE_RULE = `Every quote field must be copied verbatim from the source text file (you may rejoin words split by hyphenation or line breaks, nothing else). Never paraphrase inside a quote. If you cannot find something, write "not present" instead of inventing it. Do not search the web, do not edit any file.`

function metricsLine(p) {
  if (p.metrics) return `Measured by script from the PDF (heuristic text-layer measurement): ${p.metrics}`
  if (METRICS_FILE) return `Measured by script from the PDF: the entry for ${p.key} in ${METRICS_FILE}.`
  return ''
}
function ownBlock() {
  if (!OWN.length) return `There is no own draft yet: record what a first draft at ${V.name} could borrow (target 'general').`
  const lines = OWN.map(o => `${o.key}${o.title ? ` "${o.title}"` : ''}${o.note ? ` (${o.note})` : ''} abstract: ${o.abstract || `read the abstract at the top of ${o.text}`}`)
  return `The user's own drafts:\n${lines.join('\n')}`
}
function diagLine() {
  if (!DIAG) return ''
  return `A readability diagnosis of ${OWN_SHORT}: ${DIAG.file} (skim it so you know their known weaknesses${DIAG.note ? `: ${DIAG.note}` : ''}).`
}

function readerPrompt(p) {
  return `You are reading one paper published at ${VNAME} to learn what ${OWN_WHO} can borrow from it, in every aspect of the paper.

Paper key: ${p.key}. Full text: ${p.txt}${p.pdf ? ` (text extracted from ${p.pdf}; page markers may be present)` : ''}. Read ALL of it, including appendix and checklist if present. ${p.note}
${metricsLine(p)}

The lens is the user's writing rules. Before reading the paper, read:
${LENS.map(f => `- ${f}`).join('\n')}

${[ownBlock(), diagLine()].filter(Boolean).join('\n')}

Fill the schema for ${p.key}.
- abstract.moves: number every abstract sentence and label its move(s) from: background, stake, gap, question, data, method, finding, number, implication, boundary.
- abstract.headline_after_one_read: the one sentence, with its number if any, a reviewer keeps after one read of the abstract and introduction.
- results.opening_quotes: the first sentence of 3 to 6 Results paragraphs, verbatim, chosen to show the typical pattern.
- readability.exemplary: 3 to 6 sentences worth imitating (background, finding, reasoning, caveat placement, definition), each with why. readability.anti_patterns: any sentences that show what not to do.
- borrowable: concrete moves ${OWN_SHORT} could copy (ordering, placement, definition, exhibit, format, framing, transparency, argument), each tied to a verbatim source_quote from this paper, and targeted at ${TARGET_TEXT}.
- not_to_borrow: practices here that are weaker than what ${OWN.length ? `${OWN_SHORT} already ${OWN.length === 1 ? 'does' : 'do'}` : 'the writing skill already asks for'} or would hurt ${OWN.length ? 'them' : 'a draft'}.
- llm_audit_practice: if the paper audits a platform or a model, how it reports the systems audited, prompts, settings, runs, reproducibility and the audit framing; otherwise "n/a".
Describe what the paper does, not what it should do.
A script checks every quote field against the text file after you return.
${QUOTE_RULE}`
}

function aspectSkills(asp) {
  return (asp.skill_files.length ? asp.skill_files : LENS).join('; ')
}

function synthPrompt(asp, cardsJson) {
  const inputs = [`${N} reader cards (JSON below), each built from a paper's full text with verbatim quotes. Each card carries quote_check: ${LEVEL_NOTE}. A NOT_FOUND quote is not evidence; confirm a WINDOW, PARTS or UNCHECKED quote in the text file before you use it.`]
  if (METRICS_FILE || A.metrics_text) inputs.push(`Measured metrics for the ${N} papers${OWN.length ? ` and ${OWN_SHORT}` : ''}, from the same script: ${METRICS_FILE ? METRICS_FILE : 'below'}${METRICS_FILE && A.metrics_text ? ' (summary below)' : ''}.`)
  if (OWN.length) inputs.push(`${OWN.length === 1 ? 'The own draft' : 'The own drafts'} in clean text (a marker line opens each section): ${OWN_TEXTS}. Read in full every section your aspect covers.`)
  if (DIAG) inputs.push(`The readability diagnosis of ${OWN_SHORT}: ${DIAG.file}.`)
  inputs.push(`Skill files to apply (read them): ${aspectSkills(asp)}`)
  inputs.push(`The calibration papers' full texts, to check or extend quotes:\n${TXT_LIST}`)
  return `You are synthesizing, across ${N} published ${V.name} papers, what this venue does on one aspect, and what ${OWN_WHO} should borrow.

ASPECT: ${asp.title}
SCOPE: ${asp.scope}

Inputs:
${inputs.map((x, i) => `${i + 1}. ${x}`).join('\n')}

Tasks:
1. norms: practices that ${normRule(asp)}. For each: id (N1, N2...), the papers, count, counterexamples, 1 to 3 verbatim evidence quotes.
2. free_variables: dimensions where the papers vary widely; these cannot support a "below the bar" judgment.
3. bar_table: one row per axis of your aspect: what the calibration papers do, ${OWN.length ? `what each own draft does (columns ${andList(OWN_COLS)}; quote its text briefly), the gap` : 'the gap a first draft must close (there is no own draft, so the table has no own columns)'}, and norm or free variable.
4. moves: concrete changes for ${OWN_SHORT}, prioritized high / medium / low. Each names the calibration example (paper + verbatim quote), ${OWN.length ? 'the own location and a verbatim quote of the current own text, ' : ''}the effect on a reviewer who reads once, the cost, and the risk. Prefer moves backed by a norm; a move backed by one paper is allowed only if marked as such in the risk field.
5. skill_amendments: only where a verified norm is missing from the skill files, a one-paragraph rule and the file it belongs in (a number that holds only at this venue belongs in the venue profile, ${VPROFILE}).
6. caveats: what the calibration set cannot tell us for this aspect.
${CONSTRAINTS}
Be specific and quote-backed; generic writing advice without a calibration example is not wanted. A script checks every quote of your synthesis against the texts after you return.
${QUOTE_RULE}
${A.metrics_text ? `\nMEASURED METRICS: ${A.metrics_text}\n` : ''}
READER CARDS (JSON): ${cardsJson}`
}

function verifyPrompt(asp, syn, check) {
  const synJson = typeof syn === 'string' ? syn : JSON.stringify(syn)
  const checkJson = typeof check === 'string' ? check : JSON.stringify({ status: check.status, reason: check.reason, counts: check.counts, levels: check.levels, flagged: check.flagged })
  return `You are an adversarial checker for one aspect of a calibration synthesis (aspect: ${asp.title}). Your job is to break it, then return the corrected version.

For the synthesis below:
- Quotes: a script (verify_quotes.py) has already checked every quote of the synthesis against the paper texts${OWN.length ? ' and the own drafts' : ''}; its result is QUOTE CHECK below (${LEVEL_NOTE}). Do not re-check a quote the script found. Read only the rows in its "flagged" list (NOT_FOUND; WINDOW, its weakest match; PARTS with bracketed text the source lacks; UNCHECKED where the check did not run): open the named text, search for a distinctive 6 to 10 word substring (Grep, case-insensitive; allow for hyphenation, ligatures and line breaks) and decide whether the quote stands. A quote that does not stand is failed: repair it from the file if the point stands, otherwise drop the item. List every failed quote in quotes_failed; quotes_checked is the number of flagged rows you read. Paper texts:
${TXT_LIST}
${OWN.length ? `Own texts: ${andList(OWN.map(o => o.text))}.\n` : ''}- Norm counts: re-check the named papers in the texts where the claim is doubtful. A norm shared by ${demoteRule(asp)} is demoted to a free variable.
- Moves: drop any move that changes a number, estimate or finding; deletes a real qualifier instead of relocating it; adds net words to the abstract, Introduction, Results prose or Discussion; is presented as a norm but rests on one paper; or runs against what most calibration papers do. Correct overstatements and wrong locations.
${OWN.length ? `- Bar rows: check that the description of ${OWN_SHORT} matches the own text.\n` : ''}- Skill amendments: keep only those resting on a verified norm.
${CONSTRAINTS}
Default to dropping or demoting an item you cannot verify. Return the corrected synthesis in full (norms, free_variables, bar_table, moves, skill_amendments) plus the check log and a short summary. A quote you repair or add is checked by the script again after you return.
${QUOTE_RULE}

QUOTE CHECK (JSON): ${checkJson}

SYNTHESIS TO CHECK (JSON): ${synJson}`
}

function criticPrompt(nAspects, verifiedJson, cardsJson) {
  return `You are the completeness critic for a calibration study: ${N} published ${V.name} papers were read through the user's writing skill, and ${nAspects} aspect syntheses were built and adversarially verified to say what ${OWN.length ? `${OWN_WHO} (${OWN_TEXTS})` : OWN_WHO} should borrow.
Find (1) aspects of a paper that nobody covered although the cards show the calibration papers do something notable there (e.g. title form, keywords, positionality, footnotes, section naming, numbered RQs, figure density, appendix structure, the checklist answers, the ethics statement, related-work positioning, how prior work by the same community is cited); (2) contradictions between aspects and how to resolve them; (3) the weakest claims that survived verification; (4) the ten most valuable lessons overall, ranked, each with its target (${TARGET_TEXT}) and source aspect. Each card carries quote_check: ${LEVEL_NOTE}. You may open the calibration texts to check:
${TXT_LIST}
${QUOTE_RULE}

VERIFIED ASPECTS (JSON): ${verifiedJson}

READER CARDS (JSON): ${cardsJson}`
}

const derived = {
  workflow: 'venue-writing-calibration',
  venue: V.name,
  papers: N,
  own_keys: OWN_KEYS,
  targets: TARGETS,
  bar_columns: Object.keys(BAR_PROPS),
  norms: ASPECTS.map(applicability),
  workers: WORKERS,
  quote_dir: QDIR,
}

if (N < 6) log(`only ${N} calibration papers: calibration-study.md asks for six to nine, and with ${N} the two-thirds threshold is ${thr(N)}`)

// ---------------------------------------------------------------- dry run: prompts and schemas, no agent
const entry = (label, phase, schema, kind, prompt) => ({ label, phase, schema, class: WORKERS[kind].class, model: modelOf(kind), prompt })
if (DRY) {
  const CARDS_PH = `<READER CARDS: the JSON array of the ${N} reader cards, each with its quote_check>`
  const dryJob = (name, sources) => quoteJob(name, sources, [])
  log(`dry run: ${N} readers and ${N} quote checks, ${ASPECTS.length} synthesizers, ${ASPECTS.length} synthesis quote checks, ${ASPECTS.length} checkers, up to ${ASPECTS.length} final quote checks and 1 critic; no agent called`)
  return {
    dry_run: true,
    derived,
    schemas: { card: CARD_SCHEMA, quote_check: QCHK_SCHEMA, synthesis: SYN_SCHEMA, verified: VER_SCHEMA, critic: CRIT_SCHEMA },
    prompts: [
      ...PAPERS.map(p => entry(`read:${p.key}`, 'Read', 'card', 'read', readerPrompt(p))),
      ...PAPERS.map(p => entry(`quotes:${p.key}`, 'Quotes', 'quote_check', 'quotes', quotePrompt(dryJob(`card-${fileKey(p.key)}`, [{ flag: '--text', key: p.key, path: p.txt }]), `<QUOTES: the quotes of the card returned by read:${p.key}, as [{id, key, quote}]>`))),
      ...ASPECTS.map(asp => entry(`synth:${asp.key}`, 'Synthesize', 'synthesis', 'synth', synthPrompt(asp, CARDS_PH))),
      ...ASPECTS.map(asp => entry(`quotes:synth:${asp.key}`, 'Quotes', 'quote_check', 'quotes', quotePrompt(dryJob(`synth-${fileKey(asp.key)}`, ALL_SOURCES), `<QUOTES: the quotes of the synthesis returned by synth:${asp.key}, as [{id, key, quote}]>`))),
      ...ASPECTS.map(asp => entry(`verify:${asp.key}`, 'Verify', 'verified', 'verify', verifyPrompt(asp, `<SYNTHESIS: the JSON object returned by synth:${asp.key}>`, `<QUOTE CHECK: status, counts, levels and flagged rows of quotes:synth:${asp.key}>`))),
      ...ASPECTS.map(asp => entry(`quotes:final:${asp.key}`, 'Quotes', 'quote_check', 'quotes', quotePrompt(dryJob(`verified-${fileKey(asp.key)}`, ALL_SOURCES), `<QUOTES: the quotes verify:${asp.key} repaired or added (not in its synthesis); this call is skipped when there are none>`))),
      entry('critic', 'Critique', 'critic', 'critic', criticPrompt(ASPECTS.length, '<VERIFIED ASPECTS: JSON list of {aspect, title, verified}>', CARDS_PH)),
    ],
  }
}

// ---------------------------------------------------------------- run
phase('Read')
const readResults = await pipeline(
  PAPERS,
  p => agent(readerPrompt(p), { label: `read:${p.key}`, phase: 'Read', schema: CARD_SCHEMA, model: modelOf('read') }),
  (card, p) => (card ? runQuoteJob(cardJob(p, card), `quotes:${p.key}`, 'Quotes').then(check => ({ key: p.key, card, check })) : null),
)
const readDone = readResults.filter(Boolean)
const cards = readDone.map(r => r.card)
const missing = PAPERS.filter((p, i) => !readResults[i]).map(p => p.key)
const cardChecks = Object.fromEntries(readDone.map(r => [r.key, r.check]))
log(`${cards.length}/${N} reader cards${missing.length ? '; missing: ' + missing.join(', ') : ''}; card quotes ${readDone.reduce((a, r) => a + r.check.quotes, 0)}, flagged ${readDone.reduce((a, r) => a + r.check.flagged.length, 0)}${readDone.some(r => r.check.status !== 'checked') ? `; unchecked: ${readDone.filter(r => r.check.status !== 'checked').map(r => r.key).join(', ')}` : ''}`)
const cardsJson = JSON.stringify(readDone.map(r => Object.assign({}, r.card, { quote_check: { status: r.check.status, reason: r.check.reason, levels: r.check.levels } })))

const aspectResults = await pipeline(
  ASPECTS,
  asp => agent(synthPrompt(asp, cardsJson), { label: `synth:${asp.key}`, phase: 'Synthesize', schema: SYN_SCHEMA, model: modelOf('synth') }),
  (syn, asp) => {
    if (!syn) return null
    const job = synthJob(asp, syn)
    return runQuoteJob(job, `quotes:synth:${asp.key}`, 'Quotes').then(check => ({ syn, job, check }))
  },
  (s, asp) => agent(verifyPrompt(asp, s.syn, s.check), { label: `verify:${asp.key}`, phase: 'Verify', schema: VER_SCHEMA, model: modelOf('verify') })
    .then(v => (v ? Object.assign({}, s, { verified: v }) : null)),
  (s, asp) => runQuoteJob(finalJob(asp, s.verified, s.job.items), `quotes:final:${asp.key}`, 'Quotes')
    .then(fin => ({ aspect: asp.key, title: asp.title, synth: s.syn, verified: s.verified, synth_check: s.check, final_check: fin })),
)
const doneFull = aspectResults.filter(Boolean)
const done = doneFull.map(d => ({ aspect: d.aspect, title: d.title, synth: d.synth, verified: d.verified }))
const dropped = ASPECTS.filter((asp, i) => !aspectResults[i]).map(asp => asp.key)
const finalFlagged = doneFull.flatMap(d => d.final_check.flagged.map(f => `${d.aspect}: ${f.id} (${f.level})`))
log(`${done.length}/${ASPECTS.length} aspects synthesized and verified${dropped.length ? '; not completed: ' + dropped.join(', ') : ''}${finalFlagged.length ? `; quotes still flagged after verification: ${finalFlagged.join('; ')}` : ''}`)

phase('Critique')
const critic = await agent(
  criticPrompt(done.length, JSON.stringify(done.map(d => ({ aspect: d.aspect, title: d.title, verified: d.verified }))), cardsJson),
  { label: 'critic', phase: 'Critique', schema: CRIT_SCHEMA, model: modelOf('critic') },
)

const quote_checks = {
  cards: cardChecks,
  syntheses: Object.fromEntries(doneFull.map(d => [d.aspect, d.synth_check])),
  verified: Object.fromEntries(doneFull.map(d => [d.aspect, d.final_check])),
  still_flagged: finalFlagged,
}
return { cards, missing, quote_checks, aspects: done, critic, derived }
