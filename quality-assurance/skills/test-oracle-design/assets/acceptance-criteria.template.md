# Acceptance Criteria — REQ-XXXX (human-readable twin of oracle-spec.yaml)

> Generate alongside `oracle-spec.yaml` from `assets/oracle-spec.template.yaml`.
> Every section must be fillable from BA/PO intent; if a section cannot be filled,
> the criterion is not decidable → `verdict: rejected` back to BA.

## Intent
<!-- What business outcome must hold. One sentence. Owner: BA/PO Agent. -->

## Preconditions
<!-- Account/state/data conditions that must hold before the action. -->

## Inputs & bounds
<!-- Concrete input values and their boundaries (equivalence classes touched). -->

## Business invariants
<!-- What must never happen, even on failure paths. -->

## Expected behavior
- **Oracle type:** <!-- specification | metamorphic | differential | property | derived_baseline | rubric | statistical -->
- **Judgment:** <!-- deterministic expression / relation / tolerance + sampling / rubric schema -->

## Falsification example
<!-- One concrete counter-example that MUST be judged fail. No counter-example → weak oracle (warn). -->

## Failure grading
<!-- What a failure means in business consequence (maps to QA §8 severity). -->

## Failure class map
<!-- observed signal → product_defect | oracle_defect | env_flake | baseline_stale | spec_ambiguity -->

## Sign-off
- risk_tier: <!-- low | medium | high -->
- status: <!-- draft | reviewed | signed -->
- signed_by: <!-- required when status: signed; high tier blocks until signed -->
