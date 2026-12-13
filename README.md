# ClaimTrace

**Can a correct number support a misleading research claim?**

Study 1928 reports a gain of **+0.61 percentage points** over ten seeds. Recomputing the mean confirms it. Opening the [selection log](reports/trials.csv) reveals that the authors chose the highest of six results on the test set. The arithmetic survives review. The claim of independent evaluation would fail.

[Try seven reviews offline](reports/ReviewLab.html) · [Read the review memo](docs/review.md) · [Inspect the protocol](docs/protocol.md)

Download the HTML and open it locally in a browser. No server, API key or external data required.

![Missed injected errors in ten synthetic experiments](reports/misses.png)

## Experiment

Each simulation contains 2,400 structured claims. Train two models to prioritize expert review, compare them with deterministic SQL and Python checks, then change which evidence the reviewer can see. All records are generated. No language model or PDF parser is evaluated.

| Method | Errors among first 100 reviews | Average precision |
|---|---:|---:|
| Absolute mean discrepancy | 49 | .519 |
| Logistic regression | 97 | .816 |
| Random forest | 98 | .806 |
| Table rules | 98 | .757 |
| Rules with selection log | 100 | 1.000 |

Seed 81, 480 held-out studies, 152 injected errors. Ranking and full screening answer different questions. With a 100-case budget even perfect prioritization leaves 52 errors unreviewed. Across all 480 cases, table checks flagged 98 errors. Adding selection records flagged all 152 by construction.

Across ten simulations, 592 of 1,518 injected errors escaped table checks. The share reflects the simulated error mix. It cannot estimate how often published research contains mistakes.

## Reproduce

Use Python 3.12 and run from the project root.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python experiment.py
python replicate.py
python lab.py
node check_lab.js
```

The last command uses Node 20+ for an optional logic test. The browser exercise itself requires only JavaScript. Python regenerates the reports. The reference lab uses seed 81 and a fixed worked example.

## Audit trail

- [Study-level comparison](audit.sql) and [selection policy](provenance.sql)
- [Holdout claims, features and decisions](reports/holdout.csv)
- [Raw paired runs](reports/runs.csv) and [variant logs](reports/trials.csv)
- [Metrics](reports/metrics.json) and [replications](reports/replications.csv)
- [Simulation, training and ranking](experiment.py) and [counterfactual tests](test_experiment.py)
