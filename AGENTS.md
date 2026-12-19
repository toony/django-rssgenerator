# AGENTS.md — rules for AI agents working on this repository

## Language

- **This file and, more generally, all documentation must be written in English.**
  French is advised for the conversation with the maintainer, but is not mandatory.

## Mandatory rules

1. **Ask before any commit** — never run `git commit` without explicit approval from the user in the current conversation. Always show the full commit message to the user and wait for explicit validation before committing.
2. **Ask before any push** — never run `git push` (including `--force` or pushing tags) without explicit approval.
3. **Always test locally before committing or pushing** — run the relevant checks locally (the same commands CI runs: lint, package build, Django checks, Docker build/smoke test) and make sure they pass before proposing a commit or a push.
4. **Keep git history linear** — use fast-forward merges only (`git merge --ff-only`): rebase feature branches onto the target branch before merging, instead of creating merge commits.

*(More rules may be added here over time.)*
