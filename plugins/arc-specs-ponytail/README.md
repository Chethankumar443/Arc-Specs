# Arc Specs Integration: Ponytail

Integration plugin that routes Arc Specs build handoff, audit, and review work to the installed Ponytail skill suite, with inline fallbacks. Bundles routing only. Depends on the arc-specs plugin.

## What it adds

- `skills/arc-specs-ponytail/SKILL.md`: routing skill for `ponytail`, `ponytail-audit`, `ponytail-review`, and `ponytail-task-to-pr`.

## Requirements

- The required core `arc-specs` plugin (declared as a Claude Code dependency).
- The companion skill `ponytail`, `ponytail-audit`, `ponytail-review`, and `ponytail-task-to-pr` must already be installed for the integration to take effect. This plugin does not bundle, install, or update it. When the companion is absent, Arc Specs uses its inline fallback.

## Boundaries

- No MCP servers, remote endpoints, credentials, or automatic hooks.
- Never auto-installs skills or dependencies; the Arc Specs command policy stays in force.

## Install

After adding this repository as a marketplace: `/plugin install arc-specs-ponytail@arc-specs`.

## Author and license

Author: Chethan Kumar Jagadish Ulavi (https://github.com/Chethankumar443). License: MIT (`LICENSE`).
