# Arc Specs Integration: prompt-translator

Integration plugin that uses the installed prompt-translator skill for Arc Specs Raw-to-Pro translation while Arc Specs assumptions, traceability, and command policy stay authoritative. Depends on the arc-specs plugin.

## What it adds

- `skills/arc-specs-prompt-translator/SKILL.md`: routing skill for `prompt-translator`.

## Requirements

- The required core `arc-specs` plugin (declared as a Claude Code dependency).
- The companion skill `prompt-translator` must already be installed for the integration to take effect. This plugin does not bundle, install, or update it. When the companion is absent, Arc Specs uses its inline fallback.

## Boundaries

- No MCP servers, remote endpoints, credentials, or automatic hooks.
- Never auto-installs skills or dependencies; the Arc Specs command policy stays in force.

## Install

After adding this repository as a marketplace: `/plugin install arc-specs-prompt-translator@arc-specs`.

## Author and license

Author: Chethan Kumar Jagadish Ulavi (https://github.com/Chethankumar443). License: MIT (`LICENSE`).
