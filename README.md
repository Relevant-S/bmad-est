# BMad Delivery Estimator

Turn whatever the client actually sent you — a 60-page SOW, a call transcript, a spreadsheet of half-written features — into an hour estimate you can defend line by line.

Built for outsourcing teams delivering with the [BMad method](https://github.com/bmad-code-org), where an agent writes most of the code and the human cost moves to specifying, reviewing and correcting it. That shift breaks pre-BMad estimating intuition, and this module encodes what replaces it.

---

## What it actually does

You point it at documents. It reads them, pulls out the features, and prices them — and every hour in the output traces back to a sentence in the client's own document.

Three properties make it different from a spreadsheet:

**The range is computed, not chosen.** Band width comes from an *input completeness score*: how much the source documents actually said. Two paragraphs of discovery notes cannot produce a ±10% number, because the arithmetic won't allow it. If you want a tighter estimate, the tool hands you the three questions that would earn it.

**Nothing is invented and nothing is silently dropped.** Every extracted feature carries a verbatim quote from its source. Every substantive passage that *didn't* become a feature is listed with a reason. Both directions are checked mechanically by re-opening the documents — not asserted.

**Every task is priced per role, and only the roles actually on it.** Each story declares the surfaces it touches — backend, frontend, design, infra, data — and roles whose surface is absent are dropped from that story entirely. A nightly reconciliation job bills no designer. The shares renormalise, so the story still costs what it costs; the hours just land on the people doing the work. The architect — who is the tech lead; there is one such role, not two — is priced separately from all of this, as **setup plus a capped weekly rate**: 30–40 hours to stand a project up, then up to 10 hours a week while it runs. All three delivered projects fit that formula exactly. It does not appear on stories at all, because an architect does not review individual stories and a bigger backlog does not buy a bigger architect.

**There is no project total.** A single summed number is meaningless when the work splits across roles, and it could not be reconciled anyway: adding up the story rows of a real estimate gave 1,752 h against a 2,414 h headline, because planning, QA and overhead touch no story. Every output leads with the role table instead, each role a range, showing how much of it traces to a story and how much the project pays regardless. **Nothing is a point value**: every story and every role carries low/likely/high, and the width says how well-specified the work is — a vague story reads wider than a detailed one.

**The coefficients are fitted to three delivered projects, and it says exactly how far each one goes.** 690 hours over 7 weeks, 360 over 3.5, 240 over 5 — all with per-role actuals. One of them also recorded effort **per story**, and that is what the size bands rest on: 206 complexity points to 240 developer hours, re-checked independently on a later slice and landing 0.7% apart. A shipped test re-prices all three from their own delivered story lists and holds the first to ±25%.

It also records where they disagree instead of averaging it away. The same kind of scope was written as 9.2, 2.9 and 3.1 hours per delivered story across the three — a threefold spread in how finely people write the same work down. The coefficients carry confidence scores from 9/10 down to 2/10, each with what would raise it, and the ones resting on nothing say so in those words.

**How finely the document was written does not decide the price.** Story sizes run on a nine-band scale from 1 to 34 complexity points, so a row holding four stories is priced as four stories instead of being flattened into the largest band available. That matters more than it sounds: before the scale reached this far, taking the anchor project's own backlog and rewriting it five times coarser — the same scope, same complexity, fewer rows — produced **0.39×** the original estimate. A client whose BA wrote in paragraphs got a cheaper project than one whose BA wrote in bullet points. A shipped test now re-slices that backlog at 2×, 3× and 5× and holds every answer within 15%.

**It learns from what you actually delivered.** When a project closes, you record the real hours. The calibrator backtests any proposed coefficient change against your delivery history and shows you "this would have improved 7 of your last 9 estimates" before you approve it. Nothing changes the model without a named human agreeing to it. **One delivered BMad project is enough to start** — it reads that project's own epics and stories for its shape, and stamps the resulting change `n=1` so nobody mistakes it for a trend.

### The one modelling idea worth understanding

**What makes a story expensive is the work an agent cannot do at all.**

The obvious answer is "the risky ones get read line by line", and it turns out to be worth almost nothing. Measured across a delivered project's 75 stories, the sensitive ones — money, personal data, authentication — average **1.05×** the routine ones. With a fresh-context agent review pass before a human reads anything, careful reading is cheap.

What is expensive is the console. Setting up a payment provider, configuring an external identity provider, standing up a device build: account creation, credentials, webhook secrets, store review, verification that only runs against the real thing. On the same delivered record, a money rail carries **+0.75 complexity points** over what the story's surface count predicts, an external IdP **+0.73**, native/device work **+0.41** — and a story touching nothing external carries **−0.07**, which is the control that makes the other three believable.

Two stories, both sized M:

| | Build | Review | Console work | **Total** |
|---|---|---|---|---|
| CRUD screen — routine, compresses well | 2.7h | 0.8h | — | **5.2h** |
| Payments flow — sensitive, compresses badly, integrates a rail | 3.0h | 2.0h | 1.2h | **6.9h** |

Same size, 1.33× the cost — and the premium is **additive**, so it is the same 1.2 hours behind a small story as a large one. Two of that project's three largest stories were its Stripe ones.

This matters commercially because it is checkable. "Payments are risky" is an adjective. "This story integrates a payment provider, and the last four times we did that it cost an extra 1.2 hours of work no agent can do" is a line a client can argue with.

---

## How the pieces fit together

```mermaid
flowchart TB
    DOCS["📄 SOW · RFP · PRD · transcript<br/>backlog.xlsx · email thread<br/>any format, any language"]
    TALK["💬 A conversation<br/>no documents at all"]

    EXTRACT["est-scope-extract<br/>─────────────<br/>scope only, read in parallel beats<br/>every feature cites the<br/>sentence it came from"]
    INV[("feature-inventory.json")]

    ARCHITECT["est-architect<br/>─────────────<br/>scores the stack, build-vs-buy<br/>per capability, the platform set<br/>every box cites the stories it serves"]
    ARCH[("architecture.json · architecture.png<br/>costs.json — every figure cites<br/>a vendor's pricing page")]

    ESTIMATE["est-estimate<br/>─────────────<br/>classifies, then prices<br/>band width computed from<br/>input completeness<br/>roles per story, from its surfaces"]
    CLASS[("classification.json<br/>what each story costs")]
    STANDING["standing work<br/>─────────────<br/>scaffold · pipeline · environments<br/>release — every project pays it"]
    OUTPUT["estimate.md · estimate.csv<br/>interactive estimate.html"]
    LEDGER[("ledger entry<br/>+ cost model snapshot")]

    CALIBRATE["est-calibrate<br/>─────────────<br/>backtest → a human approves<br/>→ logged and reversible"]
    DELIVERED["📦 a delivered BMad project<br/>its own epics and stories"]
    MODEL[("cost-model.json<br/>your coefficients")]

    PLAN["est-plan<br/>─────────────<br/>schedules the graph, staffs it,<br/>re-prices each option<br/>headcount is an OUTPUT"]
    OPTIONS[("plan.json · plan.md<br/>Gantt tabs in estimate.xlsx")]

    NADIA["📐 Nadia — est-agent-estimator<br/>─────────────<br/>explain · defend · what-if<br/>cut to a budget · triage"]

    DOCS --> EXTRACT
    TALK -.->|"Nadia captures a<br/>citable transcript"| EXTRACT
    EXTRACT --> INV --> ESTIMATE
    INV --> ARCHITECT --> ARCH
    ARCH -.->|"stack profile · sourcing notes<br/>EVIDENCE, not a verdict"| ESTIMATE
    ESTIMATE --> CLASS --> ESTIMATE
    STANDING -.->|"added openly, on its<br/>own lines"| ESTIMATE
    ESTIMATE --> OUTPUT
    ESTIMATE --> PLAN --> OPTIONS
    ESTIMATE --> LEDGER
    LEDGER -->|"project delivers<br/>you record real hours"| CALIBRATE
    DELIVERED -.->|"anchor on one project<br/>when there is no ledger yet"| CALIBRATE
    CALIBRATE -->|"only what a human approved"| MODEL
    MODEL -.->|"read on every estimate"| ESTIMATE

    NADIA -.-> OUTPUT
    NADIA -.-> LEDGER
    NADIA -.-> MODEL

    style NADIA fill:#f5f0ff,stroke:#7c5cff
    style MODEL fill:#fff8e6,stroke:#d9a441
    style STANDING fill:#fff8e6,stroke:#d9a441
    style OUTPUT fill:#eefaf0,stroke:#3fa45b
    style OPTIONS fill:#eef2fb,stroke:#002c8d
    style ARCH fill:#eef2fb,stroke:#002c8d
```

The loop at the bottom is the point: every delivered project makes the next estimate better, and the arrow into `cost-model.json` only ever moves when a human approves it.

---

## Install

This is a **BMad v7 module**: a set of skills plus a module record (`skills/bmod-est/`) that the BMad Agent reads for setup, help, the tour and update checks.

**1. Install BMad v7** in the project, if it is not there yet:

```bash
npx skills add bmad-code-org/BMAD-METHOD --skill '*'
```

**2. Add this module's skills:**

```bash
npx skills add Relevant-S/bmad-est --skill '*'
```

**3. Set it up through the BMad Agent:**

```
bmad setup est
```

It asks seven questions (where estimates go, default depth, assumed team profile, house platforms, output formats, roles, and the Chromium path, which is personal and lands in the gitignored `_bmad/custom/config.user.toml`), writes the answers to `[modules.est]` in `_bmad/config.toml`, seeds six typed defaults, and copies the shared output checker to `_bmad/est/scripts/`. Change an answer later with `bmad setup est` again; override a default in `_bmad/custom/config.toml`.

**4. Run `est-setup` once:**

```
run est-setup
```

`bmad setup` cannot do this part: it scaffolds the shared memory at `_bmad/memory/est/`, seeds `cost-model.json`, the architecture model and preferences and the company profile, but only if absent, because each becomes yours the moment it exists. It also reports which document converters are missing, and installs the pinned diagram renderer and proves it by rendering a fixture. It is safe to run again at any time.

**Two things setup can't do, and both matter more than any setting:**

1. **Run the company profile interview.** Ask Nadia. Five minutes, and it stops your estimates being priced against industry averages instead of your teams.
2. **Calibrate.** Record real hours as projects close; the shipped coefficients are fitted to someone else's delivered projects, not yours.

### Installing from a local clone

```bash
git clone https://github.com/Relevant-S/bmad-est.git
npx skills add /path/to/bmad-est --skill '*'
```

Then `bmad setup est` as above. Re-run the `npx skills add` after editing to refresh the project's copy.

### Upgrading from v6 / 1.x

1.x was a BMad v6 module: `est-setup` asked the settings itself, wrote them to `_bmad/custom/config.toml` and registered rows in `_bmad/_config/bmad-help.csv`, and it was installed with `npx bmad-method install` or as a Claude Code plugin. In 2.0.0:

- Install with `npx skills add` as above, and uninstall the `bmad-est` Claude Code plugin if you used it. BMad v7 does not scan plugin folders, so `bmad setup est` cannot see a plugin copy.
- Run `bmad setup est`, then **`bmad migrate est`**. The old est keys in `_bmad/custom/config.toml` *override* the new answers, so the migration offers to move or delete them. `bmad setup`'s v6 cleanup removes the stale `_bmad/_config/` catalogue.
- Run `est-setup` once. Nothing under `_bmad/memory/est/` changes: your cost model, ledger and company profile carry over as they are.

The `est` help topic `upgrading-from-v6` has the full mapping.

---

## Your first estimate

```
extract scope from ./client-docs/
```

Reads every file in the folder, produces `feature-inventory.json`, and shows you a coverage report — what it found, what it deliberately didn't treat as scope, and what the documents failed to say. **Review this before pricing it.** A wrong inventory produces a confident wrong number, and this review is where invented scope gets caught.

It records what your documents *say* and nothing about what any of it costs. A big workbook is cut into beats along its own grouping column and read in parallel, so the reading of a 900-row spreadsheet is not one pass trying to hold all of it at once.

```
estimate it
```

First it classifies: how big each story is, how much BMad compresses it, how hard it has to be reviewed, how clearly the source specified it, whether the team has built its shape before, and whether it carries work an agent cannot do — a payment rail, an identity provider, a device build. Those judgements land in `classification.json` keyed by story, made against worked exemplars quoted from a delivered project rather than against adjectives — and a run of them is checked for drift before anything is priced. They live apart from the inventory so that re-reading the client's documents can never quietly overwrite a call you made.

Then it produces the range, split by BMad phase (`planning`, `planning-review`, `spec`, `build`, `review`, `rework`, `qa`, `overhead`), by role (`dev`, `devops`, `qa`, `ba`, `ux`, `architect`) **and by role per story**, plus a ledger entry that snapshots the exact coefficients used.

It also adds the work no client document describes — repo scaffold, pipeline, environments, release process. The hours come from the cost model's `standing_work` catalogue, so the same pipeline costs the same on every estimate; **which items apply is decided during extraction**, item by item with a reason on each, including the ones the client is bringing. Those appear as their own labelled lines with their own total, never folded into the number silently, and the estimate reports what was declined as well as what was charged. An item nobody ruled on is charged anyway — the failure mode here has to be paying twice, never silently discounting. `--no-standing-work` drops the block entirely when the client is bringing a platform that already has all of it.

Everything reads in **build sequence**: the inventory and the estimate are both grouped by epic and ordered dependencies-first, and the order is not taken on trust — `inventory-check.py` rolls every story dependency up to epic level and reports an epic sequenced before something it stands on.

```
talk to Nadia
```

Then ask her things a spreadsheet can't answer:

- *"Why is the payments feature four times the settings screen?"*
- *"The client says this should be half — where's the actual give?"*
- *"What if we drop the pricing engine?"* — she re-prices it properly. On a worked example, dropping a story worth **92.9h** of its own effort changed the project by **117.1h**, because QA, overhead and planning all scale with what remains. Quoting the story's own hours would have been wrong by a quarter, in the direction that sounds plausible. She also reports where the saving lands by role — on that cut, `dev −83.3h`, `qa −16.9h`, `devops 0.0h`.
- *"What fits in 600 hours?"* — a cut line where every figure is a genuine re-price, ordered to disturb as little as possible, with anything the budget didn't actually need put back.
- *"Play the client and attack this number."*

---

## The seven skills

| Skill | What you say | What you get |
|---|---|---|
| **est-scope-extract** | *"extract scope from this RFP"* | Epics → stories → the source rows each was built from, every one citing its own line, plus an explicit list of what wasn't treated as scope |
| **est-architect** | *"what should we build it on"* / *"buy or build"* / *"which cloud"* | A scored technology stack, a build/adopt/buy decision per capability, a platform set across the whole viable space, an infrastructure diagram, and a run-cost breakdown where every figure cites a vendor's own pricing page |
| **est-estimate** | *"estimate this"* / *"quick gut-check"* | Ranged hours split by phase and by role, per story; markdown, CSV, and an interactive HTML report |
| **est-plan** | *"what team do we need"* / *"how long with three devs"* | Staffed delivery options, each with its own estimate, a justified headcount and a Gantt in the same workbook |
| **est-agent-estimator** (Nadia) | *"talk to Nadia"* | Explanation, defence, what-ifs, cut lines, portfolio triage, cost-model curation |
| **est-calibrate** | *"how accurate are our estimates?"* | Accuracy report; backtested, human-approved coefficient changes — or an anchor fitted to one delivered project |
| **est-setup** | *"run est-setup"* (after `bmad setup est`) | Seeded memory, converter check, a proved diagram renderer |

Every skill runs standalone and headless (`-H`) except Nadia — batch twenty presale extractions overnight, and let a human triage the ones that need attention in the morning.

### Hours here, schedule next door

`est-estimate` answers what the work costs. It deliberately does **not** answer how long it takes — the same scope delivered by three people and by six is two different estimates, not one estimate with two dates. `est-plan` is where that question is answered: it schedules the backlog over its own dependency graph, decides how many people the work can actually keep busy, and re-prices every option against the calendar that option implies. The architect is `setup + a capped weekly rate` and ceremony is `rate × weeks × people`, so a longer plan genuinely costs more — and the plan shows which lines moved and which did not.

Headcount is an **output**. The default assumption is that you can hire; a team you already have is a floor the sweep may add to, never a ceiling. Every addition is justified against the graph — *"291 h of developer work fills 100% of 2 × 4.8 weeks, and no dependencies cross the split"* — and every refusal names its numbers: *"2 UXs would be 41% occupied against a 75% floor — 115 idle hours."*

Plans carry **relative weeks, never dates**. Week 1 is whenever you start.

### The interactive report

`estimate.html` is self-contained and shareable. Untick a feature and the whole range recomputes live — including the project overheads that shrink with it. Open it in the client call and *"your number is too high"* becomes *"which of these do you want"*.

---

## Where things live

```
_bmad/memory/est/               ← shared by every est skill
├── cost-model.json             ← your coefficients. Every one carries a `why`.
├── company-profile.md          ← your teams, stacks, QA setup — four coefficients hang on it
├── comparables.md              ← past projects: estimated vs actual
├── calibration-log.md          ← every coefficient change and how to reverse it
└── ledger/                     ← one entry per estimate, with its model snapshot

{est_output_folder}/{project}/        ← defaults to {output_folder}/estimates
├── feature-inventory.json      ← ordered epics → stories → the source rows behind each
├── feature-inventory.md        ← index; the epic table in build sequence, linking to each page
├── inventory/                  ← a page per epic in build order, each story with its rows
│                                 quoted in full, plus standing.md — the foundation work this
│                                 project pays, and what it declines
├── feature-inventory.xlsx      ← Stories and Tasks on two tabs, hyperlinked both ways
├── feature-inventory.csv       ← the same two tables in plain text, joined on story id
│   + .tasks.csv
├── classification.json         ← what each story costs to build, keyed by story id
├── estimate.json               ← the full estimate, with per-story role splits
├── estimate.md / .html         ← the shareable renders, led by the role table
├── estimate.csv                ← the inventory's Stories columns, plus the priced ones
│   + .tasks.csv / .xlsx        ← its Tasks columns, and both tabs in one workbook
└── normalized/                 ← converted sources, so citations stay verifiable
```

**Every reference in those renders resolves.** A story links to its rows, a row to the exact
line of the converted source it was read from, a dependency to the story it depends on with
the sentence that stated it. The inventory is meant to be read *instead of* the client's
document, not as an index into it — so a row carries the client's own sentence, not a
pointer to where the sentence lives.

**The set of output files is declared, not emergent.** `skills/bmod-est/scripts/module-outputs.yaml` (installed to `_bmad/est/scripts/`) names every path each skill writes and the condition under which the optional ones appear; `check-outputs.py` reports anything missing or undeclared. A folder nobody can read as a set of *current* artefacts is how a leftover from an interrupted run ends up quoted at a client.

**The cost model is a data file, not code.** Open it, read it, argue with it. There is no coefficient in this module that a human can't interrogate — and the two ways to change it (`est-calibrate` for evidence, `curate.py` for judgement) both back up, log, and stay reversible.

---

## Configuration

Thirteen settings under `modules.est`. Seven are asked by `bmad setup est`; six are typed defaults it seeds silently, overridable in `_bmad/custom/config.toml`.

| Setting | Default | How it is set | What it does |
|---|---|---|---|
| `est_output_folder` | `{project-root}/_bmad-output/estimates` | asked | The root of every project workspace; move it and the skills follow |
| `est_default_fidelity` | `presale` | asked | `quick` for a go/no-go, `delivery` for scope inside a running project |
| `est_default_team_profile` | `balanced` | asked | Assumed when nobody knows who'll do the work |
| `est_house_platform` | `aws` | asked | Platforms you already run, as a **tiebreak weight** for `est-architect`, never a gate |
| `est_output_formats` | `md,csv,xlsx,html,brief` | asked | What gets rendered; a comma string, because arrays concatenate across config layers |
| `est_roles` | `architect,dev,devops,qa,ba,ux` | asked | No PM: the Architect absorbs it during planning, and appears only on project-level work |
| `est_chromium_path` | *(blank)* | asked, **personal** | Chromium for diagram rendering; blank auto-detects |
| `est_show_manual_baseline` | `false` | default | Internal pre-BMad comparison; usually off for client output |
| `est_report_calendar_duration` | `true` | default | Derived elapsed weeks, always secondary to hours |
| `est_min_calibration_samples` | `3` | default | Delivered projects before a pattern beats a weak signal |
| `est_sprint_length_days` | `10` | default | For delivery-mode capacity fitting |
| `est_diagram_renderer` | `eraser` | default | Eraser's own MIT-licensed renderer, pinned and proved by `est-setup` |
| `est_knowledge_pack_source` | *(blank)* | default | Shared cost model location; blank = local only |

**No rates, no currency, no margin.** The module outputs hours split by role and nothing more. Pricing stays with your sales team.

---

## The company profile

One file matters more than every setting above: `_bmad/memory/est/company-profile.md`. Some of the cost model's coefficients are a choice between variants (team seniority, BMad adoption depth, stack, QA capability, engagement model), and every estimate makes those choices whether or not anybody decided them. The defaults are not neutral: with mobile QA through the MCP server, an unanswered profile overstates your own mobile estimates threefold.

`est-setup` seeds it with every section `UNANSWERED`; Nadia runs the five-minute interview (`/est-agent-estimator`), or edit it yourself. The `est` help topic `company-profile` has the variant table and what each one moves.

---

## Getting it to compound

Everything else in this module is worth less than this: **when a project closes, record its actual hours** (`record actuals for EST-20260907-acme-portal`). Scope delivered, excluded hours with a reason, and confidence are the three fields that decide whether a project can be compared at all; a project total with those three is enough to start. The `est` help topic `calibration` covers recording, calibrating and reading what the model says about itself.

---

## Requirements

- **A BMad v7 project** with the `bmad` skill (core-tools 7.0.0 or newer). The skills read config through `_bmad/scripts/resolve_config.py`.
- **Python 3.11+** and [`uv`](https://docs.astral.sh/uv/). Most scripts are stdlib-only; `uv run` handles the rest.
- **Node 22.12+ and a Chromium-family browser**, for `est-architect` only — and **not optional there**: the infrastructure diagram is a required output, so `est-setup` installs the pinned renderer and proves it by rendering a fixture, and `est-architect` refuses to run without it. Neither is bundled. The other six skills do not touch them.
- **`pdftotext`** (poppler), optional. Everything else the converter needs — `openpyxl`, `python-docx`, `pypdf`, `python-pptx` — is declared inline in the script, so `uv run` fetches it; there is nothing to install by hand. Without `pdftotext` a PDF falls to `pypdf` and loses the layout that makes a page citation locatable; without either, extraction reads the original natively, which is slower and loses spreadsheet row anchors. `est-setup` checks what's present.

---

## Development

```bash
# All suites. Run through uv: the record tests need Python 3.11 for tomllib, the
# same requirement BMad's own scripts carry, and
# openpyxl for the workbook suites — without it they skip rather than fail, which
# is how the xlsx tests once went a release without running.
# -B matters too: macOS Python caches bytecode centrally, where a same-length
# edit within one second can defeat cache invalidation and run stale code.
# The resolver and schema tests use BMad's real scripts: point BMAD_SCRIPTS_DIR at a
# v7 `bmad` skill's scripts/ folder, or they skip and say so.
export BMAD_SCRIPTS_DIR=/path/to/.claude/skills/bmad/scripts
for d in skills/*/scripts/tests; do
  for f in "$d"/test-*.py; do
    (cd "$d" && uv run --python 3.11 --with pyyaml --with openpyxl python -B "$(basename "$f")")
  done
done

# Validation by recovery: perturb the cost model, generate actuals from the
# perturbed version, and assert the calibrator recovers the bias — and equally
# that it proposes nothing when there is nothing to find.
python3 -B skills/est-calibrate/evals/ground-truth.py

# The interactive report recomputes the estimate in the browser, which means two
# implementations of one model. This executes both and compares them.
uv run skills/est-estimate/scripts/check-parity.py <workspace>/estimate.json

# Adversarial whole-inventory shapes: a thin brief cannot look certain, compression
# does not rescue a sensitive feature, adding people cannot beat a dependency chain.
uv run skills/est-estimate/evals/run-cases.py

# The same idea for planning: a chain that cannot be hired away, a bigger team
# that is the wrong team, a roster that is a floor rather than a ceiling, and a
# schedule that reprices the calendar without touching the scope.
uv run skills/est-plan/evals/run-cases.py

# Every file the module writes is declared. This names anything missing from a
# workspace, or present in it that nothing declared.
uv run skills/bmod-est/scripts/check-outputs.py --skill est-estimate --workspace <dir>

# A cost model from before schema 2.0 prices overhead as a share of scope and has no
# surfaces. This converts it, keeping every calibrated value it can and saying plainly
# which sections changed shape and had to be reset.
uv run skills/est-estimate/scripts/migrate-cost-model.py _bmad/memory/est/cost-model.json --in-place
```

Design notes, the full cost model specification, and the build history live in [`docs/reports/estimation-module-plan.md`](docs/reports/estimation-module-plan.md).

---

## License

ISC
