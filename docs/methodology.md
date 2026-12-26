# Methodology — v0.2.0

## Two distinct methods

| | IPIP-NEO-120 | Personality Insight |
|---|---|---|
| Input | Participant's answers to 120 published items | Available user-authored conversation evidence |
| Output | Questionnaire scores | Qualitative tendencies and evidence coverage |
| Validation | Published psychometric studies | Not yet validated |
| Missing information | Handle according to instrument administration rules | Explicit unknown; no imputation |

The skill borrows the facet taxonomy, not the instrument's validity or normative scores. Each facet has four items in the questionnaire; the skill does not reproduce or ask those questions.

## Inference pipeline

1. Inventory sources actually available; sample multiple contexts and periods.
2. Extract independent user-authored evidence and self-reported behavior.
3. Map evidence to facets; record direction, source type, alternative explanation and counterevidence.
4. Apply the provisional tendency and evidence-level rules in [SKILL.md](../SKILL.md).
5. Aggregate only domains with at least four assessable facets. Preserve unknowns.
6. Report actual source coverage and limitations.
7. On request, derive avatar behaviors from the rated evidence. This is a design aid, not a further measurement; unknown facets are returned to the user as questions.

Evidence levels are heuristic, not calibrated probabilities. Low evidence restricts the strength of the conclusion. Missing data, job demands, AI prompting style and conversational topic frequency must not be treated as direct indicators of personality.

## Proposed validation (not yet performed)

- With informed consent, collect actual IPIP-NEO-120 self-report results and a fixed, authorized conversation sample per participant. Keep the self-report hidden from the evaluating AI.
- Have several models independently analyze the identical sample, then repeat using each model's naturally available history to separate model effects from source effects.
- Track facet coverage and missingness alongside directional agreement, ordinal rank correlation, inter-rater agreement, repeatability and error by conversation context. Do not exclude unknown cases silently or interpret arbitrary ordinal labels as interval scores.
- Separate tuning and held-out evaluation participants. Predefine metrics and decision rules before testing; report uncertainty and selection effects.
- Treat self-report as a useful reference, not perfect ground truth. Do not infer diagnosis, political beliefs or other sensitive attributes; O6 is unknown by design in the conversational method.
- Use consented, minimized and de-identified or synthetic examples for public reports. Avoid publishing original conversations.

## Known limitations

The thresholds, domain coverage rule and qualitative labels are design decisions, not findings of the cited literature. Ordinary assistant interactions can reveal only a limited view. Long histories may still have systematic omissions. The cited studies do not establish validity at all 30 facets for this skill. Model, language, context and retrieval differences may affect results. No accuracy claim is made.
