---
name: est-setup
description: Prepares a project for the BMad Delivery Estimator after `bmad setup est` — seeds the shared estimator memory, checks the document converters and installs the diagram renderer. Use when the user says "run est-setup", "set up the estimator memory", "install the diagram renderer", or before the first estimate in a project that has just run `bmad setup est`.
---

# est-setup

## Overview

`bmad setup est` installs the module: it asks the settings, writes them to `[modules.est]` in `_bmad/config.toml` (and the personal `est_chromium_path` to the gitignored `_bmad/custom/config.user.toml`), seeds the typed defaults, and copies the shared scripts to `_bmad/est/scripts/`. This skill does what `bmad setup` cannot: it scaffolds the module memory the other skills share, seeds the cost model and its siblings, checks the document converters, and provisions the diagram renderer. Run it again any time — it is idempotent and never overwrites a seeded file.

`module-code: est`

## Resolution rules

- `{skill-root}` → this skill's installed directory. Its siblings are `{skill-root}/../est-estimate`, `../est-architect` and so on, which is how they find each other in an install as well as in this repo. A **shell command** resolves against the working directory, so every invocation below spells it `{skill-root}/…` and you replace it with the real path.
- `{project-root}` → the nearest folder holding `_bmad/`. In the path arguments below it must be replaced with the real project root.
- `{memory}` → `{project-root}/_bmad/memory/est/`.

## First: the module must be set up

Resolve the config: `uv run {project-root}/_bmad/scripts/resolve_config.py -p {project-root} -k modules.est`.

**If `modules.est` is missing from the resolved config, or the resolver itself is missing, tell the user to run `bmad setup est` first, and stop.** Do not ask for settings or write config yourself; `bmad setup` owns `_bmad/config.toml`, and anything written beside it would be overwritten or, in `_bmad/custom/`, would silently override the answers.

Otherwise take `est_output_folder` from the result, replacing the literal `{project-root}` token in it with the real root.

## Headless

`-H`, no TTY, or a programmatic caller: skip the conversation and still do everything below. **Never overwrite an existing `{memory}/cost-model.json`** — the same rule as interactive, and it matters more when nobody is watching. Return this and nothing else:

```json
{
  "status": "complete",
  "module": "est",
  "memory": "{project-root}/_bmad/memory/est",
  "output_folder": "{project-root}/_bmad-output/estimates",
  "seeded": ["cost-model.json", "company-profile.md"],
  "already_present": ["architecture-model.json", "architecture-preferences.md"],
  "converters_missing": ["pdftotext"],
  "renderer": {"ok": true, "chromium": "/Applications/Google Chrome.app/…", "fixture_bytes": 48211},
  "revision": "…",
  "needs_attention": [
    "company-profile.md seeded but every section still UNANSWERED — estimates will default the team profile, stack, QA platform and engagement model",
    "cost model calibrated against 3 delivered projects at project level and 1 at story level — read calibration_history for which coefficient rests on which, never assume"
  ]
}
```

When `modules.est` is missing, return `{"status": "blocked", "module": "est", "needs_attention": ["run `bmad setup est` first"]}`.

`needs_attention` is the load-bearing field: an unattended install that quietly leaves a project estimating against industry averages is worse than one that failed.

## Scaffold the module memory

The skills share one memory at `{memory}`, and most of them expect it to exist. Create `{memory}/ledger/` and `{est_output_folder}`. Every est skill resolves `est_output_folder` as the root of its per-project workspace, so when someone changes it the skills follow — this makes sure the directory they follow to exists.

**Seed the cost model** by copying `{skill-root}/../est-estimate/assets/cost-model.seed.json` to `{memory}/cost-model.json` — **only if it is not already there.** That file becomes the company's own model the moment it exists: `est-calibrate` writes to it under an audit trail, and overwriting it with the seed would discard every calibration and every logged judgement change. If it exists, leave it and say so.

**Seed the architecture model and preferences** the same way: `{skill-root}/../est-architect/assets/architecture-model.seed.json` → `{memory}/architecture-model.json` and `{skill-root}/../est-architect/assets/architecture-preferences.seed.md` → `{memory}/architecture-preferences.md`, **only if absent.** The model holds `est-architect`'s sub-score weights, its capability catalogue and its viability gates; the preferences file records what this company has actually delivered in. Kept out of `cost-model.json` deliberately — that file is hour coefficients fitted to delivered actuals, and preference weights are neither fitted nor hours.

**Seed the company profile** the same way: `{skill-root}/../est-agent-estimator/assets/company-profile.seed.md` → `{memory}/company-profile.md`, **only if absent.** The inputs it settles — team profile, BMad adoption depth, stack, QA capability, engagement model — are the ones `est-estimate` otherwise defaults silently. It arrives with every section marked **UNANSWERED**, and that marker is the state, not the file's absence: a seeded profile is not a written one. Report which sections are unanswered rather than that the file is missing.

