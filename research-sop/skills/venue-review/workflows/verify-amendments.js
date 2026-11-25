export const meta = {
  name: 'verify-amendments',
  description: 'Adversarially verify skill amendments applied after a venue calibration study (fidelity, internal consistency, numbers) across every amended file; with args.recheck, confirm the fixes after a first pass (all facts from args; dry_run returns the prompts)',
  whenToUse: 'Step 6 of the calibration study, after approved amendments are applied with backups, and again after fixing its findings. Args: <plugin>/skills/venue-review/workflows/README.md',
  phases: [
    { title: 'Check', detail: 'three independent checkers: fidelity, consistency, numbers' },
    { title: 'Recheck', detail: 'after fixes: resolution audit and a fresh consistency sweep (only with args.recheck)' },
  ],
}

// Every venue and file fact comes from args (schema in README.md beside this file).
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
// The numbers check is a mechanical check against a written rule; the others are judgment.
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
    "verify-amendments": { "fidelity": "judge", "consistency": "judge", "numbers": "extract", "resolution": "judge", "sweep": "judge" }
  }
}
// workers:end
const WF_KEY = 'verify-amendments'
const CALL_KINDS = ['fidelity', 'consistency', 'numbers', 'resolution', 'sweep']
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

function andList(xs) {
  if (xs.length <= 1) return xs.join('')
  return `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`
}

// ---------------------------------------------------------------- args check
const V = A.venue || {}
const rawFiles = Array.isArray(A.files) ? A.files : []
const RC = A.recheck || null
const problems = []
if (!V.name) problems.push('venue.name is required')
if (!V.fetched) problems.push('venue.fetched (the date the venue facts were fetched) is required')
if (!V.profile && !HOME_ROOT) problems.push('venue.profile (path of the venue profile) or home_root (the research-home path) is required')
if (!A.amendments) problems.push('amendments (the file of verified amendment texts) is required')
if (!rawFiles.length) problems.push('files must list every amended file as {path, backup}; backup is null for a new file')
for (const [i, f] of rawFiles.entries()) if (!f || !f.path || !('backup' in f)) problems.push(`files[${i}] needs path and backup (null for a new file)`)
if (RC && !RC.findings) problems.push('recheck.findings (the first-pass findings file) is required for a recheck')
if (problems.length) throw new Error(`Invalid args for verify-amendments:\n- ${problems.join('\n- ')}\nSee ${PLUGIN}/skills/venue-review/workflows/README.md`)

// ---------------------------------------------------------------- normalized inputs
const FILES = rawFiles.map(f => ({ path: slash(f.path), backup: f.backup ? slash(f.backup) : null }))
const RELATED = (Array.isArray(A.related) ? A.related : []).map(slash)
const OWN_KEYS = (Array.isArray(A.own) ? A.own : []).map(o => String(o && o.key != null ? o.key : o))
const NOTES = A.check_notes || {}
const AMEND = slash(A.amendments)
const REPORT = A.report ? slash(A.report) : ''
const DIGEST = A.digest ? slash(A.digest) : ''
const FACTS = V.fetch_note ? slash(V.fetch_note) : REPORT
const VPROFILE = slash(V.profile || `${HOME_ROOT}/venues/${String(V.name).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}.md`)
const NEW_FILES = FILES.filter(f => !f.backup).map(f => f.path)

// ---------------------------------------------------------------- schemas
const S = { type: 'string' }
const SEV = { type: 'string', enum: ['CRITICAL', 'MAJOR', 'MINOR'] }
const FINDINGS = {
  type: 'object',
  properties: {
    checked: { type: 'integer' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: { id: S, severity: SEV, file: S, location: S, problem: S, evidence: S, fix: S },
        required: ['id', 'severity', 'file', 'location', 'problem', 'evidence', 'fix'],
      },
    },
    summary: S,
  },
  required: ['checked', 'findings', 'summary'],
}
const RECHECK = {
  type: 'object',
  properties: {
    resolved: { type: 'integer' },
    deliberate_ok: { type: 'integer' },
    open: {
      type: 'array',
      items: {
        type: 'object',
        properties: { id: S, severity: SEV, file: S, problem: S, evidence: S, fix: S },
        required: ['id', 'severity', 'file', 'problem', 'evidence', 'fix'],
      },
    },
    summary: S,
  },
  required: ['resolved', 'deliberate_ok', 'open', 'summary'],
}

