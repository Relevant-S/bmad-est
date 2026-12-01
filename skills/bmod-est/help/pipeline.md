---
title: "The Estimation Pipeline"
when: "Order of est skills: scope -> architect -> estimate -> plan -> calibrate; Nadia alongside"
tags: [pipeline, sequence, scope, inventory, architecture, estimate, plan, calibrate, nadia, ledger, workspace, setup]
related: [est/fidelity-modes, est/architecture, est/calibration, est/company-profile]
---

# The Estimation Pipeline

Every hour in an est output traces back to a sentence in the client's own document. The skills run in a fixed order because each one consumes what the previous one wrote, and each boundary exists to stop a specific failure.

```
est-scope-extract  ->  est-architect  ->  est-estimate  ->  est-plan
   what is in scope    what we build it on   what it costs    who delivers it, and when
                                                  |
                                               ledger  ->  project delivers  ->  est-calibrate  ->  cost-model.json
```

Nadia (`est-agent-estimator`) sits beside the whole chain: she explains, defends and re-prices what it produced, and takes scope from a conversation when there is no document.

## Once per project: setup

1. `bmad setup est` asks the module's questions and writes `[modules.est]` to `_bmad/config.toml`.
2. `est-setup` seeds `_bmad/memory/est/` (cost model, architecture model and preferences, company profile, ledger), checks the document converters, and installs and proves the diagram renderer. It never overwrites a seeded file, because each becomes the company's own the moment it exists.

## Per deal

1. **`est-scope-extract`**: reads every document in any format or language and produces `feature-inventory.json`: epics, stories and the source rows behind each, every one quoting the client. It also lists every substantive passage that did *not* become scope, with a reason. **Review it before pricing.** A wrong inventory produces a confident wrong number, and that review is where invented scope gets caught. It records what the documents *say*, never what anything costs.
2. **`est-architect`** (when the stack, build-vs-buy or platform is still open): scores the stack, the sourcing per capability and the platform set, draws the required infrastructure diagram, and prices the run cost from vendor pricing pages. See `est/architecture`.
3. **`est-estimate`**: classifies each story in `classification.json` against worked exemplars, then prices a ranged estimate by BMad phase, by role and by role per story, with the standing work every project pays (scaffold, pipeline, environments, release) on its own lines. It records a ledger entry that snapshots the cost model. See `est/fidelity-modes`.
4. **`est-plan`**: answers what `est-estimate` deliberately does not, which is how long and with whom. It schedules the backlog over its own dependency graph, treats headcount as an *output* (a team you already have is a floor, never a ceiling), and re-prices each option against the calendar that option implies. Plans carry relative weeks, never dates.
5. **After delivery, `est-calibrate`**: record the real hours and let the calibrator propose backtested coefficient changes. See `est/calibration`.

## Where things live

```
_bmad/memory/est/                  shared by every est skill
  cost-model.json                  your coefficients; every one carries a `why`
  company-profile.md               team shape, stacks, QA setup, engagement model
  architecture-model.json          est-architect's weights, catalogue and gates
  architecture-preferences.md      what this company has actually delivered in
  comparables.md, calibration-log.md
  ledger/                          one entry per estimate, with its model snapshot

{est_output_folder}/{project}/     one workspace per deal
  feature-inventory.json/.md/.csv/.xlsx, inventory/, normalized/
  architecture.json/.md/.png, costs.json
  classification.json, estimate.json/.md/.csv/.xlsx/.html, estimate-brief.json
  plan.json/.md
```

The set of files each skill writes is declared, not emergent: `_bmad/est/scripts/module-outputs.yaml` names every path and the condition under which the optional ones appear, and `check-outputs.py` beside it reports anything missing or undeclared. A folder nobody can read as a set of *current* artefacts is how a leftover from an interrupted run ends up quoted at a client.

## Headless

Every skill except Nadia runs unattended with `-H`: batch twenty presale extractions overnight and triage the ones that need a human in the morning. Nadia has no headless contract on purpose, because judgement and challenge are what an unattended run cannot use.
