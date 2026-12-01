---
title: "Upgrading est from 1.x (BMad v6)"
when: "Project set up with the v6 est-setup; custom-layer keys, stale help rows"
tags: [upgrade, migration, v6, v7, est-setup, custom-config, bmad-help, module-yaml]
related: [est/pipeline]
---

# Upgrading est from 1.x (BMad v6)

est 2.0.0 is a BMad v7 module. What changed:

| 1.x (v6) | 2.0.0 (v7) |
| --- | --- |
| `est-setup` asked the settings and wrote them to `_bmad/custom/config.toml` | `bmad setup est` asks them and writes `[modules.est]` to `_bmad/config.toml`; `est_chromium_path` is personal and stays in the gitignored `_bmad/custom/config.user.toml` |
| `est-setup` merged rows into `_bmad/_config/bmad-help.csv` | Help comes from the `bmod-est` record (`help/routing.toml`, topics, roster), read by the `bmad` skill |
| `module.yaml`, `module-help.csv` | `skills/bmod-est/bmod.toml`, `help/routing.toml` |
| `check-outputs.py` under `est-setup/scripts/` | `_bmad/est/scripts/check-outputs.py`, copied by `bmad setup` |
| Installed with `npx bmad-method install` or as a Claude Code plugin | `npx skills add Relevant-S/bmad-est --skill '*'` |

`est-setup` still exists and still does what `bmad setup` cannot: seeding `_bmad/memory/est/`, checking converters, and installing the diagram renderer. Nothing under `_bmad/memory/est/` changes in the upgrade.

## The one trap

A 1.x install wrote every est setting to `_bmad/custom/config.toml`. That layer **overrides** `_bmad/config.toml`, so after the upgrade the old values silently win over whatever is answered at `bmad setup est`. `bmad migrate est` finds those keys and offers to move them into the v7 answers or delete them.

## Steps

1. `npx skills add Relevant-S/bmad-est --skill '*'` (and remove any plugin-installed copy).
2. `bmad setup est`.
3. `bmad migrate est` and accept what it proposes.
4. Run `est-setup` once; it is idempotent and keeps every seeded file.
