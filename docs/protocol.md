# Evaluation protocol

## Evidence contract

One study has a structured claim, five, eight or ten planned paired seeds and six candidate trials. Accuracy is recorded on a 0–100 scale. The mean is the average candidate minus baseline difference in percentage points. A reported value rounded to two decimals may differ by at most 0.005 pp plus floating-point tolerance.

Each run is uniquely keyed by study, seed and arm. The SQL pairs arms before aggregation. Split IDs and training epochs must match. A universal improvement claim requires every difference to be strictly positive. The sentence is a display rendering of structured fields. No text extraction is attempted.

## Error mechanisms

| Injection | Evidence | Review disposition |
|---|---|---|
| Peak substituted for mean | Recompute paired average | Correct estimator and table |
| Missing candidate | Compare pair count with plan | Request missing log |
| Unequal epochs | Compare budgets per seed | Match training effort |
| Universal overclaim | Inspect minimum paired gain | Narrow wording |
| Different partitions | Compare split IDs | Repeat on matched data |
| Selection on test | Inspect trial metric source | Require fresh evaluation |

Normal studies simulate validation selection and independently generated final test outcomes. In contaminated studies the test differences come from the winning variant. The two processes can produce different score distributions. The strongest evidence is the recorded selection process.

## Model design

Each study contributes one row. The first 1,440 studies train the models, the next 480 select the model by hits among 100 reviews, and the final 480 measure performance. Ties in validation favor logistic regression. Score ties use ascending study ID. The last partition introduces split and selection errors. This is a designed distribution shift.

Features include mean discrepancy, distance from peak reporting, missing pairs, protocol mismatches, universal wording, minimum gain and gain dispersion. Labels come from the simulator. No IDs, injection labels, trial source or audit verdicts enter the estimators. Several features directly encode known checks, so very high validation scores are unsurprising.

The models prioritize cases. The rules additionally provide discrete flags. Average precision groups tied scores, while the review queue breaks ties by ID. The binary table rule may fill spare slots with unflagged records. The extended rule has access to more information. Its advantage measures the effect of evidence availability and the added check together.

## Limits and next study

The simulation assigns at most one injected issue to each study. A complete, trustworthy selection log is assumed. The SQL expects exactly one winner and one common metric source per study. A missing or malformed log should be escalated as unverifiable in a real implementation. A passing result means only that the implemented checks passed.

For external validation, sample consented experiment packages, blind two reviewers to system predictions, adjudicate disagreements and hold out entire projects. Track reviewer agreement, review time, missed blockers and false alarms. Evaluate free-text extraction separately from claim verification.
