# Decision record D-01: stage-4 scope is PatchCore ResNet18 only

- **Date:** 2026-12-20.
- **Decision by:** the user, verbatim: "Approve the stage 4 scope statement for PatchCore ResNet18 only".
- **Resolves:** review finding F-01 (`reports/PROJECT_REVIEW.md`), by the documentation option rather than by adding a baseline.

## Scope statement (binding for all stage-4 and stage-5 reporting)

> Stage 4 evaluates a single method:
> - PatchCore with a frozen ImageNet ResNet18 backbone;
> - layers 2+3 with 3×3 neighbourhood pooling (`p3`);
> - a 10% greedy coreset and the maximum patch nearest-neighbour image score (`p3_r0.1_nn`);
> - 256×256 input;
> - on the official VisA 1-class split, all 12 categories.
>
> The final report presents **how well this one configuration performs**. It makes **no claim** that PatchCore is better or worse than PaDiM, a convolutional autoencoder, or any other method on VisA. The project did not evaluate any other method under the frozen protocol.
>
> Published VisA results of other methods may be shown **only as context**, each with its source, backbone, input resolution, crop and coreset. The differences from this project's setup are stated next to the numbers, and no ranking is claimed.
>
> The pre-protocol trial results (CAE, PaDiM, PatchCore R18 and WRN50 on pcb3 and pipe_fryum, test-exposed) stay a separate, labelled result set. They are not used to support any method comparison.

## Consequences

1. **The protocol is unchanged.**
   - `protocol/protocol.json` (amendment 3, SHA-256 `0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45`) already sets `final_test.configurations` to "PatchCore ResNet18 p3_r0.1 only".
   - This decision adds the reporting commitment above. No amendment is needed and none was made.
2. **Moot reporting rule.** The protocol's `reporting.strongest_method` rule (paired intervals between methods) cannot apply, because there is only one method. Stage-4 reporting uses the per-category and overall intervals, the 12- and 10-category robustness rule and the trial separation, all unchanged.
3. **Optional experiment E1** (`NEXT_EXPERIMENT_PROPOSAL.md`) remains compatible: all its arms are PatchCore ResNet18 variants. If E1 is ever approved and one of its arms is promoted, that change would need its own amendment **before** stage 4. The scope statement would then name the promoted configuration.
4. **Title and abstract wording:** they should describe "an evaluation of PatchCore (ResNet18) on VisA", not "a comparison of CAE, PaDiM and PatchCore".

## Still not approved

- running stage 4 itself;
- the choice between stage-4 options A and B (`STAGE4_EVALUATION_PLAN.md` §1);
- experiment E1;
- any code, protocol or package change.
