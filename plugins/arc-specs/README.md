# Arc Specs - Required Plugin

Required core plugin for Arc Specs v2.3.0. It packages the complete `arc-specs` skill so an agent client can install it as one unit.

## What it adds

- `skills/arc-specs/SKILL.md`: router, profiles, Quick path, mode contracts, and command policy.
- `references/`, `scripts/verify_specs.py`, `scripts/install.py`, `hooks/pre-commit`, `tests/`, and `evals/`: the same package that `scripts/install.py` copies into a skills directory.
- No MCP servers, remote endpoints, credentials, or automatic hooks.

## Install

After adding this repository as a marketplace: `/plugin install arc-specs@arc-specs`. Other Agent Plugins 1.1.0 clients can load this folder directly. Marketplace setup is documented in the repository `README.md`.

## Author and license

Author: Chethan Kumar Jagadish Ulavi (https://github.com/Chethankumar443). License: MIT (`LICENSE`).
