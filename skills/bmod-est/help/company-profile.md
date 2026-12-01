---
title: "The Company Profile"
when: "company-profile.md: what it settles, why the defaults are not neutral, the interview"
tags: [company-profile, team-profile, seniority, bmad-adoption, stack, qa, mobile, mcp, engagement, unanswered, nadia]
related: [est/fidelity-modes, est/calibration, est/pipeline]
---

# The Company Profile

The settings `bmad setup est` asks for matter less than one file: `_bmad/memory/est/company-profile.md`.

## Why it exists

Most of the cost model is the same for everyone: what a story costs by hand, how much BMad compresses it, how hard a payments feature is to review. But some coefficients are a **choice between variants**, and the model cannot know which applies to you. Every estimate makes those choices whether or not anybody decided them.

| What it settles | What changes |
| --- | --- |
| **Team shape and seniority** | Specification, review and rework: `senior-heavy` ×0.8 / ×0.8 / ×0.7 against `junior-heavy` ×1.3 / ×1.4 / ×1.6. Build hours are untouched, because the agent writes the code either way. |
| **BMad adoption depth, per team** | A `new-to-bmad` modifier: ×1.2 spec, ×1.2 review, ×1.5 rework. Recorded per team because it is meant to decay; calibration retires it once a team's actuals stop showing it. |
| **Dominant stacks** | Which standing work applies. `mobile_plus_backend` adds release process; `multi_service` adds an integration environment. |
| **QA capability** | A share of the story-work total: web 9.5%, mobile manual 23.8%, mobile through the MCP server 7.9%. |
| **Engagement model** | Overhead in hours per person per week: `low_touch` 2.0, `standard` 3.5, `high_touch` 5.0+. It follows the calendar. |

**The defaults are not neutral.** If mobile testing runs through the MCP server, the industry default overstates it threefold, so an unanswered profile is wrong in the company's own disfavour.

## What it is

Prose, not config; nothing parses it. `est-setup` seeds it with every section marked `UNANSWERED` and the coefficient each one selects printed beside it. `est-estimate` reads it to settle its profile inputs, and `est-calibrate` reads it to judge whether a team's learning-curve modifier has done its job.

**A seeded profile is not a written one.** While a section says `UNANSWERED`, that input is defaulted. The estimate is still produced and each assumption is logged to the workspace memlog, but an assumption nobody made is a weak answer to "how did you arrive at this?"

## Filling it in

Ask Nadia (`est-agent-estimator`); the interview takes about five minutes. Or edit the file directly. Rates and commercials do not belong in it; delivered-hours anchors from past projects go in `comparables.md` with their source.

`est_default_team_profile` (asked at `bmad setup est`) is what an estimate assumes when the profile does not settle team shape, which is the normal case at presale.
