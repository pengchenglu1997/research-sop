# Codebook: primary frame of immigration articles

Version 3, frozen 2026-07-15. Used for the model prompt (`prompts/frame_v3.txt`) and for the gold
set.

## Unit and decision

The unit is one article (headline, standfirst and body). Each article receives exactly one primary
frame: the frame that organises most of the article's account of the issue, judged from the
headline, the first three paragraphs and the article's main sources. If two frames are equally
present, the one in the headline wins.

## Frames

The five frames follow the typology of Thelwick (2016).

| Frame | The article mainly presents immigration as | Typical cues |
|---|---|---|
| economic | a matter of labour, costs, budgets or growth | employers, wages, fiscal figures, skills shortages |
| security | a matter of crime, border control or public order | police, border agency, crossings, detention, threat |
| humanitarian | a matter of the welfare and rights of migrants | named migrants, aid groups, children, suffering |
| legal | a matter of rules, courts and procedure | courts, appeals, legislation, ministry procedure |
| cultural | a matter of identity, language, religion or integration | values, language tests, neighbourhoods, belonging |

## Model prompt (frame_v3)

System: "You are a content analyst. Read the news article and assign exactly one primary frame from
this list: economic, security, humanitarian, legal, cultural. Use the definitions below. Answer with
the frame name only." The table above is appended as the definitions. Model: Orrin-3, snapshot
orrin-3-2026-06-30, temperature 0, one call per article.

The alternative wording used for the robustness re-coding (`prompts/frame_alt.txt`) asks the same
question in the second person ("Which of these five frames best describes how this article presents
immigration?") with the same definitions.

## Gold set

- Sample: 240 articles, 20 per outlet, drawn at random within outlet from the coded corpus
  (seed 4417).
- Coders: two trained coders (graduate assistants), 6 hours of training on 60 articles outside
  the gold set.
- Procedure: coding in the project's review interface, 2026-07-27 to 2026-08-06. Each article
  opens with the model's frame preselected in the frame menu; the coder reads the article and keeps
  the preselected frame or chooses another. Coders do not see each other's choices.
- Adjudication: where the two coders differ, they discuss the article and agree a single gold
  label; the first author decides if they cannot agree (4 articles).
- Columns of `data/gold_set.csv`: `gold_id`, `outlet`, `coder_a`, `coder_b`, `gold` (adjudicated),
  `model`.
