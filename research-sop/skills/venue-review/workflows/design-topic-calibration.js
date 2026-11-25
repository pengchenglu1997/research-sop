export const meta = {
  name: 'venue-design-topic-calibration',
  description: "Topic-and-design pass of a venue calibration study: read the venue's accepted papers for topic selection and study design, calibrate the venue bar, and map it onto the user's drafts or designs and pipeline within the researcher's settled spine (all facts from args; runs alone at Phase 0 with no own papers and no digest; dry_run returns the prompts)",
  whenToUse: 'Before a topic is chosen for a venue (research SOP Phase 0) or before the Phase 2 exit at an uncalibrated venue. Args and run order: <plugin>/skills/venue-review/workflows/README.md',
  phases: [
    { title: 'Read', detail: 'one reader per calibration paper: topic and design card with verbatim quotes' },
    { title: 'Quotes', detail: 'verify_quotes.py over every quote of the cards, the syntheses and the verified syntheses' },
    { title: 'Synthesize', detail: 'one synthesizer per aspect, e.g. topic selection; study design and its bar; implications for the pipeline' },
    { title: 'Verify', detail: 'adversarial check per aspect: the quotes the script flagged, counts, constraints' },
    { title: 'Critique', detail: 'completeness critic, ranked lessons, pivot flags' },
  ],
}

// Every venue, project and researcher fact comes from args or from the profile files they name
// (schema in README.md beside this file). Nothing about any project is written here.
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
    "design-topic-calibration": { "read": "extract", "quotes": "fetch", "synth": "judge", "verify": "judge", "critic": "judge" }
  }
}
// workers:end
const WF_KEY = 'design-topic-calibration'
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
const C = A.context || {}
const rawPapers = Array.isArray(A.papers) ? A.papers : []
const rawOwn = A.own == null ? [] : A.own
const rawAspects = Array.isArray(A.aspects) ? A.aspects : []
const problems = []
if (!V.name) problems.push('venue.name is required')
if (!V.cfp_text) problems.push('venue.cfp_text is required: quote the fetched scope, desk-reject and policy clauses of the CFP')
if (!V.cfp_url) problems.push('venue.cfp_url is required')
if (!V.fetched) problems.push('venue.fetched (the fetch date) is required')
if (!V.profile && !HOME_ROOT) problems.push('venue.profile (path of the venue profile) or home_root (the research-home path) is required')
if (!A.out_dir) problems.push('out_dir (the study folder, e.g. outputs/reviews/<venue>-calibration-<date>; the quote checks are written under it) is required')
if (!rawPapers.length) problems.push('papers must list the calibration papers')
for (const [i, p] of rawPapers.entries()) if (!p || !p.key || !p.txt) problems.push(`papers[${i}] needs key and txt`)
if (!Array.isArray(rawOwn)) problems.push('own must be an array (it may be empty)')
for (const [i, o] of (Array.isArray(rawOwn) ? rawOwn : []).entries()) if (!o || !o.key || !o.text) problems.push(`own[${i}] needs key and text`)
if (!rawAspects.length) problems.push('aspects must list at least one aspect')
if (!Array.isArray(A.lens_files) || !A.lens_files.length) problems.push('lens_files must list the rule files a synthesizer applies when an aspect names none: the idea-evaluation rules this study measures (its object, named here and nowhere in this script)')
for (const [i, a] of rawAspects.entries()) if (!a || !a.key || !a.title || !a.scope) problems.push(`aspects[${i}] needs key, title and scope`)
for (const [name, list] of [['papers', rawPapers], ['own', Array.isArray(rawOwn) ? rawOwn : []], ['aspects', rawAspects]]) {
  const d = dupes(list.filter(Boolean).map(x => String(x.key)))
  if (d.length) problems.push(`duplicate ${name} keys: ${d.join(', ')}`)
}
if (problems.length) throw new Error(`Invalid args for venue-design-topic-calibration:\n- ${problems.join('\n- ')}\nSee ${PLUGIN}/skills/venue-review/workflows/README.md`)

