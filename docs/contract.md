# Data contract

What a caller may send, what a consumer may rely on, and how both change. This documents the formats already in use; it does not change them.

| Format | Version | Structure | Rules beyond structure |
|---|---|---|---|
| Input | `input_version` 1.0 | [schema](../schemas/input-1.0.schema.json) | `SKILL.md` section 1, `scripts/validate.py` |
| Profile | `schema_version` 0.4.0 | [schema](../schemas/profile-0.4.0.schema.json) | `SKILL.md` sections 3-5, `scripts/validate.py` |
| Self-report for comparison | 0.1-experimental | [schema](../schemas/self-report-0.1-experimental.schema.json) | [protocol](../experiments/self-report-comparison/PROTOCOL.md); may change at any time |

The skill has its own version. Skill 0.4.2 writes profile format 0.4.0: a skill release that only judges differently keeps the format version.

Passing the schema and the validator means that the data is well formed and follows the counting rules. It does not mean that the judgment is right.

## How the formats change
- **Compatible** (third number goes up): a new optional field, or clearer wording. Consumers ignore fields they do not know.
- **Breaking** (second number goes up while the first is 0, otherwise the first): a field removed, renamed or made required; a changed type or meaning; **any value added to or removed from a fixed list**, because consumers branch on those lists.
- A breaking change needs a pull request with the reason, a migration note, a new schema file beside the old one, and notice to known consumers before it is merged. Released schema files are not edited in a way that changes what they accept.
- Consumers should pin the version, check it on import, and refuse one they do not know.

## Rules for consumers
1. `unknown` is missing information. Never replace it with a middle value or an average. A profile with many unknowns is normal.
2. `mixed` is evidence in both directions, not a middle score.
3. `evidence_level` says how much evidence was counted. It is not a probability and has not been calibrated. In a [synthetic pilot](../experiments/self-report-comparison/RESULTS.md), about half of one judge's ratings at level `low` belonged to people who placed themselves in the middle.
4. `tendency` is ordered in words. It is not a questionnaire score or a percentile, and it has no fixed distance between steps.
5. Keep where a trait came from. The kinds are not interchangeable:

| Kind of information | Where it is in the profile |
|---|---|
| Observed or self-described (real person) | `origin`: `self_report`, `original_text`, `memory_summary` |
| Given by the character's creator or source | `origin`: `setting`, `depicted`; level `defined` when a setting states the trait |
| Filled in by an AI (creative) | `origin`: `assumed`; never above level `low` |
| Judged by the skill | `tendency`, `evidence_level`, `summary`, `avatar` |
| Not known | `tendency` `unknown`, `avatar.undecided` |

6. `subject.kind` `self` and `fictional` profiles must not be merged or compared as the same thing.

## Importing without private text
For a profile of a real person, these fields can hold or paraphrase the person's words: `subject.name`, `subject.description`, `source`, `summary`, `evidence[].text`, `evidence[].reason`, `rejected[].reason`, `domains[].rationale`, every `alternative_explanations`, `avatar` and `limitations`. An import that must not carry private text takes only:

- `schema_version`, `subject.kind`
- `facets[]`: `id`, `tendency`, `evidence_level`, `support_ids`, `counter_ids`
- `domains[]`: `id`, `tendency`, `evidence_level`, `assessed_facets`
- `evidence[]`: `id`, `origin`, `context`, `facets`, and `date` cut to the year if needed

That keeps the trail from a trait to the kind of evidence behind it. Even so, a set of trait ratings about a real person is personal data.

## Fixtures to pin
Pin a commit, not a branch.

| Fixture | Shows |
|---|---|
| [stubborn-professor](../examples/stubborn-professor/) | fictional, `defined` and `assumed` together, contradictions in `tensions`, full `avatar` |
| [synthetic-self](../examples/synthetic-self/) | a synthetic person with `kind` `self`, unknown facets, no `avatar` |

Both are checked by `tests/test_contract.py`, together with small cases for contradictions, one context against several, `assumed` against observed evidence, missing facets and mixed languages.

## What the checks cannot see
- Whether two items describe the same event. Counting them once is the judge's job.
- Whether an item really bears on the facet it is listed under.
- Whether a caller labelled `origin` honestly.
