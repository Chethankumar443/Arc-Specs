# Arc Specs Integration: find-skills

Integration plugin that runs find-skills discovery once after an Arc Specs Standard or Full stack lock, with user-approved installs and no automatic installs. Depends on the arc-specs plugin.

## What it adds

- `skills/arc-specs-find-skills/SKILL.md`: routing skill for `find-skills`.

## Requirements

- The required core `arc-specs` plugin (declared as a Claude Code dependency).
- The companion skill `find-skills` must already be installed for the integration to take effect. This plugin does not bundle, install, or update it. When the companion is absent, Arc Specs uses its inline fallback.

## Boundaries

- No MCP servers, remote endpoints, credentials, or automatic hooks.
- Never auto-installs skills or dependencies; the Arc Specs command policy stays in force.

## Install

After adding this repository as a marketplace: `/plugin install arc-specs-find-skills@arc-specs`.

## Author and license

Author: Chethan Kumar Jagadish Ulavi (https://github.com/Chethankumar443). License: MIT (`LICENSE`).