// ---------------------------------------------------------------- normalized inputs
const PAPERS = rawPapers.map(p => ({
  key: String(p.key), txt: slash(p.txt), pdf: p.pdf ? slash(p.pdf) : '', note: p.note || '',
  excluded_axes: Array.isArray(p.excluded_axes) ? p.excluded_axes.map(String) : [],
}))
const OWN = rawOwn.map(o => ({
  key: String(o.key), title: o.title || '', text: slash(o.text), note: o.note || '',
  design_sections: Array.isArray(o.design_sections) ? o.design_sections.map(String) : [],
}))
const ASPECTS = rawAspects.map(a => ({
  key: String(a.key), title: a.title, scope: a.scope,
  skill_files: (Array.isArray(a.skill_files) ? a.skill_files : a.skill_files ? [a.skill_files] : []).map(slash),
}))
const ASPECT_KEYS = new Set(ASPECTS.map(a => a.key))
const LENS = (Array.isArray(A.lens_files) ? A.lens_files : []).map(slash)
const N = PAPERS.length
const DIGEST = A.digest ? slash(A.digest) : ''
const REPO = A.repo_root ? slash(A.repo_root) : ''
const RFILE = C.researcher_file ? slash(C.researcher_file) : ''
const PFILE = C.project_profile_file ? slash(C.project_profile_file) : ''
const OUT = slash(A.out_dir).replace(/\/+$/, '')
const QDIR = `${OUT}/quote-checks`

// Own drafts or design documents: bar-table columns are generated from their keys.
const OWN_KEYS = OWN.map(o => o.key)
const col = k => `own_${k.replace(/[^A-Za-z0-9_]/g, '_')}`
const OWN_COLS = OWN_KEYS.map(col)
if (dupes(OWN_COLS).length) throw new Error(`Invalid args for venue-design-topic-calibration: own keys ${OWN_KEYS.join(', ')} collide as columns`)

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
  let s = `below ${a.threshold} of the ${a.applicable} applicable papers`
  if (a.flagged.length) s += ` (or below two-thirds, rounded down, of the papers that remain on an axis where ${andList(a.flagged.map(f => f.key))} ${a.flagged.length > 1 ? 'are' : 'is'} left out)`
  return s
}

// ---------------------------------------------------------------- schemas
const S = { type: 'string' }
const STRS = { type: 'array', items: S }
const EVID = { type: 'array', items: { type: 'object', properties: { paper: S, quote: S }, required: ['paper', 'quote'] } }

const CARD = {
  type: 'object',
  properties: {
    paper: S,
    topic: {
      type: 'object',
      properties: {
        phenomenon: S,
        platform_or_system: S,
        why_now: S,
        why_it_matters: S,
        case_selection_rationale: S,
        novelty_argument: S,
        scope_breadth: S,
        community_fit: S,
        rq_type: S,
        policy_fit: S,
      },
      required: ['phenomenon', 'platform_or_system', 'why_now', 'why_it_matters', 'case_selection_rationale', 'novelty_argument', 'scope_breadth', 'community_fit', 'rq_type', 'policy_fit'],
    },
    design: {
      type: 'object',
      properties: {
        family: S,
        unit_of_analysis: S,
        data_source_and_access: S,
        sampling_and_n: S,
        comparison_or_counterfactual: S,
        what_varies: S,
        controls: S,
        repetitions_and_stability: S,
        systems_or_models: S,
        human_validation: S,
        statistics: S,
        preregistration: S,
        robustness: S,
        threats_acknowledged: S,
        cannot_separate: S,
        ethics_and_access: S,
        cost_scale: S,
      },
      required: ['family', 'unit_of_analysis', 'data_source_and_access', 'sampling_and_n', 'comparison_or_counterfactual', 'what_varies', 'controls', 'repetitions_and_stability', 'systems_or_models', 'human_validation', 'statistics', 'preregistration', 'robustness', 'threats_acknowledged', 'cannot_separate', 'ethics_and_access', 'cost_scale'],
    },
    minimal_bar: S,
    weaknesses_that_got_through: STRS,
    quotes: { type: 'array', items: { type: 'object', properties: { field: S, quote: S }, required: ['field', 'quote'] } },
    borrowable: { type: 'array', items: { type: 'object', properties: { target: S, move: S, source_quote: S }, required: ['target', 'move', 'source_quote'] } },
    not_to_borrow: STRS,
  },
  required: ['paper', 'topic', 'design', 'minimal_bar', 'weaknesses_that_got_through', 'quotes', 'borrowable', 'not_to_borrow'],
}

