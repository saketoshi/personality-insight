# Personality Insight

**Discover how your AI sees you.**

An open Agent Skill for evidence-based self-reflection from your existing AI conversations. It uses the five domains and 30 facets of IPIP-NEO-120 as a vocabulary, without pretending to administer the actual questionnaire.

[日本語](README.ja.md) · [Agent Skill](SKILL.md) · [Methodology](docs/methodology.md) · [References](docs/references.md)

## Try it

1. Download [SKILL.md](SKILL.md) (or clone this repository).
2. Attach the file to a conversation in ChatGPT, Claude, Gemini or another assistant, preferably one you have used regularly.
3. Send:

> Follow the attached skill and analyze my personality using only the conversation history and memories you can actually access. Do not ask additional questions. Mark unsupported traits unknown.

For clients supporting the [Agent Skills format](https://agentskills.io/specification), install the repository as a skill directory named `personality-insight` according to your client's instructions. The file-only workflow does not require native skill installation.

History access depends on product, permissions and settings. A fresh chat may have little information; use your own history or authorized export if you choose. No network access, API key or code execution is required by the skill.

## What you get

- Five broad domains and all 30 facets, with unknowns preserved.
- Evidence, counterevidence, alternative explanations and evidence levels.
- Observations about thinking, decisions, behavior and interpersonal patterns.
- A report on what the AI cannot observe; optional JSON for comparisons.
- On request, avatar data: how an avatar based on you would act and speak, traced to evidence, with unknown traits left for you to decide.

To build an avatar, send:

> Follow the attached skill, analyze my personality from the history you can access, and output avatar data as JSON.

Try the same skill with different assistants to explore whether differences reflect available history, usage context or model behavior.

## Example (fictional)

| Facet | Tendency | Evidence | Explanation |
|---|---|---|---|
| O5 Intellect | somewhat high | medium | Repeated exploration of unfamiliar theories in work and hobbies. |
| E2 Gregariousness | unknown | none | No evidence about preference for social gatherings. |

## Limitations and privacy

This is an experimental observational method, not an official IPIP-NEO-120 administration, validated psychometric test, clinical diagnosis or population ranking. It does not contain or score the 120 questionnaire items. The evidence thresholds are provisional and have not been empirically calibrated. Different assistants can disagree, and accessible conversations may be unrepresentative.

Use only for your own voluntary self-reflection, never for screening or manipulation. The skill does not request external transmission or persistence of conversation data; the host's normal data policies still apply. Do not publish your personal results or chat logs unless you intentionally choose to.

See [methodology](docs/methodology.md) and [research references](docs/references.md).

## License

MIT for the original skill and documentation. IPIP items are public domain; external publications retain their respective rights. No affiliation with the IPIP or instrument authors.

Synthetic test cases are in [evals](evals/).

Version: 0.2.0 (experimental). Contributions and reproducibility reports are welcome; please use synthetic or de-identified data.
