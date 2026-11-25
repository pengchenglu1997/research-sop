# Search and collect

Job: find the literature that bears on each question in the brief, from standpoints that disagree.

## Standpoints

Search from three to five deliberately opposed standpoints. In a project's Phase 1 sweep, use all five (`<plugin>/rules/sop/phase-1.md`).

- Proponents: who claims the effect, and on what evidence?
- Sceptics: who failed to find it, or disputes it?
- Neighbouring disciplines: who studies the same thing under another name?
- Measurement and method specialists: who tests the instruments, labels or samples?
- Practice and regulation: what do platforms, auditors and regulators report?

Keep the standpoints separate until each has finished. Each one starts broad, notes the terms that good works use, and then narrows with those terms.

Where the environment can spawn sub-agents, give each perspective its own, an `extract`-class worker
on that class's model (`<plugin>/rules/workers.md`); each returns candidate works as cards: metadata,
where it was found, and, for any content claim, the verbatim supporting sentence with page or section
from the opened text, or COULD NOT OPEN.

Content is never inferred from a title, an abstract or a snippet.

## Building queries

- Pair a construct with a setting: "political exposure" with "short video".
- Swap the everyday term for the technical one: "fake accounts", then "coordinated inauthentic behaviour".
- Search the instrument: a scale name, a dataset, a platform interface.
- Add a word for failure: "null", "replication", "bias", "critique".
- Follow references backward from a strong work.
- Follow citations forward from an early work.
- Search by author or group once a name recurs.
- Repeat key terms in another language when the platform is regional.

## Noticing what was missed

Stop and look for gaps when you see any of these:

- Several works cite a source you do not hold.
- One standpoint returned almost nothing.
- All results share a country, a platform or a decade.
- Every result agrees.
- A new query still returns unfamiliar, relevant works.

Change the vocabulary before you conclude that nothing exists.

## Where the literature lives

Computing publishes much of its work in conference proceedings and preprints. Information systems relies on journals and a few conferences. Sociology and communication also use books and chapters. Economics circulates working papers for years. Health research is indexed in subject databases and trial registers. Policy evidence often sits in agency and audit reports. Match the source to the field and log each tool, query and date.

## How much is enough

Set no target corpus size. Each part of the brief needs at least three works. If a part stays below three, search it again and report the shortfall. Pass every candidate through `citation-protocol.md` before using it.

## Open what you keep

A search result, its snippet and a search tool's summary are leads. Fetch the page of every work you keep
(the paper, its open version, else the landing page) and copy the sentence you rely on into its card.
Reading a page is not downloading a file: a request not to download does not excuse this step. If no tool
can open pages, say so before writing and keep every statement at citation level.