const REC = {
  type: 'array',
  items: {
    type: 'object',
    properties: {
      id: S, target: S, priority: { type: 'string', enum: ['high', 'medium', 'low'] },
      recommendation: S, calibration_example: EVID, rationale: S,
      cost: S, risk: S, pivot_level: { type: 'boolean' },
    },
    required: ['id', 'target', 'priority', 'recommendation', 'calibration_example', 'rationale', 'cost', 'risk', 'pivot_level'],
  },
}
const NORMS = { type: 'array', items: { type: 'object', properties: { id: S, norm: S, papers: STRS, count: { type: 'integer' }, counterexamples: STRS, evidence: EVID }, required: ['id', 'norm', 'papers', 'count', 'counterexamples', 'evidence'] } }
const FREE = { type: 'array', items: { type: 'object', properties: { dimension: S, spread: S, papers: STRS }, required: ['dimension', 'spread', 'papers'] } }
const BAR_PROPS = { axis: S, calibration_practice: S }
for (const c of OWN_COLS) BAR_PROPS[c] = S
BAR_PROPS.gap = S
BAR_PROPS.norm_or_free = { type: 'string', enum: ['norm', 'free variable', 'n/a'] }
const BAR = { type: 'array', items: { type: 'object', properties: BAR_PROPS, required: Object.keys(BAR_PROPS) } }
const AMEND = { type: 'array', items: { type: 'object', properties: { skill_file: S, proposed_rule: S, evidence: S }, required: ['skill_file', 'proposed_rule', 'evidence'] } }
const PIPE = { type: 'array', items: { type: 'object', properties: { project: S, venue_fit: S, policy_risk: S, design_gaps_vs_bar: S, over_engineering_vs_bar: S, recommendation: S, pivot_level: { type: 'boolean' } }, required: ['project', 'venue_fit', 'policy_risk', 'design_gaps_vs_bar', 'over_engineering_vs_bar', 'recommendation', 'pivot_level'] } }

