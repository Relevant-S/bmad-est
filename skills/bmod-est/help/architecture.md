---
title: "est-architect: Stack, Sourcing, Platform and Run Cost"
when: "What est-architect decides, why it runs before est-estimate, house platform, renderer"
tags: [architecture, stack, build-vs-buy, sourcing, platform, cloud, diagram, renderer, run-cost, house-platform, gates]
related: [est/pipeline, est/fidelity-modes]
---

# est-architect: Stack, Sourcing, Platform and Run Cost

Once a Feature Inventory exists, `est-architect` answers the question between *what is in scope* and *what it costs*: **what are we building this on, what do we write ourselves, and where does it run.**

1. **The technology stack**: language, frameworks, libraries, tooling.
2. **Sourcing, per capability**: build it, adopt an open-source solution, or buy a managed one.
3. **The platform set**: where each capability runs, across the whole viable space; frequently a combination.
4. **The infrastructure diagram**: a required output, every box saying which stories it serves.
5. **The run-cost breakdown**: one row per service, every figure quoted from the vendor's pricing page with its URL and date, re-verifiable by `cost-check.py`.

Every option is scored 0-10 on sub-scores that each rest on a stated number, with weights in `_bmad/memory/est/architecture-model.json` so a reader who weighs lock-in differently re-runs rather than argues.

## Why before est-estimate

The architecture changes the price, so it is decided first:

- **Stack selects standing work.** Three deployable services means `multi_service`, and the items gated on that switch on with their hours.
- **An unfamiliar stack is novelty.** A stack the company has never shipped makes stories novel, which the cost model prices.
- **Sourcing changes what a story is.** Integrating a bought identity provider is a different size band from building session handling.

Its output is **evidence for the estimate, not a verdict**. Sourcing never deletes scope: buying identity does not remove the identity stories, it changes how they are delivered and classified.

## The rules it holds

- **Every component serves something**: a feature id, a standing-work item or a recorded assumption. A component that serves nothing is invented infrastructure, and `architecture-check.py` fails the run on it.
- **A hard constraint is a gate, not a penalty.** Data residency, a mandated platform, an excluded licence: an option violating one is reported not viable, however well it scores.
- **The house platform is a tiebreak.** `est_house_platform` (asked at `bmad setup est`) adds a stated bonus to the team-fit and operational sub-scores of platforms the company already runs. It cannot make a non-viable option viable or overturn a materially better fit, and when it decides a close call the report says so.
- **Team fit needs `architecture-preferences.md`.** Until that file is answered, the team-fit sub-score reports null rather than an invented number.

## The renderer is a dependency

The diagram is required, so `est-architect` refuses to run without a proved renderer. `est-setup` installs the pinned Eraser CLI and `elkjs` layout engine and proves them by rendering a fixture. It needs **Node 22.12+** and a **Chromium-family browser** (set `est_chromium_path`, a personal setting, when auto-detection fails).

The first three invocations normally stop at a gate (`gate-stack.md`, `gate-sourcing.md`, `gate-platform.md`) for the operator to confirm; that is the workflow, not an error.
