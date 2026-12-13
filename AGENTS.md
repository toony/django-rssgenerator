# AGENTS.md — rules for AI agents working on this repository

## Language

- **This file and, more generally, all documentation must be written in English.**
  French is advised for the conversation with the maintainer, but is not mandatory.

## Mandatory rules

1. **Ask before any commit** — never run `git commit` without explicit approval from the user in the current conversation.
2. **Ask before any push** — never run `git push` (including `--force` or pushing tags) without explicit approval.
3. **Always test locally before committing or pushing** — run the relevant checks locally (the same commands CI runs: lint, package build, Django checks, Docker build/smoke test) and make sure they pass before proposing a commit or a push.

*(More rules may be added here over time.)*
