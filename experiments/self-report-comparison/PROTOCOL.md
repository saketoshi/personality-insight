# Self-report comparison: synthetic pilot protocol

Written and committed before any profile was judged. 2026-12-26.

## Question
Does the skill, given only everyday messages, recover the direction of a person's self-report better than chance? This pilot tests the procedure and the scoring code on synthetic people. It cannot show validity for real people: language models wrote the messages and judged them, so both may share the same stereotypes about how a trait looks in text. Expect results here to be better than with real people.

## Data
- Eight synthetic people. A script draws a level from 1 to 5 for 29 facets (domain mean, normal with mean 3 and SD 0.7, plus facet variation with SD 0.6). O6 is left out, because the skill never judges it.
- **Self-report:** four simulated answers per facet, each the level plus noise (SD 0.8), rounded and limited to 1-5. The mean is the facet score. No real questionnaire items or norms are used.
- **Messages:** one model sees the levels and writes 24 messages to an AI assistant. A script assigns topics, contexts and dates at random. The writer is told not to demonstrate traits.
- **Judging:** two other model runs (Opus, Sonnet) apply `SKILL.md` to the messages. They do not see the levels, the self-report or each other's output.

## Coding
- Self-report mean of 3.5 or more is `higher`, 2.5 or less is `lower`, anything between is `middle`.
- Skill `high` and `somewhat_high` are `higher`; `low` and `somewhat_low` are `lower`. `mixed` is **not** `middle`: mixed means that evidence for both directions exists, while a middle score can come from having neither. It is counted separately. `unknown` is missing, never a middle score.

## Measures
Primary: **direction agreement**, the share of facets where both sides give a direction and it is the same one. Reported with the number of facets, and with a 95% interval from resampling people.

Baseline: the same measure after pairing each profile with every other person's self-report. This removes agreement that comes from answers most people share. The primary comparison is agreement minus this baseline, tested by permuting people.

Secondary, with no pass or fail line: coverage (facets not unknown); the share of directional ratings where the self-report is middle; direction agreement by evidence level, to see if a higher level means fewer errors; agreement between the two judges, unknown included; domain-level direction agreement.

## Decision rules
- Agreement above the baseline with permutation p < .05 for both judges: the procedure carries person-specific information, and is worth running with consenting people.
- Otherwise: report that it was not shown.
- Whatever the result, the skill is not changed on the basis of these eight people, and unknown ratings are never dropped without being reported.

## Before real people take part
Needs written consent, the actual IPIP-NEO-120 answers kept from the judging model, a message sample fixed in advance, published norms or a sample large enough to center scores, a sample size worked out from the pilot, and no personal text in the repository. None of this has been done.
