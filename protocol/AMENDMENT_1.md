# Amendment 1 (APPROVED and APPLIED): synthetic-defect generator v2 → v3

**Status:** approved by the user on 2026-12-20, before any stage-3 or stage-4 run, and applied the same day.

| | File | SHA-256 |
|---|---|---|
| Original frozen protocol, kept unchanged | `protocol/protocol_v1_frozen_2026-12-20.json` | 579ad79652dc3ad9fb5157d6fa0902aa814195e9b755cd5e8c082a3d649ce622 |
| Amended protocol, now binding | `protocol/protocol.json` | cbdd99f6d3b925e012f24aa41dc0b22e7a345487fbb080f91cc1b1ebf3bf7276 |

Apart from the new `amendments` entry, the content diff between the two is exactly two lines: `generator_version` 2 → 3, and the placement sentence.

**Date:** 2026-12-20, during the stage-3 preflight, before any stage-3 or stage-4 result existed.

## Change

`proxy_validation.generator_version`: 2 → 3. The foreground used to place synthetic defects now keeps **every object at least 10% the size of the largest one** (minimum 50 px), instead of only the largest object. Nothing else in the generator changes:

- the five defect families;
- the sizes (12–1600 px);
- the visibility rules;
- the masks of exactly the changed pixels;
- the seed;
- the rule that defects stay on the object, its foreground widened by 2 px.

Add to `proxy_validation.placement`: "on any object at least 10% the size of the largest (multi-object images)".

## Why

The evidence comes from training normals and previews only: `results_validation/logs`, `protocol/stage3_preflight/proxy_preview_*.png`. These categories show several objects per image:

| Category | Objects per image (4 training normals) |
|---|---|
| candle | 4 |
| capsules | 14–17 |
| macaroni1 | 4 |
| macaroni2 | 3–4 |

**Effect of v2 there:** every synthetic defect would sit on one object. For capsules that is the largest capsule, only 1–4% of the image. The proxy would then be unrepresentative for 4 of the 12 categories.

**Other categories:** the other 8, including pipe_fryum and pcb3, have one object per image, so v3 places defects as v2 did. Their proxy sets were rebuilt anyway, because the version changed.

## What was seen when deciding

No model output of any kind: no proxy score, no validation result, no test result. The decision rests on object counts in training images and on visual previews of the generated defects.

## Applied steps

1. Update `protocol.json`:
   - `proxy_validation.generator_version` becomes 3;
   - add the placement sentence above;
   - add an `amendments` entry with this date and reason.
2. Keep the original frozen file as `protocol/protocol_v1_frozen_2026-12-20.json`, SHA-256 579ad796…ce622.
3. Record the new SHA-256 in `protocol/protocol.sha256`. Every stage-3 and stage-4 result records it.