Then create, if absent, `{memory}/comparables.md` (with a one-line heading saying what it is) and an empty `{memory}/calibration-log.md`. `est-estimate` also seeds the cost model on its own first run, so a missed seed here is recoverable — an overwritten one is not.

## Check the document converters

**There is almost nothing to install.** `convert-input.py` declares its libraries in a PEP 723 block, so `uv run` fetches them on demand. What it reads with:

| Format | Reader | Provisioned by |
| --- | --- | --- |
| xlsx, xlsm | `openpyxl` — per-tab, with the sheet's real row numbers | `uv run` |
| docx | `python-docx` | `uv run` |
| pptx | `python-pptx` | `uv run` |
| pdf | `pdftotext -layout` first, `pypdf` `extract_text()` after | **system package** (poppler) / `uv run` |
| csv, tsv, json, html, eml, md, txt | stdlib | nothing |

So the one thing worth checking is **`pdftotext`** — `shutil.which("pdftotext")`. Without it PDFs fall to `pypdf`, which loses the layout that makes a page citation locatable; without both, the source is marked `needs_native_read` and the agent reads the original directly.

`markitdown` is **not** used and must not be installed for this: it flattens away the sheet rows and page markers that citations anchor to.

Report what is available rather than failing — a missing converter degrades the extraction, it does not break it.

## Provision the diagram renderer

**This one is a dependency, not a degradation.** `est-architect`'s infrastructure diagram is a *required* output, so a setup that reports success while the renderer is absent has only moved the failure to the first artefact a client sees.

```
uv run {skill-root}/../est-architect/scripts/check-renderer.py --install [--chromium-path "<est_chromium_path>"]
```

Pass `--chromium-path` when `modules.est.est_chromium_path` is set and non-empty; the script does not read the config itself, so without the flag the answer is ignored and it auto-detects.

It installs the **pinned** `@eraserlabs/diagrams-cli` and the **pinned `elkjs`** layout engine, then **proves them by rendering a fixture and reading the bytes back** — a group, two icons and a routed connection, checked for the PNG magic number and a non-zero size.

Two prerequisites it cannot install:

| Prerequisite | If missing |
| --- | --- |
| **Node 22.12 or newer** | Exit 2, named. The renderer requires it and does not bundle it. |
| **A Chromium-family browser** | Exit 2, named. Chrome, Chromium, Edge or Brave; or set `est_chromium_path` (a personal answer — `bmad setup est` writes it to `_bmad/custom/config.user.toml`) or `CHROMIUM_PATH`. |

Both versions are pinned rather than floating: a required output must not change shape because an upstream minor shipped overnight. `elkjs` is dual-licensed EPL-2.0 OR GPL-3.0-or-later and taken under **EPL-2.0**: installed here at setup time, never vendored into the repository. The renderer positions nothing on its own, so a setup without the layout engine is a setup with no diagram; `check-renderer.py` reports `layout_engine` and exits 2 when it is absent.

Report the outcome plainly — which Chromium it found and how, whether the fixture rendered, and how many bytes came back. If it did not pass, say that `est-architect` will refuse to run and what to install; do not report the module as fully set up.

**Report `produced_by.revision` too.** A project can run a copy of this module weeks behind the repository without anything saying so — one real run was reviewed for a day against the repository's behaviour before anyone noticed it had no icon resolver and seven platform profiles instead of twenty. The same revision is stamped on every `architecture.json`. `uv run {skill-root}/../est-architect/scripts/capabilities.py --revision` prints it.

## Then hand over

Show what happened: which files were seeded and which were already present, which converters are missing, and whether the diagram renderer rendered its fixture. Two things matter more than anything above:

- **The company profile is seeded but unanswered.** Every section still marked `UNANSWERED` means `est-estimate` defaults the team profile, the stack, the QA platform and the engagement model. The sharpest: if mobile QA runs through the MCP server, the industry default overstates it threefold, so leaving it unanswered is wrong in the company's own disfavour. Nadia (`est-agent-estimator`) runs the interview in five minutes, or the file can be edited directly.
- **Say what the cost model's calibration actually is — read it, do not assert it.** `{memory}/cost-model.json` carries `calibration_history`; a model with no entries, or only `kind: judgement` ones, is uncalibrated, and any other is calibrated against the largest `samples` count in it. `est-estimate/scripts/estimate.py` decides this with `is_calibrated()` and `calibration_samples()`, and this report must agree with them rather than reach its own verdict.
