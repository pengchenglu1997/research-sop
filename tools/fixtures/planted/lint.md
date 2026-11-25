# Planted defects for check_portability.py --self-test

Each line below carries the rule the lint must report on it, or "none" when the lint must stay silent.
The generic memory_ref patterns are planted; a private slug list (private/memory-slugs.txt) is not needed.
Every identifier in this file is synthetic: the submission number, the title and the name below
exist only here. The name and the title are caught through the fixture's own denylist (the comment
that follows, in the format of the private denylist.txt, comments and blank lines included), never
through the private file, so the self-test gives the same result on every machine.

<!-- denylist:
# a fixture-only synthetic person and a fixture-only synthetic title

\bDrosselmeyer\b
\bA Synthetic Title for the Fixture\b
-->

Run the scan from E:/some-checkout/tools before release. <!-- expect: drive_path -->
The notes sit in D:\research\notes.md for now. <!-- expect: drive_path -->
Read /c/Users/someone/file.txt first. <!-- expect: drive_path -->
See ~/.claude/projects/X/memory for the ladder. <!-- expect: drive_path -->
Copy the profile from /Users/someone/Documents/profile.md first. <!-- expect: drive_path -->
The clone lives in /home/someone/kit/ on the server. <!-- expect: drive_path -->
The share is \\fileserver\research\kit\ for the group. <!-- expect: drive_path -->
Set %USERPROFILE%\kit as the root on Windows. <!-- expect: drive_path -->
Or use $HOME/kit on Linux. <!-- expect: drive_path -->
Follow [[a-synthetic-slug]] here. <!-- expect: memory_ref -->
This rule is recorded in their memory as a slug. <!-- expect: memory_ref -->
Captions follow the #4271 pattern. <!-- expect: project_fact -->
Score the list against the #4272 log. <!-- expect: project_fact -->
Ask Drosselmeyer for the log export. <!-- expect: project_fact -->
The abstract of A Synthetic Title for the Fixture ran long. <!-- expect: project_fact -->
Our submission already did this. <!-- expect: possessive -->
Every calibration paper sits under the ceiling; ours did not. <!-- expect: possessive -->
Run `venue-review/workflows/writing-calibration.js` on the set. <!-- expect: bare_path -->
The module ../rules/gates.md has the rows. <!-- expect: bare_path -->
Read P/gates.md before the gate. <!-- expect: bare_path -->
The profile is ~/.claude/research-sop/researcher.md on this machine. <!-- expect: bare_path -->
Read `~/.claude/skills/venue-review/references/calibration-set.md` first. <!-- expect: bare_path -->
Then run python scripts/scan_submission.py on the package. <!-- expect: bare_path -->
Keep captions under 60 words. <!-- expect: unlabelled_venue_number -->
The abstract runs 138–262 words. <!-- expect: unlabelled_venue_number -->

Clean lines:

Keep captions under the venue's budget (ICWSM: 60 words; elsewhere venue profile §param caption_words_max). <!-- expect: venue_number -->
Grade the data role with the profile; at ICWSM <!-- expect: venue_number -->
8 of 9 accepted papers use such data.

Place the disclosure where the venue says (ICWSM: the Acknowledgements). <!-- expect: venue_label -->
**(FAccT)** The deciding filters are the current-use anchor and the audit practice. <!-- expect: venue_label -->
At CSCW the stake reaches beyond the site. <!-- expect: venue_label -->
Place the disclosure where the venue says (venue profile §param disclosure_location). <!-- expect: none -->
At a venue without a profile there is no screen. <!-- expect: none -->
A conference with an AC (ICWSM, CHI, CSCW, FAccT) seats three reviewers. <!-- expect: none -->
Venue policies change every cycle; ICWSM 2027 added a desk-reject exclusion. <!-- expect: none -->
For ICWSM, put the AI disclosure in the Acknowledgements. <!-- expect: venue_label -->
Grade against the profile's column for the running splitter (for ICWSM the shipped-tools column). <!-- expect: venue_label -->
An abstract under the house target, as at ICWSM, is the default. <!-- expect: venue_label -->
(ICWSM) The abstract opens on plain background. <!-- expect: venue_label -->
**At ICWSM** the data carry the evaluation. <!-- expect: venue_label -->
| At ICWSM the checklist is a desk-reject condition | <!-- expect: venue_label -->
The data carry the evaluation at ICWSM in eight of nine papers. <!-- expect: venue_number -->
At CHI, CSCW and FAccT alike, a conference with an AC seats three reviewers. <!-- expect: none -->
Each venue keeps its own file (FAccT: `facct.md`, ICWSM: `icwsm.md`). <!-- expect: none -->
The AAAI kit for ICWSM and the ACM kit for CHI set the template. <!-- expect: none -->
Keep captions under the venue's caption budget (venue profile §param caption_words_max). <!-- expect: none -->
Run `python "<plugin>/scripts/calib_measure.py" --manifest set.json`. <!-- expect: none -->
Read <plugin>/rules/gates/common.md before the gate. <!-- expect: none -->
The pointer files are ~/.claude/kit-root and ~/.claude/research-home. <!-- expect: none -->
Visit https://www.icwsm.org/2027/ for the CFP. <!-- expect: none -->
To our knowledge no study measured this. <!-- expect: none -->
Search the library with mcp__zotero__zotero_search_items first. <!-- expect: connector_id -->
The letter sits behind mcp__0b5e7c1a-2d3f-4a5b-8c6d-7e8f9a0b1c2d__get_thread. <!-- expect: connector_id -->
The connector 3f2a1b4c-5d6e-4f70-8a9b-0c1d2e3f4a5b holds the mail. <!-- expect: connector_id -->
Read the letter from the email system (CONTRACT §1 X-MAIL) when it is connected. <!-- expect: none -->
Fetch the slides from the drive system (CONTRACT §1 X-DRIVE) instead. <!-- expect: unknown_system -->
The reply carries an X-Api-Key header and an X-ray figure. <!-- expect: none -->
Read the mail through MCP\_\_gmail\_\_get_thread first. <!-- expect: connector_id -->
The second mailbox is the X-MAIL2 system. <!-- expect: unknown_system -->
- Example (Some project, 2026): the reviews came through mcp__gmail__get_thread. <!-- expect: connector_id -->
- Example (Some project, 2026): the slides sat in the drive system (X-DRIVE). <!-- expect: unknown_system -->

Silence on source terms is no precedent (Post45 DC: none discusses terms). Example (a dataset paper, 2026): Drosselmeyer's source carried a licence. <!-- expect: venue_label -->
Keep the abstract short. Example (Some project, 2026): the #4271 abstract ran 301 words against a forum-log design. <!-- expect: none -->
The Drosselmeyer Prize is not a person; the fixture list still matches it, so keep this line in a tagged example. <!-- expect: project_fact -->
- Example (Some project, 2026): the #4271 abstract ran 301 words against a forum-log design, as Drosselmeyer noted. <!-- expect: none -->
Provenance: first run at E:/Some Project/outputs/reviews, commit abc1234, by Drosselmeyer. <!-- expect: none -->
Provenance: the letter was read through mcp__zotero__zotero_get_item_metadata on one machine. <!-- expect: none -->

## History

| 2026-09-15 | #4271 A Synthetic Title for the Fixture | pending | forum and archive records; Drosselmeyer reviewed | <!-- expect: none -->
