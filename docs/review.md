# Review memo | Methods editor

**Decision — request changes.** Two synthetic manuscripts need different remedies. One requires a new evaluation. The other can be repaired through wording alone.

## Study 1928 · evaluation design

The candidate averaged +0.60958 pp over ten paired seeds. The reported +0.61 pp is within rounding tolerance. Both arms used matching splits and epochs. The six variant gains in the selection log all come from the test set. Variant 0 won with the largest observed value.

**Proposed revision**

“We explored six variants on this dataset. The highest observed mean gain was 0.61 percentage points. Independent confirmation is pending.”

Freeze the variant before obtaining an untouched test set. Record the selection criterion and the date of the freeze. Repeating more seeds on the same tuned test set does not establish independence.

## Study 1943 · scope of language

The summary reports +0.53 pp and improvement on every seed. Seed 0 fell from 67.57554% to 66.69199%, a decline of 0.88355 pp. Four of five seeds improved. The average is defensible.

**Proposed revision**

“Mean test accuracy increased by 0.53 percentage points across five paired seeds. Four seeds improved and one declined.”

## Calibration for reviewers

Score each item 0 for absent or contradicted, 1 for incomplete and 2 for supported. Report the evidence location, explain the consequence and propose the smallest valid correction.

| Dimension | Study 1928 | Study 1943 |
|---|---:|---:|
| Arithmetic | 2 | 2 |
| Pair completeness and comparability | 2 | 2 |
| Independence of model selection | 0 | 2 |
| Scope of wording relative to observed runs | 2 | 0 |

An independence failure blocks a confirmatory claim regardless of total score. A wording error can be resolved by editing when the underlying experiment is valid. These are worked examples for training, with no human agreement study.
