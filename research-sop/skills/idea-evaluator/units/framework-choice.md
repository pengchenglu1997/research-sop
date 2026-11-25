# Choosing the evaluation framework, and HCI contribution types

Job: Which framework scores an idea, chosen by method signals and the core contribution, and the HCI contribution types with their bars and fatal-flaw substitutions.

Pick the scoring ruler before you score. Use the machine-learning ruler (`ml-ruler.md`) only when the core of the idea is a model, an algorithm or a benchmark. Score every other idea on the dimensions of `<plugin>/rules/idea-audit.md` §5. Decide from how the work will be done. Ignore the author's department: a computer scientist may run a survey, and a sociologist may build a classifier.

HCI
artifact and design work, which may run experiments, names its contribution
type first (§2).

## 1. Choosing the framework

| How the work is done | Ruler | Weight most |
|---|---|---|
| Model or benchmark work | `ml-ruler.md` | The one axis the idea claims to move |
| Computational social science on behavioural or text data | `<plugin>/rules/idea-audit.md` §5 | Empirical discovery; Theoretical and practical significance; Methodological contribution |
| Surveys, interviews, fieldwork | `<plugin>/rules/idea-audit.md` §5 | Empirical discovery; Theoretical and practical significance; Methodological contribution |
| Causal analysis of observational or economic data | `<plugin>/rules/idea-audit.md` §5 | Identification quality |
| Interpretive work on texts or archives | `<plugin>/rules/idea-audit.md` §5 | Theoretical and practical significance; Data contribution |
| Legal analysis | `<plugin>/rules/idea-audit.md` §5 | Theoretical and practical significance |
| HCI systems and studies (the contribution type of §2) | `<plugin>/rules/idea-audit.md` §5 | Methodological contribution for a system; Empirical discovery for a study |

Score mixed work on the ruler that fits the claim it wants credit for. If that is unclear, use project profile §paradigm; if the profile does not settle it, use the ruler the main claim points to, mark it "assumed" (D-PARADIGM), and put the question in the report. Judge interpretive work on whether its account explains what rival accounts cannot, and on how well the material carries it.

## 2. HCI: contribution types

Name the idea's main contribution type before scoring; each has its own bar, and an idea
is judged against its own type, never another's.

| Type | The contribution | What makes it strong | What does not apply |
|---|---|---|---|
| Empirical | new knowledge about people and technology (interviews, fieldwork, surveys, experiments, logs) | a finding a designer or researcher could not have assumed, with the scope its method earns | a system to build |
| Artifact | a system, prototype, technique or design | it enables something new or does something markedly better, shown by an evaluation sized to that claim | a large-sample effect, when the claim is a capability |
| Methodological | a new way to study, design or evaluate | others can use it and it reveals what earlier methods missed | a new finding about people |
| Theoretical | a concept, framework or model | it explains or predicts across settings and changes how studies are designed | a new dataset |
| Dataset | a corpus or benchmark for the field | coverage, documentation, licence and the questions it opens | a finding |
| Survey | a synthesis of a literature | a structure that changes how the area is read | a new study |
| Opinion or position | an argument for a change | the argument is grounded and the change is consequential | data |

Fatal-flaw substitutions: F3 for an artifact is an evaluation that cannot answer the
artifact's claim; a formative study is not held to a counterfactual (`<plugin>/rules/idea-audit.md`
F3). F9 (a solution hunting for a problem) reads, for an artifact, as a technology looking
for a need: the need is shown, before the building or through it; a study that builds in
order to find needs (a technology probe, research through design) says so and is judged on
what it learned. For the five scores, a type's strength
column sets what reads 9–10 on its main dimension (Empirical discovery for an empirical contribution, Methodological
contribution for an artifact or methodological one, Theoretical and practical significance for a
theoretical one).
