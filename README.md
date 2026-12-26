# Personality Insight

**Discover how your AI sees you.**

An open Agent Skill that takes evidence in a fixed input format, judges it against the five domains and 30 facets of IPIP-NEO-120, and outputs a traceable personality profile. It works for yourself and for fictional characters, without pretending to administer the actual questionnaire.

[日本語](README.ja.md) · [Agent Skill](SKILL.md) · [Methodology](docs/methodology.md) · [Data contract](docs/contract.md) · [References](docs/references.md)

## Who does what

| Role | Work |
|---|---|
| The calling AI | Collects history, researches a character, fills gaps in a setting, prepares the input |
| This skill | Checks the input, judges the 30 facets, outputs JSON, avatar data or a report |

The input format is in section 1 of [SKILL.md](SKILL.md). Items the caller filled in are marked `assumed` and never raise an evidence level above low.

## Try it

Attach [SKILL.md](SKILL.md) to ChatGPT, Claude, Gemini or another assistant. Clients supporting the [Agent Skills format](https://agentskills.io/specification) can install the repository as a skill directory named `personality-insight`.

**About yourself**

> Collect evidence about me from the conversation history and memories you can actually access, put it in the attached skill's input format, then judge my personality. Mark unsupported traits unknown.

**A fictional character**

> I want an avatar: a cheerful shop clerk who speaks Kansai dialect. Prepare the input for the attached skill, fill in what is missing, and output the personality as JSON.

History access depends on product, permissions and settings. No network access, API key or code execution is required by the skill.

## Optional tools

Python 3 only, no packages.

- `python3 scripts/validate.py profile.json --input input.json` checks an output (or an input alone) against the rules in the skill.
- `python3 scripts/to_prompt.py profile.json` turns avatar data into a Japanese role-play prompt for a chat model: the request, settings, speech and what to avoid. `--request-only` drops the last two for a single conversation. Why traits are left out: [avatar check](docs/methodology.md#avatar-check-small-synthetic).

See [examples](examples/stubborn-professor/) for an input, its profile and its prompt.

## What you get

- Five broad domains and all 30 facets, with unknowns preserved.
- Evidence, counterevidence, alternative explanations and evidence levels.
- Observations about thinking, decisions, behavior and interpersonal patterns.
- What the evidence cannot show; JSON output.
- On request, avatar data: how the avatar would act and speak, traced to evidence, with undecided traits listed.

Try the same skill with different assistants to explore whether differences reflect available history, usage context or model behavior.

## Example (fictional)

| Facet | Tendency | Evidence | Explanation |
|---|---|---|---|
| O5 Intellect | somewhat high | medium | Repeated exploration of unfamiliar theories in work and hobbies. |
| E2 Gregariousness | unknown | none | No evidence about preference for social gatherings. |

## Limitations and privacy

This is an experimental judgment method, not an official IPIP-NEO-120 administration, validated psychometric test, clinical diagnosis or population ranking. It does not contain or score the 120 questionnaire items. The evidence thresholds are provisional and have not been empirically calibrated. Different assistants can disagree, and accessible conversations may be unrepresentative.

Use only for yourself, at your own request, or for fictional characters; never for profiling another real person, screening or manipulation. The skill does not request external transmission or persistence of conversation data; the host's normal data policies still apply. Do not publish your personal results or chat logs unless you intentionally choose to.

See [methodology](docs/methodology.md) and [research references](docs/references.md).

## License

MIT for the original skill and documentation. IPIP items are public domain; external publications retain their respective rights. No affiliation with the IPIP or instrument authors.

Synthetic test cases are in [evals](evals/).

Version: 0.4.2 (experimental). Contributions and reproducibility reports are welcome; please use synthetic or de-identified data.
