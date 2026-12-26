# Self-report comparison: synthetic pilot results

2026-12-26. Follows [PROTOCOL.md](PROTOCOL.md), committed first. Eight synthetic people, 24 messages each, skill v0.4.2. **This says nothing about accuracy for real people.** Models wrote the messages and judged them.

One change after the protocol was committed and before any message was written: the writer saw facet names and levels only, not the wording of the skill's facet table, to avoid shared phrases.

## Planned measures

| | Opus | Sonnet |
|---|---|---|
| Direction agreement with the person's own self-report | 80% (81 of 101) | 85% (78 of 92) |
| 95% interval, resampling people | 68-90% | 76-92% |
| Same profile against other people's self-reports | 45% | 43% |
| Permutation p | < .001 | < .001 |
| Facets rated (not unknown) | 65% | 50% |
| Directional ratings where the self-report is in the middle | 30% | 21% |
| Domains with the same direction | 14 of 14 | 10 of 10 |

By evidence level, same direction out of those where the self-report also has one:

| Level | Opus | Sonnet |
|---|---|---|
| low | 18 of 28 | 30 of 39 |
| medium | 39 of 49 | 40 of 45 |
| high | 24 of 24 | 8 of 8 |

The two judges gave the same rating (higher, lower, mixed or unknown) on 187 of 232 facets and opposite directions on 1.

**Decision under the protocol:** agreement is above the baseline for both judges, so the procedure carries person-specific information here and is worth running with consenting people.

## Not planned, seen in the data
- **Every one of the 34 direction errors was the same kind: the skill said higher, the self-report said lower.** No rating of lower was opposite to the self-report (57 of 57 with a direction agreed). A message shows that someone did a thing; it rarely shows how often they do not. Someone who once looks up a film can be rated high on artistic interest and still score low. **On new people this was weaker:** 18 of 25 errors went this way, see [RESULTS-2.md](RESULTS-2.md).
- **A low evidence level often means a person in the middle.** With Opus, 28 of 56 ratings at level low belonged to people whose self-report is in the middle, against a share of 34% over all facets. A consumer should not turn a low-level rating into a strong trait.
- The self-report is itself noisy: its three-way coding matched the drawn level on 75% of facets.

These were found after looking, in eight people. Under the protocol they do not change the skill. The next test should fix a rule in advance, such as not rating a facet higher from one ordinary instance, and try it on newly drawn people.

## Limits
- One model wrote all messages from trait names, so traits may show more plainly than in life.
- The cut points of 2.5 and 3.5 are arbitrary; no norms were used.
- Facets within a person are related, which is why intervals and the test resample people, not facets. Eight people is few.
- Real self-reports also reflect how people like to be seen, which this simulation leaves out.

## Repeat the scoring
```
python3 experiments/self-report-comparison/compare.py \
  --reports experiments/self-report-comparison/data/people \
  --profiles opus=experiments/self-report-comparison/data/opus sonnet=experiments/self-report-comparison/data/sonnet
```
