# Manuscript production and revision

Determine the intended audience, language, available evidence and constraints. Preserve the researcher's voice and edits. Check applicable AI and disclosure conditions for a chosen venue. Draft in English for an English paper and converse in the researcher's language unless directed otherwise. Use the supplied document or source format when practical.

## Work from an argument to actual prose

Trace the main sentence back to the inference, artifact, source or observed contrast supporting each clause. Separate the finding from its interpretation, theoretical reach and design recommendation. Choose the form that fits the contribution. A new phenomenon, replication, audit, method, theory or qualitative account need different structures.

Write while research is underway. Label proposed procedures prospectively. Preserve an editable version. A request for a section gets continuous, usable prose. A paper request gets the full draft feasible with current material. Place unresolved dependencies in a private note, with no invented bibliography, results or author declarations.

| Part | Editorial work |
|---|---|
| Opening and prior work | Lead with the puzzle, consequences and closest explanations. Show exactly what a comparison adds. Organize citations around an argument. |
| Methods | Give data generation, inclusion, ethics, unit, operationalization, model or interpretation, uncertainty, deviations and replication details enough to evaluate the design. |
| Results and exhibits | Lead with the comparison in meaningful units, denominators and uncertainty. Include relevant nulls, scope and contrary cases. Reconcile labels and numbers against completed analyses. |
| Discussion and conclusion | Explain what changes in the relevant theory, what still competes, when it may fail and who could act under which assumptions. Tie limits to consequences. Avoid asserting unmeasured mental states. |
| Abstract, title, captions and form copy | Rewrite after the body. Match the population, outcome and effect strength across every occurrence. State what the design actually resolved. |
| End matter | Cross-check every citation and reference. Draft required funding, data, ethics, limitations and AI statements from verified facts. Leave author-only confirmations to the author. |

## Make revisions real

Read the current version from disk, including collaborators' changes. Save the previous version. Distinguish actual feedback from simulated objections. For each material objection find the exact location and source. Decide whether it needs a rewrite, reanalysis, missing evidence or a justified disagreement. Execute feasible changes within scope. For a number change inspect abstract, tables, axis labels, captions, body, conclusion, supplement, response and submission fields. Retain independent results.

For example, two different subgroup point estimates require a direct contrast to support an interaction claim. If that contrast is imprecise, report its interval, narrow the title and implications, keep the observed estimates and propose the decisive future comparison. Adding a caveat to one paragraph leaves the problem unresolved elsewhere.

Return a clean edited source and differences. For actual reviews include a point-by-point response with the concern, action, revised location and evidence or reason for disagreeing. Avoid claiming an unmade change. Close an issue only after checking the revised file. Stop when no further material change is defensible. Keep scientific closure, compliance and author approval separate.

## Production utilities

For a new Markdown paper, write self-contained section files with headings and real prose. Supply a UTF-8 JSON array of their project-relative paths to the skill's local helper. From the project directory run:

```
python "<skill>/scripts/deliver.py" compose sections.json paper-v2.md --previous paper-v1.md
```

This assembles sections in order and writes a unified difference alongside the new source. For a single source, edit a fresh version directly. Preserve native TeX, Word or other formats when requested. Compile using the project's own build after inspecting it, or use available local rendering tools. Inspect the final pages for missing glyphs, overflow, unreadable graphics, numbering and reference problems. A missing renderer leaves the proof unchecked. Use [Publication](publication.md) for handoff.
