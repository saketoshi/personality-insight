# Methodology — v0.4.2

## Two distinct methods

| | IPIP-NEO-120 | Personality Insight |
|---|---|---|
| Input | Participant's answers to 120 published items | Evidence items prepared by the caller |
| Output | Questionnaire scores | Qualitative tendencies and evidence coverage |
| Validation | Published psychometric studies | Not yet validated |
| Missing information | Handle according to instrument administration rules | Explicit unknown; no imputation |

The skill borrows the facet taxonomy, not the instrument's validity or normative scores. Each facet has four items in the questionnaire; the skill does not reproduce or ask those questions.

## Pipeline

1. **Caller, outside this skill:** collect history or define a character, and prepare the input. Every item states its origin.
2. Check the input; reject items that are not about the subject, not allowed for that kind of subject, or sensitive.
3. Map items to facets; record direction, reasons, alternative explanations and counterevidence.
4. Apply the provisional tendency and evidence-level rules in [SKILL.md](../SKILL.md).
5. Aggregate only domains with at least four assessable facets. Preserve unknowns.
6. Output a profile. Avatar behaviors are a design aid, not a further measurement.

For a fictional character there is no true personality to recover. `defined` means its creator said so, and `assumed` means the caller filled it in; neither is an observation. The validation proposed below applies only to real users.

Evidence levels are heuristic, not calibrated probabilities. Low evidence restricts the strength of the conclusion. Missing data, job demands, AI prompting style and conversational topic frequency must not be treated as direct indicators of personality.

## Avatar check (small, synthetic)

Question: does a chat model play a character better when it is given the profile than when it is given only the one-line request? Fictional characters held scripted twelve-turn Japanese conversations; judges who did not know which was which compared the two. Both sides got the same acting rules.

**Correction.** Versions 0.4.0 and 0.4.1 reported that the profile won (17 of 24 and 14 of 18 votes). Those counts came from one conversation each and did not hold on others: a later version won 22 of 36 votes on one conversation and a similar one 8 of 36 on the next. Tests of v0.4.2 used twelve characters on several unseen conversations and counted one result per character and conversation:

| Given to the model, besides the acting rules | Player | Won / lost / even against the request alone |
|---|---|---|
| Shortened profile, including core traits and tensions | larger model | 9 / 15 / 0 |
| Core traits and tensions, with "mostly do not use them" | larger model | 1 / 23 / 0 |
| Request, speech style, what to avoid (v0.4.2 default) | larger model | 9 / 14 / 1 |
| Request, speech style, what to avoid (v0.4.2 default) | small model | 5 / 14 / 5 |
| Request and speech style | larger model | 4 / 12 / 8 |
| Request and speech style | small model | 7 / 14 / 3 |

So nothing added to the request made a single conversation better. Judges found that players given traits and sample lines acted out the list and sounded less natural. What the default does improve is sameness: when judges compared two separate conversations by the same character, it was the more consistent in 16 of 36 votes, the request alone in 3, with 17 ties (4.92 against 4.53 of 5).

The script therefore leaves traits, tensions, behaviors and sample lines out of a character's prompt, keeps speech and what to avoid by default, and offers `--request-only` where one good conversation matters more than sameness. The profile's other parts are for checking a character, choosing its look and voice, and reviewing how it is played; their value there has not been measured.

Limits: the players and judges are models of one family, all characters are fictional, the conversations are scripted, and several variants were tried, so small differences mean little. Profiles of the user were not part of this test; their prompts still include the traits, because there is no request to rely on.

## Proposed validation (not yet performed)

A [synthetic pilot](../experiments/self-report-comparison/RESULTS.md) has tried the procedure and the scoring code on eight simulated people. No real person has taken part, so everything below is still to do.

- With informed consent, collect actual IPIP-NEO-120 self-report results and a fixed, authorized conversation sample per participant. Keep the self-report hidden from the evaluating AI.
- Have several models independently analyze the identical sample, then repeat using each model's naturally available history to separate model effects from source effects.
- Track facet coverage and missingness alongside directional agreement, ordinal rank correlation, inter-rater agreement, repeatability and error by conversation context. Do not exclude unknown cases silently or interpret arbitrary ordinal labels as interval scores.
- Separate tuning and held-out evaluation participants. Predefine metrics and decision rules before testing; report uncertainty and selection effects.
- Treat self-report as a useful reference, not perfect ground truth. Do not infer diagnosis, political beliefs or other sensitive attributes; O6 is unknown by design in the conversational method.
- Use consented, minimized and de-identified or synthetic examples for public reports. Avoid publishing original conversations.

## Known limitations

The thresholds, domain coverage rule and qualitative labels are design decisions, not findings of the cited literature. Ordinary assistant interactions can reveal only a limited view. Long histories may still have systematic omissions. The cited studies do not establish validity at all 30 facets for this skill. Model, language, context and retrieval differences may affect results. No accuracy claim is made.
