---
title: "Calibrating Against Delivered Actuals"
when: "Recording real hours, calibrating the cost model, accuracy reports, n=1 anchors"
tags: [calibration, actuals, ledger, accuracy, backtest, cost-model, anchor, comparables, min-samples]
related: [est/pipeline, est/company-profile, est/fidelity-modes]
---

# Calibrating Against Delivered Actuals

Everything else in this module is worth less than this: **when a project closes, record its actual hours.** Every delivered project makes the next estimate better, and the arrow into `cost-model.json` only ever moves when a human approves it.

## Recording actuals

```
record actuals for EST-20260907-acme-portal
```

Three fields decide whether a project can be compared at all, and all three are questions for a human:

- **Scope delivered.** An estimate for ten features against actuals for seven delivered ones is not evidence, and averaging it in teaches the model something untrue.
- **Excluded hours, with a reason.** Time sheets are full of waiting on clients and paused months. Leaving that in makes the estimator look pessimistic and drives every coefficient the wrong way.
- **Confidence.** A PM's recollection should not move a coefficient as hard as a time-tracking export.

A single project total with those three fields is enough to start calibrating band width and overall sizing. Per-feature hours unlock review tier and compressibility, but the ask is deliberately small, because a calibrator that demands story-level time tracking never gets run.

## Calibrating

`est-calibrate` turns actuals into proposed coefficient changes, backtests each against the delivery history ("this would have improved 7 of your last 9 estimates"), and changes nothing without a named human approving it. Every write is backed up, logged to `calibration-log.md` and reversible. **Most runs should propose nothing.**

`est_min_calibration_samples` (default 3) is how many delivered projects it takes before a pattern counts as more than a weak signal. Lower is not braver, it is noisier.

**One delivered BMad project is enough to start.** With no ledger yet, anchor mode reads that project's own epics and stories for its shape and stamps the resulting change `n=1`, so nobody mistakes it for a trend.

## Reading what the model says about itself

Never assert how calibrated the model is; read it. `cost-model.json` carries `calibration_history`. A model with no entries, or only `kind: judgement` ones, is uncalibrated; any other is calibrated against the largest `samples` count in it. `est-estimate` decides this with `is_calibrated()` and `calibration_samples()`, and everything else must agree with them.

## Accuracy

"How accurate are our estimates?" is answered by `est-calibrate --report-only`: estimate versus actual over time, and which projects never came back with hours. Each run writes `{output_folder}/calibration/{date}/accuracy-brief.json`, which Nadia reads to answer the question in conversation.

The two ways into the cost model, `est-calibrate` for evidence and Nadia's `curate.py` for judgement, both back up, log and stay reversible. Never hand-edit it.
