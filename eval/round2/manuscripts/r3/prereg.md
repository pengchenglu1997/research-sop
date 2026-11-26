# Preregistration: Support types and newcomer status in a kidney-disease peer-support forum

Open Protocol Register, entry OPR-2023-0417
Registered: 2023-02-10
Status: frozen at registration; deviations will be reported in any resulting paper.

## 1. Data

We will request, through the Lanternfield research export service run by the Halden Kidney
Trust, the public threads of five subforums (Newly diagnosed, Living with CKD, Dialysis,
Transplant, Diet and fluids) posted between 2019-01-01 and 2022-12-31, with all their replies and
author metadata (account creation date, date of first thread). No data have been requested or
seen at the time of registration; the export is scheduled for March 2023.

A thread's author is a **newcomer** if the thread is the account's first thread and the account
is less than 30 days old when it is posted; otherwise the author is a **veteran**.

## 2. Annotation

Every reply will be annotated by an instruction-tuned language model with the project codebook
(support types INF, EMO, EST, NET, TAN, NONE, multi-label with one primary type; three ordinal
intensity items, each coded 0 to 3). The model and prompt will be fixed before the export is
opened.

Validation: two human coders will label a random gold set of 240 replies (48 per subforum) for
primary support type; disagreements will be adjudicated. We will report percent agreement and
Cohen's kappa between the coders and between the model and the adjudicated labels.

## 3. Hypotheses

**H1.** Threads opened by newcomers are more likely than threads opened by veterans to receive
emotional support (EMO present) in their first reply.

**Secondary (descriptive, no test).** (a) The prevalence of each support type across replies.
(b) A support-intensity index, defined for each reply as the mean of the three intensity items,
averaged over a thread's replies; we will report its mean by subforum and by author status.

## 4. Analysis plan for H1

- Unit: thread. Outcome: EMO present in the first reply by someone other than the opening author.
- Test: Pearson chi-square test of independence on the 2 x 2 table (author status x outcome),
  without continuity correction, **two-sided**, alpha = 0.05. We will also report the odds ratio
  with a 95% Wald confidence interval.
- We will not adjust for subforum in the primary test; a subforum-stratified table will be
  reported descriptively.

## 5. Exclusions

1. Threads with no reply from anyone other than the opening author are excluded from H1 (they
   have no first reply). They are kept in descriptive counts.
2. Threads removed by moderators before the export are not delivered by the export and so are
   not in the data.
3. No other exclusions are planned.

## 6. Sample size

All threads in the window that the export delivers. From the Trust's published activity figures
we expect several thousand threads. With 2,000 threads per group, a difference of 5 percentage
points around a base rate of 45% can be detected with power of about 0.89 (two-sided, alpha =
0.05).

## 7. Ethics

Approved by the institutional review board (protocol 2023-117) under the Lanternfield research
terms. Posts will be quoted only as the terms allow; no handles of members will be published.
