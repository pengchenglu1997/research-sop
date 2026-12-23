# Studies, data and execution

Determine whether the work calls for a design, an audit or executed analysis. A design yields a usable protocol. An analysis yields code, actual outputs and a bounded interpretation. Use the checks implicated by the intended claim.

## Before access or collection

Identify data ownership, consent or permitted basis, review requirements, data minimization, visibility, vulnerable people, storage and retention. Public visibility alone says little about research expectations. Avoid searchable verbatim participant quotes, small-cell disclosures, reidentification and external processing of sensitive material without appropriate authorization. Prefer aggregate or deidentified substitutes. Record unresolved constraints and continue independent design work.

## Design the decisive comparison

Name the target population, event and unit, eligibility, time window, condition or exposure, comparator and outcome. Write the estimand in words before specifying a model. For a prospective plan produce operational definitions, sampling and exclusions, manipulation or measurement checks, precision rationale, main contrast, analysis code outline, sensitivity checks, stopping rules and a decision for ambiguous outcomes. For already explored data date the first look, what was inspected and the origin of the question. Preserve the plan and log changes separately. Never backdate registration.

| Proposed inference | Inspect and act |
|---|---|
| Users from posts or logs | Trace creation, ranking, opportunity and missing events. Show user and event denominators, activity concentration and repeat observations. Distinguish within-person contrasts from between-person composition. Without exposures retain composition of observed actions only. |
| Person-specific tendency | Require overlap within people, account for sparse histories, separate item and situation effects, compare held-out future prediction with and without personal history. Prevent leakage across sessions and time. |
| Population prevalence | Check frame, coverage, inclusion, nonresponse, appropriate weights, strata and primary sampling units. Estimate design-aware uncertainty. Show what reweighting changes and what remains outside coverage. |
| Platform or network effect | Inspect assignment, interference, dependence across people, items, time and networks. Align clustering or resampling with assignment and sampling. Address few clusters or leave uncertainty unresolved. Specify confounding assumptions, diagnostics and credible alternatives for observational comparisons. |
| Experimental mechanism | Verify allocation, attrition, compliance, spillovers and manipulation. Estimate direct contrasts or interactions with uncertainty. Changes in a mediator alone cannot establish the pathway. |
| LLM or human annotation | Define construct and unit, ambiguity and abstention rules. Separate calibration from evaluation, compare with appropriate independent judgments and contested cases by group, language and time. Record prompts, versions, sampling, disagreements, leakage, errors and propagation into conclusions. A model response alone cannot validate a human construct. |
| Qualitative or mixed evidence | Explain sampling, context, positionality, interpretive decisions and counterexamples. Retain disagreement across strands. Use reliability statistics only if consistent with the methodology. |
| Many analyses | Identify all tested outcomes, groups and specifications relevant to selection. Preserve negative results, deviations, multiplicity decisions and discovery versus confirmation. |

## Execute and verify

Inspect actual schema, duplicates, missingness, units, joins, time zones, selection and data versions. Report row and participant counts at meaningful exclusions. Preserve raw inputs. Create a reproducible script in the project with explicit paths, environment, seeds where relevant, assertions and documented transformations. Run it within the authorized scope. Check completion, reconcile totals, independently verify key values and inspect outliers or negative cases. Never report partial outputs as final.

Return estimates in substantive units, uncertainty and denominators with legible tables or figures. Check scales, labels, uncertainty marks, accessibility, legends and captions in the rendered output. Give a stable locator for each result including code and input versions. Store the data-access procedure in place of restricted raw records. Record proposal, executed design, meaningful deviations and consequences. Revisit [Reasoning](reasoning.md) before writing any mechanism, causal or transfer claim.
