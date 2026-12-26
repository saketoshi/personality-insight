# Portfolio integration charter
2026-12-26 / planning only. Current README describes v0.4.0: caller collects evidence; SKILL evaluates supplied evidence; validator and prompt converter are already provided. Preserve this responsibility boundary and ongoing implementation work.

## Scope
Maintain personality inference as a standalone upstream component, not a cognitive runtime. Support voluntary self-analysis and fictional character creation as separate modes; distinguish observed, self-reported, assumed/creative, and unknown information. No real third-party profiling. Genome consumes validated outputs; it must not assume that all 30 facets are known or that an observational estimate is a psychometric score.

## Next work (proposed)
1. Inspect existing SKILL, schemas, scripts and evals; document actual versioned input/output contract and compatibility, not a parallel schema.
2. Expand synthetic fixtures for contradictory evidence, repeated events, missing facets, context dependence, multilingual text, assumed vs observed data; test validator and converter against each.
3. Design empirical validation separately: with explicit consent, compare against actual IPIP-NEO-120 self-report, blinded independent models, held-out scenarios and missingness; distinguish evidence levels from calibrated confidence.
4. Provide a pinned Genome import fixture and contract tests; map evidence/provenance without private source text. No changes to current public contract without ADR and migration.
5. Publish reproducible results, costs, known limitations and failed hypotheses. Do not claim scientific validity merely because schema validation passes.

## Boundary and portfolio
Genome owns dynamic cognition, motivation, learning and evolution. Forge owns creative embodiment and packaging. This repository owns evidence evaluation and static personality profile outputs. See https://github.com/saketoshi/avatar-forge/blob/main/PORTFOLIO_ROADMAP.md . Use synthetic public examples only. Implementation decisions remain with assigned maintainers; no implementation changes in this charter.
