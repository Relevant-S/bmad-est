---
title: "Estimate Depth: quick, presale, delivery"
when: "Choosing est-estimate --mode; what each depth runs, records and renders"
tags: [fidelity, mode, quick, presale, delivery, go-no-go, ledger, range, band-width, completeness, roles]
related: [est/pipeline, est/company-profile, est/calibration]
---

# Estimate Depth: quick, presale, delivery

`est-estimate --mode` sets how much of the engine runs. The default comes from `modules.est.est_default_fidelity` (`presale` unless changed at `bmad setup est`).

| Mode | For | Runs | Records |
| --- | --- | --- | --- |
| `quick` | A go/no-go in minutes: a 400-hour deal or a 4,000-hour one? | Totals, splits and the risk quadrant. Skips dependencies, span and sensitivity, so `est-plan` cannot read it. Renders `md` only. | Nothing. A go/no-go is not an estimate anyone should later reconcile against. |
| `presale` | The client-facing estimate. Use it unless told otherwise. | Everything, all four projections, every format in `est_output_formats`. | A `draft` ledger entry. |
| `delivery` | Scope inside a running project. | Everything. The team being fitted against is a required input, not an option. | A ledger entry. |

## What every non-quick estimate carries

- **A range, computed rather than chosen.** Band width comes from an input-completeness score: how much the source documents actually said. Two paragraphs of discovery notes cannot produce a ±10% number, and the estimate hands over the questions that would tighten it.
- **No project total.** A single summed number is meaningless when work splits across roles, and it could not be reconciled anyway, because planning, QA and overhead touch no story. Every output leads with the role table, each role a low/likely/high range, showing how much traces to stories and how much the project pays regardless.
- **Roles only where they work.** Each story declares the surfaces it touches; roles whose surface is absent are dropped from that story and the shares renormalise. The architect is priced separately, as setup plus a capped weekly rate, and appears on no story.
- **Standing work on its own lines.** Scaffold, pipeline, environments and release come from the cost model's `standing_work` catalogue, ruled on item by item during extraction, and are never folded into the number silently.
- **The work an agent cannot do.** What makes a story expensive is console work: setting up a payment rail, an external identity provider, a device build. That premium is additive and named, so it is a line a client can argue with rather than an adjective.

## Renders

`est_output_formats` (a comma string, because config arrays append across layers) chooses among `md`, `csv`, `xlsx`, `html` and `brief`. The HTML report re-runs the aggregation in the browser so a feature can be unticked against a live number; `check-parity.py` verifies the two implementations agree before anyone sees it. `brief` writes `estimate-brief.json`, which is what Nadia loads to explain and defend the number.

**No rates, no currency, no margin.** The module outputs hours by role. Pricing stays with sales.
