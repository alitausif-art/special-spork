# CLAUDE.md - AI Assistant Guide for special-spork

_Last updated: 2026-12-19_

This document orients AI assistants (and humans) working in this repository.
**Keep it honest and current**: update it whenever the project's structure,
stack, or conventions change. An out-of-date guide is worse than none.

## Repository Overview

**Project:** special-spork
**Status:** Asset host — the `quran-ayat` branch holds pictures of Quran ayat
(`ayat/`) that a personal iPhone widget loads by commit id, and the Python
scripts that drew them (`tools/`). `main` is still empty / pre-scaffold: no
application code, build system, or dependencies have been chosen yet.

**Do not delete, squash, rebase or force-push the `quran-ayat` branch, and do
not rename files under `ayat/`:** the widget addresses the pictures by commit id
(`4e3522a2952ffbe97b305021bc67970649909121`), so they would stop loading. If the
branch is ever merged, use a merge commit. Publish changed pictures in a new
commit and point the widget at it.

Because there is no code to describe yet, most of the sections below are
**conventions and a foundation to build on**, not documentation of existing
behavior. Sections marked _(to be defined)_ should be filled in as soon as the
relevant decision is made.

## Current Repository State

```
special-spork/        (branch quran-ayat; main has only the first two files)
├── CLAUDE.md     # This file — AI assistant guidance
├── README.md     # What the pictures are and how they were made
├── ayat/         # PNG pictures of ayat by size (m28, m24, m21, m18, s20, s18, s13) and manifest.json
└── tools/        # Python scripts that fetched the text and drew the pictures
```

- **Default branch:** `main`
- **Remote:** `alitausif-art/special-spork`
- There is no application code, package manifest, lockfile, or CI configuration
  in the repository at this time. The scripts in `tools/` need Pillow (with
  raqm), fontTools and the font named in `README.md`, which is not included.

> If you are reading this and the tree above no longer matches reality, the
> project has grown — update this file (structure, stack, build/test commands,
> architecture) as part of the same change.

## Development Setup

_(To be defined once a language/stack is chosen.)_

When a stack is added, document here:
- Prerequisites (runtime versions, system packages)
- How to install dependencies
- How to run the project locally
- How to run the test suite and linters

```bash
# Clone
git clone https://github.com/alitausif-art/special-spork.git
cd special-spork

# Install / build / test steps to be added with the first real code
```

## Development Workflow

### Branch Naming

- `main` — production-ready code (default branch)
- `feature/<short-description>` — new features
- `fix/<short-description>` — bug fixes
- `claude/<session-id>` — AI assistant working branches

Develop on a dedicated branch and open a pull request into `main`; do not commit
directly to `main`.

### Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<optional scope>): <description>

[optional body]
[optional footer]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`.

Keep commits small and atomic — one logical change each, with a message that
explains the *why*, not just the *what*.

### Pull Request Process

1. Branch from `main`.
2. Make focused, atomic commits.
3. Ensure the build, tests, and linters pass (once they exist).
4. Open a PR with a clear description of the change and its motivation.
5. Address review feedback before merging.

## Code Conventions

_(To be expanded once a language and framework are chosen.)_

General principles to follow from day one:

- Write clear, self-documenting code; prefer descriptive names over comments.
- Keep functions small and single-purpose.
- Comment only where intent isn't obvious from the code.
- Favor simplicity over cleverness; avoid speculative abstraction.
- Match the conventions of surrounding code once a codebase exists.

## Testing

_(Testing strategy to be defined.)_ Add the chosen framework, how to run tests,
and any coverage expectations here when testing is introduced.

## Architecture

_(To be documented as the project develops.)_ Add a high-level overview,
key modules/directories, data flow, and any external services or APIs here.

## Configuration & Environment

_(To be documented.)_ List required environment variables, config files, and
secrets management once they exist. Never commit secrets — use `.env` files
(git-ignored) or a secrets manager.

## Notes for AI Assistants

When working in this repository:

1. **Read before editing** — understand existing files before changing them.
2. **Keep changes minimal and focused** — only touch what the task requires.
3. **Don't over-engineer** — the project is in its infancy; resist adding
   frameworks, abstractions, or tooling that the task doesn't call for.
4. **Be honest about state** — this repo is essentially empty. Don't document
   features, commands, or architecture that don't exist yet; use the
   _(to be defined)_ placeholders instead.
5. **Keep this file current** — when you introduce a stack, build step, test
   command, or meaningful structure, update the matching section here in the
   same change.
6. **Match conventions** — once code exists, follow its established patterns.

## Useful Commands

```bash
# Git
git status                 # working tree status
git diff                   # unstaged changes
git log --oneline -10      # recent history

# Build/test/lint commands to be added once tooling is set up
```

---

_This file is a living document. AI assistants should consult it for guidance
and update it whenever the codebase's structure or conventions change._
