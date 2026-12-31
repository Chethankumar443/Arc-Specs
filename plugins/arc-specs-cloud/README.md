# Arc Specs Cloud - Cloud Plugin

Cloud-session edition of Arc Specs v2.3.0 for remote, web, and cloud agent environments. It is the same skill and validator with explicit rules for sessions that do not share your local user configuration.

## What it adds

- `skills/arc-specs-cloud/SKILL.md`: the complete Arc Specs workflow plus Cloud Session Rules.
- The same references, validator, installer source, hook template, tests, and evals as the core package.
- No MCP servers, remote endpoints, credentials, or automatic hooks. It neither installs nor requires local hooks.

## Install

Add this repository as a marketplace, then run `/plugin install arc-specs-cloud@arc-specs`. The Claude Code manifest declares `arc-specs` as a dependency. Agent Plugins clients without dependency resolution should load `plugins/arc-specs` alongside this folder.

## Author and license

Author: Chethan Kumar Jagadish Ulavi (https://github.com/Chethankumar443). License: MIT (`LICENSE`).