const SYN = {
  type: 'object',
  properties: { aspect: S, norms: NORMS, free_variables: FREE, bar_table: BAR, recommendations: REC, pipeline: PIPE, skill_amendments: AMEND, caveats: S },
  required: ['aspect', 'norms', 'free_variables', 'bar_table', 'recommendations', 'pipeline', 'skill_amendments', 'caveats'],
}
const VER = {
  type: 'object',
  properties: {
    aspect: S,
    check_log: { type: 'array', items: { type: 'object', properties: { item_id: S, verdict: { type: 'string', enum: ['kept', 'corrected', 'dropped', 'demoted'] }, reason: S }, required: ['item_id', 'verdict', 'reason'] } },
    quotes_checked: { type: 'integer' }, quotes_failed: EVID,
    norms: NORMS, free_variables: FREE, bar_table: BAR, recommendations: REC, pipeline: PIPE, skill_amendments: AMEND,
    summary: S,
  },
  required: ['aspect', 'check_log', 'quotes_checked', 'quotes_failed', 'norms', 'free_variables', 'bar_table', 'recommendations', 'pipeline', 'skill_amendments', 'summary'],
}
const CRIT = {
  type: 'object',
  properties: {
    missing: { type: 'array', items: { type: 'object', properties: { aspect: S, why: S, evidence: S }, required: ['aspect', 'why', 'evidence'] } },
    contradictions: { type: 'array', items: { type: 'object', properties: { between: S, issue: S, resolution: S }, required: ['between', 'issue', 'resolution'] } },
    top_ten: { type: 'array', items: { type: 'object', properties: { rank: { type: 'integer' }, lesson: S, target: S, source: S }, required: ['rank', 'lesson', 'target', 'source'] } },
    pivot_flags: { type: 'array', items: { type: 'object', properties: { item: S, why_it_is_pivot_level: S }, required: ['item', 'why_it_is_pivot_level'] } },
    overall: S,
  },
  required: ['missing', 'contradictions', 'top_ten', 'pivot_flags', 'overall'],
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
const QUOTE_RULE = `Every quote must be copied verbatim from the source file (rejoining hyphenated or line-broken words only). Never paraphrase inside a quote. If something is not stated, write "not stated". Do not search the web and do not edit any file.`

const PROFILES = []
const WHERE = []
if (RFILE) {
  PROFILES.push(`the researcher profile ${RFILE}`)
  WHERE.push('the researcher profile sections "## Spine", "## Methodological commitments", "## Portfolio" and "## Own papers"')
}
if (PFILE) {
  PROFILES.push(`the project profile in ${PFILE}`)
  WHERE.push('the project profile block "## Project profile" (fields papers, lines, spine_fit, commitments_applied, priority_rank)')
}
const PROFILE_TEXT = andList(PROFILES)
const REVIEW = RFILE ? 'the next scheduled idea review named in the researcher profile (Portfolio section)' : "the user's next review of the research direction"

const SPINE = PROFILES.length
  ? `Standing constraints from the user: read ${PROFILE_TEXT}, in particular ${andList(WHERE)}. The spine recorded there is settled; the direction is not changed mid-execution; any recommendation that would change the research direction or topic of a committed project is pivot-level and is only flagged for ${REVIEW}, never built out. Respect the priority ladder recorded in the Portfolio section. If a section or field is missing, say so in caveats; do not guess it and do not read any project memory.`
  : `Standing constraints: no researcher or project profile was given, so no spine, priority ladder or protected methodological commitment is known; still treat any recommendation that would change the direction or topic of a committed project as pivot-level, flag it for ${REVIEW}, and never build it out.`

const PROTECTED = PROFILES.length
  ? `do not call a protected methodological commitment (the Methodological commitments section of the researcher profile, as applied in the project profile field commitments_applied) over-engineering merely because accepted papers lack it; when no commitment is recorded there, no exemption applies`
  : 'no protected methodological commitment was given, so no exemption applies'

const CFP = `${V.name} scope, fetched ${V.fetched} from ${V.cfp_url}: ${V.cfp_text}`
const TXT = PAPERS.map(p => `- ${p.key}: ${p.txt}`).join('\n')
const OWN_LIST = andList(OWN.map(o => `${o.key} ${o.text}${o.design_sections.length ? ` (sections ${o.design_sections.join(', ')})` : ''}`))
const OWN_PATHS = andList(OWN.map(o => `${o.key} ${o.text}`))
const TARGET_TEXT = andList([...OWN_KEYS, ...(PROFILES.length ? ['a paper or project named in the profiles'] : []), 'general'], 'or')
const VPROFILE = slash(V.profile || `${HOME_ROOT}/venues/${String(V.name).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}.md`)

function ownReaderLine() {
  if (!OWN.length) return 'There is no own draft or design document yet; describe the paper on its own terms.'
  return `The user's own ${OWN.length === 1 ? 'draft or design document' : 'drafts or design documents'}, for comparison only (skim the design sections so you know what the user does): ${OWN.map(o => `${o.key}${o.note ? ` (${o.note})` : ''} ${o.text}${o.design_sections.length ? ` (sections ${o.design_sections.join(', ')})` : ''}`).join('; ')}.`
}

function readerPrompt(p) {
  return `You are reading one accepted ${V.name} paper to learn how it chose its topic and designed its study, so that the user can calibrate topic choices and study designs for this venue. Paper key: ${p.key}. Full text: ${p.txt}. Read all of it, including appendix and checklist. ${p.note}
${ownReaderLine()}
${CFP}
Fill the schema for ${p.key}:
- topic: what phenomenon, which platform or system, why now, why it matters (quote), why this case was chosen (quote or "not stated"), how novelty is argued (new data, new measure, new platform, a contradiction in prior work, scale, first-of-its-kind), how broad or narrow the scope is, how it fits the research community the CFP describes (for example, which disciplines or approaches it blends), what kind of RQ (descriptive, measurement, comparative, causal, method), and how it sits with the scope and policy clauses quoted above (for example a policy on papers about LLMs), or "n/a" if none applies.
- design: every field; be concrete (numbers, counts, versions). "comparison_or_counterfactual" is what each headline result is compared against. "cannot_separate" is what the authors say (or what is evident) the design cannot distinguish.
- minimal_bar: what this paper shows ${V.name} accepted as sufficient design (and what it lacked but still got in).
- weaknesses_that_got_through: design weaknesses a strict reviewer would raise that did not prevent acceptance.
- quotes: the verbatim quotes behind your key claims (field + quote).
- borrowable: concrete design or topic moves the user's work could copy (target one of: ${TARGET_TEXT}), each with a verbatim source quote.
- not_to_borrow: practices weaker than what ${OWN.length ? 'the user already does' : 'the research SOP already requires'}.
Describe what the paper does, not what it should do. A script checks every quote field against the text file after you return. ${QUOTE_RULE}`
}

function synthPrompt(asp, cards) {
  const inputs = [`${N} design-and-topic cards (JSON below), built from full texts with verbatim quotes. Each card carries quote_check: ${LEVEL_NOTE}. A NOT_FOUND quote is not evidence; confirm a WINDOW, PARTS or UNCHECKED quote in the text file before you use it.`]
  if (DIGEST) inputs.push(`The earlier writing-calibration digest (norms already verified for prose, structure and transparency): ${DIGEST}. Do not repeat its writing findings; use it only for context.`)
  if (OWN.length) inputs.push(`The user's own drafts or design documents in clean text: ${OWN_LIST}. Read their design and methods sections in full.`)
  if (PROFILES.length) {
    inputs.push(`The user's pipeline: the projects and papers named in ${PROFILE_TEXT}, with their status and lines (read the parts your aspect needs).${REPO ? ` Plan files may exist in the repository; you may search ${REPO} with Glob/Grep (read-only) for plan files (for example plan-v*.md) of those projects.` : ''}`)
  } else if (REPO) {
    inputs.push(`You may search ${REPO} with Glob/Grep (read-only) for the project's plan files (for example plan-v*.md).`)
  }
  inputs.push(`Skills to apply: ${(asp.skill_files.length ? asp.skill_files : LENS).join('; ')}`)
  inputs.push(`Calibration texts for checking quotes:\n${TXT}`)
  return `You are synthesizing, across ${N} accepted ${V.name} papers, one aspect of topic selection and study design, and mapping it onto ${OWN.length || PROFILES.length ? "the user's work" : 'a new study at this venue'}.
ASPECT: ${asp.title}
SCOPE: ${asp.scope}
Inputs:
${inputs.map((x, i) => `${i + 1}. ${x}`).join('\n')}
${CFP}
${SPINE}
Tasks:
1. norms: practices that ${normRule(asp)}. Each with papers, count, counterexamples, 1-3 verbatim quotes.
2. free_variables: where the papers vary widely.
3. bar_table: axis by axis, what the calibration papers do, ${OWN.length ? `what each own draft or design does (columns ${andList(OWN_COLS)})` : 'what a new study must meet (there is no own draft or design yet, so the table has no own columns)'}, the gap, norm or free variable. Mark both under-shoot (below the venue bar) and over-shoot (effort far beyond what any accepted paper does, where the effort does not buy reviewer credit).
4. recommendations: concrete and prioritized, each with a calibration example (paper + verbatim quote), the rationale, cost, risk, and pivot_level (true only if it would change a committed project's direction or topic).
5. pipeline: ${PROFILES.length ? 'for each project named in the profiles that your aspect bears on, venue fit, policy risk (against the CFP clauses above), design gaps and over-engineering against the bar, and a recommendation that stays within the spine (pivot_level true if it would not)' : 'leave it empty; no profile names a pipeline'}.
6. skill_amendments: rules for the skill files listed under Skills to apply, the research SOP (the unit of the phase the rule concerns under ${PLUGIN}/rules/sop/: phase-0.md for topic choice, phase-2.md for research design, phase-3.md for data and measurement, phase-4.md for analysis; cross-cutting.md for a rule of every phase), or the venue profile (${VPROFILE}), only where a verified norm supports them.
7. caveats.
Be specific and evidence-backed; generic methods advice without a calibration example is not wanted. A script checks every quote of your synthesis against the texts after you return. ${QUOTE_RULE}

CARDS (JSON): ${cards}`
}

function verifyPrompt(asp, syn, check) {
  const synJson = typeof syn === 'string' ? syn : JSON.stringify(syn)
  const checkJson = typeof check === 'string' ? check : JSON.stringify({ status: check.status, reason: check.reason, counts: check.counts, levels: check.levels, flagged: check.flagged })
  const checks = []
  checks.push(PROFILES.length ? `- Pipeline claims: check them against ${PROFILE_TEXT}.` : '- Pipeline rows: no profile was given, so drop any pipeline row.')
  return `You are an adversarial checker for one aspect of a topic-and-design calibration (aspect: ${asp.title}). Break it, then return the corrected version.
- Quotes: a script (verify_quotes.py) has already checked every quote of the synthesis against the paper texts${OWN.length ? ` and the own texts (${OWN_PATHS})` : ''}; its result is QUOTE CHECK below (${LEVEL_NOTE}). Do not re-check a quote the script found. Read only the rows in its "flagged" list (NOT_FOUND; WINDOW, its weakest match; PARTS with bracketed text the source lacks; UNCHECKED where the check did not run): find each in the named text (Grep a distinctive 6-10 word substring, case-insensitive, allowing for hyphenation and ligatures) and decide whether it stands. List every failed quote in quotes_failed; quotes_checked is the number of flagged rows you read. Paper texts:
${TXT}
${checks.join('\n')}
- Failed quote: repair it from the file or drop the item. A quote you repair or add is checked by the script again after you return.
- Norm counts: re-check doubtful ones; a norm ${demoteRule(asp)} is demoted to a free variable.
- Recommendations and pipeline rows: drop or correct any that rest on a single paper while presented as a norm, contradict most calibration papers, misdescribe the user's design or pipeline, or would change a committed project's direction without pivot_level=true. ${SPINE}
- Over-engineering claims: keep only those where no calibration paper does anything comparable AND the effort plausibly buys no reviewer credit; ${PROTECTED}; say instead what such work costs and what reviewers can see of it.
- Skill amendments: keep only those resting on a verified norm.
Default to dropping what you cannot verify. Return the corrected synthesis in full, with the check log and a summary. ${QUOTE_RULE}

QUOTE CHECK (JSON): ${checkJson}

SYNTHESIS (JSON): ${synJson}`
}

function criticPrompt(nAspects, verifiedJson, cardsJson) {
  const onto = []
  if (OWN.length) onto.push(`the user's own drafts or designs (${OWN_PATHS})`)
  if (PROFILES.length) onto.push(`the user's pipeline (${PROFILE_TEXT})`)
  return `You are the completeness critic for a topic-and-design calibration: ${N} accepted ${V.name} papers were read for how they chose topics and designed studies, and ${nAspects} verified syntheses map the venue's bar onto ${onto.length ? andList(onto) : 'a new study at this venue'}.
${SPINE}
${CFP}
Find: (1) aspects of topic choice or design nobody covered although the cards show notable practice (for example sampling frames, temporal validity and model versioning, platform access and ToS, human-subject components, triangulation with a second data source, dataset release as contribution, negative results); (2) contradictions between the ${nAspects} aspects and how to resolve them; (3) the ten most valuable lessons overall, ranked, each with its target (${TARGET_TEXT}) and source; (4) pivot_flags: every item anywhere that is pivot-level, so the user can route it to ${REVIEW} instead of acting now. Each card carries quote_check: ${LEVEL_NOTE}. You may open the calibration texts:
${TXT}
${QUOTE_RULE}

VERIFIED ASPECTS (JSON): ${verifiedJson}

CARDS (JSON): ${cardsJson}`
}

const derived = {
  workflow: 'venue-design-topic-calibration',
  venue: V.name,
  papers: N,
  own_keys: OWN_KEYS,
  bar_columns: Object.keys(BAR_PROPS),
  digest: DIGEST || null,
  profiles: { researcher_file: RFILE || null, project_profile_file: PFILE || null },
  norms: ASPECTS.map(applicability),
  workers: WORKERS,
  quote_dir: QDIR,
}

if (N < 6) log(`only ${N} calibration papers: calibration-study.md asks for six to nine, and with ${N} the two-thirds threshold is ${thr(N)}`)

// ---------------------------------------------------------------- dry run: prompts and schemas, no agent
const entry = (label, phase, schema, kind, prompt) => ({ label, phase, schema, class: WORKERS[kind].class, model: modelOf(kind), prompt })
if (DRY) {
  const CARDS_PH = `<CARDS: the JSON array of the ${N} design-and-topic cards, each with its quote_check>`
  const dryJob = (name, sources) => quoteJob(name, sources, [])
  log(`dry run: ${N} readers and ${N} quote checks, ${ASPECTS.length} synthesizers, ${ASPECTS.length} synthesis quote checks, ${ASPECTS.length} checkers, up to ${ASPECTS.length} final quote checks and 1 critic; no agent called`)
  return {
    dry_run: true,
    derived,
    schemas: { card: CARD, quote_check: QCHK_SCHEMA, synthesis: SYN, verified: VER, critic: CRIT },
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
  p => agent(readerPrompt(p), { label: `read:${p.key}`, phase: 'Read', schema: CARD, model: modelOf('read') }),
  (card, p) => (card ? runQuoteJob(cardJob(p, card), `quotes:${p.key}`, 'Quotes').then(check => ({ key: p.key, card, check })) : null),
)
const readDone = readResults.filter(Boolean)
const cards = readDone.map(r => r.card)
const missing = PAPERS.filter((p, i) => !readResults[i]).map(p => p.key)
const cardChecks = Object.fromEntries(readDone.map(r => [r.key, r.check]))
log(`${cards.length}/${N} cards${missing.length ? '; missing: ' + missing.join(', ') : ''}; card quotes ${readDone.reduce((a, r) => a + r.check.quotes, 0)}, flagged ${readDone.reduce((a, r) => a + r.check.flagged.length, 0)}${readDone.some(r => r.check.status !== 'checked') ? `; unchecked: ${readDone.filter(r => r.check.status !== 'checked').map(r => r.key).join(', ')}` : ''}`)
const cardsJson = JSON.stringify(readDone.map(r => Object.assign({}, r.card, { quote_check: { status: r.check.status, reason: r.check.reason, levels: r.check.levels } })))

const aspects = await pipeline(
  ASPECTS,
  asp => agent(synthPrompt(asp, cardsJson), { label: `synth:${asp.key}`, phase: 'Synthesize', schema: SYN, model: modelOf('synth') }),
  (syn, asp) => {
    if (!syn) return null
    const job = synthJob(asp, syn)
    return runQuoteJob(job, `quotes:synth:${asp.key}`, 'Quotes').then(check => ({ syn, job, check }))
  },
  (s, asp) => agent(verifyPrompt(asp, s.syn, s.check), { label: `verify:${asp.key}`, phase: 'Verify', schema: VER, model: modelOf('verify') })
    .then(v => (v ? Object.assign({}, s, { verified: v }) : null)),
  (s, asp) => runQuoteJob(finalJob(asp, s.verified, s.job.items), `quotes:final:${asp.key}`, 'Quotes')
    .then(fin => ({ aspect: asp.key, title: asp.title, synth: s.syn, verified: s.verified, synth_check: s.check, final_check: fin })),
)
const doneFull = aspects.filter(Boolean)
const done = doneFull.map(d => ({ aspect: d.aspect, title: d.title, synth: d.synth, verified: d.verified }))
const dropped = ASPECTS.filter((asp, i) => !aspects[i]).map(asp => asp.key)
const finalFlagged = doneFull.flatMap(d => d.final_check.flagged.map(f => `${d.aspect}: ${f.id} (${f.level})`))
log(`${done.length}/${ASPECTS.length} aspects verified${dropped.length ? '; not completed: ' + dropped.join(', ') : ''}${finalFlagged.length ? `; quotes still flagged after verification: ${finalFlagged.join('; ')}` : ''}`)

phase('Critique')
const critic = await agent(
  criticPrompt(done.length, JSON.stringify(done.map(d => ({ aspect: d.aspect, title: d.title, verified: d.verified }))), cardsJson),
  { label: 'critic', phase: 'Critique', schema: CRIT, model: modelOf('critic') },
)

const quote_checks = {
  cards: cardChecks,
  syntheses: Object.fromEntries(doneFull.map(d => [d.aspect, d.synth_check])),
  verified: Object.fromEntries(doneFull.map(d => [d.aspect, d.final_check])),
  still_flagged: finalFlagged,
}
return { cards, missing, quote_checks, aspects: done, critic, derived }