// ---------------------------------------------------------------- prompt parts
const FILE_LIST = FILES.map(f => `- ${f.path}${f.backup ? ` (pre-amendment copy: ${f.backup})` : ' (new file, no backup: read it whole)'}`).join('\n')
const SOURCES = [REPORT ? `The study report is ${REPORT}.` : '', DIGEST ? `The verified synthesis digest (norms, counts, bar tables, check logs) is ${DIGEST}.` : ''].filter(Boolean).join(' ')
const SEVERITY = `Severity: CRITICAL = a rule now contradicts another rule or the evidence in a way that would make a future draft worse or wrong; MAJOR = an amendment is missing, distorted, or a number is wrong; MINOR = wording, placement or pointer problems.`
const note = k => (NOTES[k] ? `\nRun-specific points to check: ${NOTES[k]}` : '')

const COMMON = `Context: skill files were just amended with rules distilled from a verified calibration study of ${A.n_papers ? `${A.n_papers} ` : ''}accepted ${V.name} papers. The verified amendment texts are in ${AMEND}; count them first, and cover every one. The amended files, each with its pre-amendment copy, are:
${FILE_LIST}
Diff old against new (e.g. with git diff --no-index or a Python difflib script). ${SOURCES}
Rules: do not edit any file. Quote exact text for every finding (file and the sentence). Report only real problems; if something is fine, do not list it. ${SEVERITY}`

const FIDELITY = `${COMMON}

YOUR CHECK: FIDELITY. For each amendment in ${AMEND}, find where it landed in the amended files (diff old vs new) and decide whether its substance is present, complete and undistorted. Some amendments were deliberately merged, relocated to the venue profile (${VPROFILE}) with a pointer, or phrased more generally; that is acceptable if no substantive element is lost. Flag: an amendment missing; a substantive element dropped (a condition, an exception, a protected qualifier, a 'never'); a meaning changed; a rule attached to the wrong section. Also flag any edit that appears in the diff but corresponds to no amendment and is not a pointer or size update (unapproved content). Set checked to the number of amendments you checked.${note('fidelity')}`

const CONSISTENCY = `${COMMON}

YOUR CHECK: INTERNAL CONSISTENCY. Read every amended file as a whole${RELATED.length ? `, together with these related files: ${RELATED.join('; ')}` : ''}. Find contradictions or tensions the amendments introduced, for example: two different caps for the same thing (qualifier or boundary counts in the abstract; sentence-length ceilings; caption budgets); a section-template move that now conflicts with a new rule; status-word rules (preregistered vs pre-specified) stated differently in different places; a rule or list restated outside its one home (the kit states each rule once and points to it elsewhere); pointers to sections or files that do not exist; a number that holds only at ${V.name} stated as a universal rule in a venue-general file (it belongs in the venue profile, or carries its venue label there). For each, say which text should win and the minimal fix. Set checked to the number of files you read.${note('consistency')}`

const NUMBERS = `${COMMON}

YOUR CHECK: NUMBERS AND FACTS. Extract every number, count and factual claim that the amendments added to the amended files (diff old vs new, plus all of every new file${NEW_FILES.length ? `: ${NEW_FILES.join('; ')}` : ''}). For each, verify it against ${andList([DIGEST ? `the verified digest (${DIGEST})` : '', REPORT ? `the report (${REPORT})` : ''].filter(Boolean)) || 'the amendment file'}; for the venue facts about ${V.name} (page limits, checklist, AI policy and similar), check they match what ${FACTS ? FACTS : 'the amendment file'} says was fetched on ${V.fetched}${V.cfp_url ? ` from ${slash(V.cfp_url)}` : ''} (do not browse). For counts like 'k of n', check the named norm's count after verification (the checkers demoted some norms, as the check logs show; do not let a demoted norm appear as a norm). Flag wrong numbers, numbers attributed to the wrong measure, norms stated at a higher count than verified${OWN_KEYS.length ? `, and any claim about the user's own papers (${OWN_KEYS.join(', ')}) that does not match the report` : ''}. Set checked to the number of claims you verified.${note('numbers')}`

