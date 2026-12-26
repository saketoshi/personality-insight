# Second synthetic pilot: does a stricter rule reduce "too high" ratings?

Written and committed before the people were drawn or judged. 2026-12-26.

## Why
In the [first pilot](RESULTS.md) all 34 direction errors were "skill higher, self-report lower". That was noticed after looking, so it needs new people.

## Comparison
Eight newly drawn people (`make_people.py --seed 20261227`), 24 messages each, made as before: the writer sees facet names, levels and topics. Opus and Sonnet each judge every person twice in separate runs: with `SKILL.md` v0.4.2, and with the same file plus the paragraph below at the end of section 3. Runs do not see each other, the levels, the self-reports or the first pilot.

> **More than anyone would.** Nearly everyone sometimes watches a film, helps a friend, meets a deadline or grumbles. An item supports `higher` only if it shows more of the facet than most people would show in that situation, or the person says it is usual for them; otherwise it is `ambiguous`. Look for the other side as well: declining, skipping, leaving undone, or showing no interest when the situation offered the chance supports `lower`.

## Measures
A rating counts only if it gives a direction.
- **Precision:** share of directional ratings that match the self-report's coding. A self-report in the middle counts as a miss.
- **Found:** number of facets where the self-report has a direction and the skill gives the same one.
- **Opposite:** number of directional ratings against the self-report's direction, split by kind.

## Decision rule
The rule is proposed for the skill only if, for **both** judges, precision is higher and `found` falls by no more than 10%. Otherwise the skill stays as it is. Even if it passes, adoption is a separate pull request, because these are simulated people.
