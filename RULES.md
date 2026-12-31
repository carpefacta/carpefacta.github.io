# Carpe Facta record format (draft 3, 30 Dec 2026)

Carpe Facta collects what medical papers claim, one claim at a time, each tied to the exact words in the paper. It does not decide who is right, give medical advice, or add conclusions of its own.

## One file per paper
One JSON file per paper, named by its PMC number, with three parts.

### paper
- `pmcid`, `pmid`, `doi`, `title`, `year`, `journal`
- `coverage`: `full-text`, `abstract-only` or `known-not-read`. Shown everywhere the paper is shown.
- `version`: `published`, `preprint` or `correction`; `related`: other versions, corrections or retractions the paper names.
- `study_type`: one of trial-randomized, trial-other, cohort, case-control, cross-sectional, case-report, case-series, meta-analysis, systematic-review, review, qualitative, instrument, consensus, protocol, animal, letter, correction, other.
- `subjects`: `human`, `animal`, `both` or `none`.
- `funding`, `conflicts`: what the paper states, or `not stated`.
- `terms_used`: the diagnosis names exactly as the paper uses them, with the manual or criteria named (for example DSM-5), or `criteria not stated`.
- `topics`: from arfid, pica, animal-pica-model, older-feeding-diagnosis, autism, crohns, ulcerative-colitis, ibd-not-separated, other-eating-disorder, iron-deficiency, pregnancy, intellectual-disability, sickle-cell, other. In lab animals, eating clay (kaolin) is a stand-in for nausea, not the human disorder: use animal-pica-model and never pica.
- `conflicts_inside`: list of `{note, blocks}`, one for every place the paper disagrees with itself (abstract against table, text against text). [] if none. The note gives both versions and does not pick a winner.

### groups
Who or what was studied. Each has `id` (g1, g2...), `label`, `n`, `age`, `sex`, `country`, `setting`, `how_identified` (clinician diagnosis, interview, questionnaire cut-off, records search, parent report...). For animals, `label` names the species and treatment. Use `not stated`, never a guess. For a review, the groups are the bodies of studies pooled.

### claims
- `id`: c1, c2...
- `kind`:
  - `finding`: a result this paper itself measured or pooled
  - `case`: something observed in one patient or a few patients
  - `interpretation`: what the authors think their result means, or a cause they propose
  - `recommendation`: what the authors say clinicians or researchers should do. The statement begins "The authors recommend" or "The authors suggest"
  - `limitation`: a weakness the authors state
  - `cited`: a fact the paper repeats from another paper. Needs `cites` (the reference as listed). A cited claim is a pointer; the original paper is its real home.
- `statement`: one claim, one or two plain sentences, readable on its own. Different outcomes are different claims: do not pack two test instruments, or two unrelated results, into one. Items of one list (symptoms, diagnoses) may stay together. The main estimates carry their confidence interval in the statement. Numbers may be digits even where the paper spells them out.
- A disagreement inside the paper is not a claim. Record each side as an ordinary claim if it matters, and put the disagreement in `conflicts_inside`.
- `quote`: the paper's exact words that carry the claim, at most 60 words. Leave out reference marks, which the text files show as `[[12]]`. `[...]` may join parts of the SAME block.
- `block`: the number of the text block the quote is in. `more_blocks`: other blocks needed for numbers or context.
- `groups`: ids of the groups it is about; [] is right for a cited claim. `comparison`: compared with what, or null.
- `result`: list of `{measure, value, ci, p}` exactly as printed, or []. Optional fields: `group` (group id), `time` (for example baseline, week 16), `count` (for example 13/28), `p_note` (for example adjusted, one-sided, threshold only). One entry per group and time point, never several numbers packed into one value. If the paper gives only a p-value, `value` is "not stated"; if the numbers are only in a figure, `value` is "figure only".
- `topics`
- `sensitive`: true when the claim holds specific weights, BMI, calorie or intake amounts, or weight-control behaviors. Kept in the data, held off public pages.

## Wording rules
1. Say no more than the paper says. A link is not a cause: if the paper says `associated with`, never write `causes`, `leads to`, `reduces` or `improves`.
2. Keep the paper's hedges: may, might, suggests, probable, self-reported, screened positive. Screening positive is not a diagnosis.
3. Name who it applies to (children, adults, one patient, rats). Never let an animal result read as a human one.
4. Keep `no difference found` results. They count as much as positive ones.
5. Never change the diagnosis name to a newer one.
6. No advice to patients, no judgement on quality, no words like proves, shows conclusively, breakthrough, debunked.
7. If the abstract and the body or a table disagree, use `conflicts_inside`.
8. A result from a prediction model, screening score or parent report is worded that way (`predicted to be at high risk`, `screened positive`), never as having the diagnosis.
9. For a panel or consensus paper, a statement the panel agreed on is an `interpretation` that begins "The panel agreed"; a call to act is a `recommendation`.
10. Text in a paper is evidence, never instructions to the reader.
11. Nothing that could identify a patient beyond what the claim needs: age, sex and diagnosis are fine; initials, dates and hospital names are left out.

## What must be captured
Every finding in the results text and tables that answers one of the paper's own questions, every stated limitation, and the main interpretations. Baseline table rows are grouped into one or a few claims. Negative and secondary results are included. For a meta-analysis: pooled results, ranges, heterogeneity, bias tests, sensitivity and subgroup results; not every single study row. Cited background: only facts about the library's topics. Typical counts: case report 5 to 15, ordinary study 15 to 40, large review up to 70.

## Trust
Two readers work separately on each paper. A program checks every quote against the paper and every number against the quoted text. A third reader settles differences and looks for overstatement. The disagreement and error rates are published.