function recheckContext() {
  const dev = RC.deviations ? `\nSome suggested fixes were deliberately not followed, for these stated reasons:\n${RC.deviations}` : ''
  return `The amended skill files are listed below with their pre-amendment backups:
${FILE_LIST}${RELATED.length ? `\nRelated files: ${RELATED.join('; ')}` : ''}
A first verification pass produced the findings in ${slash(RC.findings)}; the files were then edited to fix them.${dev}${FACTS ? `\nVenue facts are backed by ${FACTS} (fetched ${V.fetched}).` : ''}
Rules: do not edit files; quote exact current text for every open item; report only real, remaining problems.`
}
const rnote = k => (RC && RC.notes && RC.notes[k] ? `\nRun-specific points to check: ${RC.notes[k]}` : '')
function resolutionPrompt() {
  return `${recheckContext()}
YOUR TASK: go through every finding in ${slash(RC.findings)}. For each, read the current files and decide: resolved; deliberately kept and the stated reason holds; or still open. Count resolved and deliberate_ok. List only the still-open ones, and any deliberate deviation whose stated reason does not hold (quote why).${rnote('resolution')}`
}
function sweepPrompt() {
  return `${recheckContext()}
YOUR TASK: a fresh consistency sweep of every amended file as a whole${RELATED.length ? ' and the related files' : ''}. Look only for contradictions, broken pointers, duplicated rules that now disagree, or numbers that disagree between files, especially any introduced by the fixes (compare against the backups where useful). Ignore anything the first pass already listed unless it is still wrong. Set resolved and deliberate_ok to 0.${rnote('consistency')}`
}

const derived = { workflow: 'verify-amendments', venue: V.name, mode: RC ? 'recheck' : 'check', files: FILES.length, new_files: NEW_FILES, related: RELATED.length, workers: WORKERS }

// ---------------------------------------------------------------- dry run: prompts and schemas, no agent
if (DRY) {
  log(`dry run: ${RC ? 'recheck' : 'check'} mode, ${FILES.length} amended files; no agent called`)
  const prompts = RC
    ? [
        { label: 'recheck:resolution', phase: 'Recheck', schema: 'recheck', model: modelOf('resolution'), prompt: resolutionPrompt() },
        { label: 'recheck:consistency', phase: 'Recheck', schema: 'recheck', model: modelOf('sweep'), prompt: sweepPrompt() },
      ]
    : [
        { label: 'check:fidelity', phase: 'Check', schema: 'findings', model: modelOf('fidelity'), prompt: FIDELITY },
        { label: 'check:consistency', phase: 'Check', schema: 'findings', model: modelOf('consistency'), prompt: CONSISTENCY },
        { label: 'check:numbers', phase: 'Check', schema: 'findings', model: modelOf('numbers'), prompt: NUMBERS },
      ]
  const KIND_OF = { 'recheck:resolution': 'resolution', 'recheck:consistency': 'sweep', 'check:fidelity': 'fidelity', 'check:consistency': 'consistency', 'check:numbers': 'numbers' }
  for (const p of prompts) p.class = WORKERS[KIND_OF[p.label]].class
  return { dry_run: true, derived, schemas: { findings: FINDINGS, recheck: RECHECK }, prompts }
}

// ---------------------------------------------------------------- run
if (RC) {
  phase('Recheck')
  const r = await parallel([
    () => agent(resolutionPrompt(), { label: 'recheck:resolution', phase: 'Recheck', schema: RECHECK, model: modelOf('resolution') }),
    () => agent(sweepPrompt(), { label: 'recheck:consistency', phase: 'Recheck', schema: RECHECK, model: modelOf('sweep') }),
  ])
  if (r.some(x => !x)) log('a recheck agent returned nothing; its part is missing from the result')
  return { resolution: r[0], consistency: r[1], derived }
}

phase('Check')
const results = await parallel([
  () => agent(FIDELITY, { label: 'check:fidelity', phase: 'Check', schema: FINDINGS, model: modelOf('fidelity') }),
  () => agent(CONSISTENCY, { label: 'check:consistency', phase: 'Check', schema: FINDINGS, model: modelOf('consistency') }),
  () => agent(NUMBERS, { label: 'check:numbers', phase: 'Check', schema: FINDINGS, model: modelOf('numbers') }),
])
if (results.some(x => !x)) log('a checker returned nothing; its part is missing from the result')
return { fidelity: results[0], consistency: results[1], numbers: results[2], derived }
