# Review output format

Job: The shape a review is delivered in, and the rev2 variant.

Before the first finding is written, every file of the route's row is read, the rule files included
(`<plugin>/rules/writing.md`, `readability.md`, `prose-positive.md`); a request about one part of the draft ("does it
overclaim") does not shorten the row. The Coverage line lists, against the row, each file not read and each script
not run or failed, with the reason; the checks it carries are "not done", never passed. `check_numbers.py` needs
`--index`: without a results index it is listed as not run.

A review delivers ranked findings, each with a severity; it does not rewrite the text under review. Each finding quotes the text; which findings are acted on follows `<plugin>/rules/decision-rights.md` D-EDITPLAN.

```
### Summary
- Findings: CRITICAL <n>, MAJOR <n>, MINOR <n>
- Coverage: <"every file of the row read, every script run" | not read: <file>, <reason>; not run: <script>, <reason>>
- The three repairs that matter most: <repair 1>; <repair 2>; <repair 3>
- Venue bar (last 24 months, <n> calibration papers, DOIs listed):
| Axis | Calibration papers | This manuscript | Gap |

### 0. Argument reconstruction
Argument map table; chain summary (two lines); weakest link.
Flow read: stalls / gaps / double-backs by location; abstract–contributions–conclusion alignment.
Quantity ledger: `quantity | value | claimed referent | source | referent verified where | value ok / referent ok`.
Scope-claim ledger: `sentence | qualifiers | each true? | verdict`.
Declaration surfaces: `claim | body | checklist | ethics | appendix | registration | form | agree?`.
| # | Location(s) | Sloppiness finding | Severity | Fix |
| # | Location(s) | Repeated content | Keep at | Severity |
| # | Location | Objection fended off | Design answers it? | Fix | Severity |

### 1. Macro logic
| # | Quoted text / location | Finding | Severity | Fix |

### 2. Evidence and claims
<same shape>

### 3. Writing details
<same shape>

### 4. Register and grammar
<same shape; cite the rule of prose-bans or prose-positive>

### 5. Exhibits and format
<same shape>

### Lexicon and em-dash scan
<hits with locations; MAJOR if any term appears three or more times>

### Recommendation
<Ready to submit | One to two days of work | Major revision before submission>
```

For the adversarial "rev2" mode, prepend a one-paragraph meanest-plausible
review in a reviewer's voice (novelty attacked by naming nearest neighbors,
using the novelty audit's reviewer sentence, `<plugin>/rules/novelty-audit.md` §6, when it ran;
measurement validity; the boring explanation; intro-vs-results mismatch),
then the same tables, and end with a triage line per attack: fixable now /
answerable in the text / must concede as limitation.
