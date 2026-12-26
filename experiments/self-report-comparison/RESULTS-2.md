# Second synthetic pilot: results

2026-12-26. Follows [PROTOCOL-2.md](PROTOCOL-2.md), committed first. Eight new synthetic people. As before, this says nothing about accuracy for real people.

## Decision: the stricter rule is not adopted
It had to raise precision and lose no more than 10% of the facets found, for both judges. Precision rose, but too much was lost.

| | Opus, v0.4.2 | Opus, stricter | Sonnet, v0.4.2 | Sonnet, stricter |
|---|---|---|---|---|
| Directional ratings | 161 | 135 | 110 | 83 |
| Precision | 64% | 67% | 70% | 75% |
| Found, of 167 | 103 | 91 (-12%) | 77 | 62 (-19%) |
| Self-report in the middle | 39 | 31 | 27 | 17 |
| Opposite, skill higher | 14 | 10 | 4 | 3 |
| Opposite, skill lower | 5 | 3 | 2 | 1 |
| Unknown, of 232 | 64 | 93 | 119 | 147 |

The rule mostly made the judges say less, not judge better.

## What held from the first pilot, and what did not
- **Held:** with v0.4.2, direction agreement was 84% for Opus (103 of 122) and 93% for Sonnet (77 of 83), against 49% for other people's self-reports with either judge (permutation p < .001).
- **Only partly held:** the skill still errs towards "higher", but 7 of 25 direction errors went the other way. In the first pilot it was 0 of 34. "Lower" ratings are not free of error.
- **Held:** many directional ratings, 24% and 25%, belong to people whose self-report is in the middle. Missing the middle is a more common error than getting the direction wrong (66 against 25). The skill has no way to say "average": it can only leave a facet unknown.
- The judges differ in how much they rate, more than in what they rate: Opus rated 72% of facets, Sonnet 49%, and they never gave opposite directions.

## Repeat the scoring
```
cd experiments/self-report-comparison
python3 compare_rules.py --reports data2/people --profiles base_opus=data2/base_opus strict_opus=data2/strict_opus base_sonnet=data2/base_sonnet strict_sonnet=data2/strict_sonnet
python3 compare.py --reports data2/people --profiles opus=data2/base_opus sonnet=data2/base_sonnet
```
