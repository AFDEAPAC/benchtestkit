# Contributing to BenchtestKit

Thanks for contributing! BenchtestKit uses a **fork + pull request** model and
keeps a **strictly linear history**: every change lands on `main` via
**Rebase and merge**, never a merge commit. This document explains the workflow
and the few rules that keep the history clean.

## Before you start

Read the project standards and follow them in every change:

- [`AGENTS.md`](AGENTS.md) - entry point to all standards.
- [`docs/standards/architecture.md`](docs/standards/architecture.md) - the
  Clean Architecture dependency rule.
- [`docs/standards/python-style.md`](docs/standards/python-style.md) and
  [`docs/standards/shell-style.md`](docs/standards/shell-style.md) - coding
  style.
- [`docs/standards/comment-content-rule.md`](docs/standards/comment-content-rule.md)
  - what a comment may and may not say.
- [`docs/standards/conventional-commits.md`](docs/standards/conventional-commits.md)
  - the commit message format (commit messages **must** be in English).
- [`docs/standards/result-schema.md`](docs/standards/result-schema.md) - read
  when touching results, CSV, parsers, or regression.

## Workflow at a glance

```mermaid
flowchart LR
    A[Fork the repo] --> B[Clone + add upstream]
    B --> C[Sync main from upstream]
    C --> D[Create feature branch]
    D --> E[Commit changes<br/>Conventional Commits]
    E --> F[Rebase onto upstream/main]
    F --> G[Open Pull Request]
    G --> H[Review + CI]
    H --> I[Maintainer: Rebase and merge]
    I --> C
```

The loop is intentional: after every merge you go back to **sync `main`** and
branch fresh. You never reuse a merged branch and you never commit to `main`.

## 1. Fork and clone

Fork the canonical repository
([`AFDEAPAC/benchtestkit`](https://github.com/AFDEAPAC/benchtestkit)) on GitHub,
then clone **your fork**:

```shell
git clone git@github.com:<your-username>/benchtestkit.git
cd benchtestkit
```

## 2. Configure remotes

`origin` is your fork (you push here); `upstream` is the canonical repository
(you only ever pull from it). Make `upstream` fetch-only so an accidental
`git push upstream ...` fails instead of pushing to the canonical repo:

```shell
git remote add upstream git@github.com:AFDEAPAC/benchtestkit.git
git remote set-url --push upstream DISABLED
git remote -v
# origin    git@github.com:<your-username>/benchtestkit.git (fetch)
# origin    git@github.com:<your-username>/benchtestkit.git (push)
# upstream  git@github.com:AFDEAPAC/benchtestkit.git         (fetch)
# upstream  DISABLED                                         (push)
```

## 3. Sync your `main`

Your `main` must always be a clean mirror of `upstream/main` - never commit to
it directly. Use a fast-forward so it can never diverge:

```shell
git switch main
git fetch upstream
git merge --ff-only upstream/main
git push origin main
```

If `--ff-only` is rejected, your `main` has diverged (you accidentally
committed to it). First move any commits worth keeping onto a feature branch
(`git switch -c feat/...`), then reset `main` back to the canonical history:

```shell
git switch main
git fetch upstream
git branch backup/main-before-reset    # safety net before rewriting main
git reset --hard upstream/main
git push --force-with-lease origin main # only your fork's main, never upstream
```

The final force-push is only needed if you had already pushed the diverged
`main` to your fork; if `main` only drifted locally, plain `git push` (or
nothing) is enough.

## 4. Create a feature branch

Always branch from an up-to-date `main`. Use a short, descriptive,
type-prefixed name:

```shell
git switch main
git switch -c feat/verbose-output      # or fix/..., docs/..., refactor/...
```

## 5. Make your changes

- Follow the standards listed above.
- Set up the dev environment and run the checks locally before pushing:

```shell
python -m pip install -e ".[dev]"
ruff check .
mypy --strict benchtestkit benchmarks
pytest
```

- Commit with [Conventional Commits](docs/standards/conventional-commits.md),
  one logical change per commit, e.g.:

```shell
git commit -m "feat(progress): add verbose/quiet progress output"
```

  If you use an agentic tool such as [Cursor](https://cursor.com), you can run
  the bundled [`/git-commit`](skills/git-commit/SKILL.md) skill to analyse your
  staged changes and generate a Conventional Commits message for you.

## 6. Keep your branch current by rebasing (not merging)

While your PR is open, `upstream/main` may move. **Rebase** your branch on top
of it so your commits stay on top of the latest `main` - do **not** merge
`main` into your branch (that creates the merge commits we are trying to avoid):

```shell
git fetch upstream
git rebase upstream/main
# resolve any conflicts, then continue:
git rebase --continue
```

Because rebasing rewrites your branch, push it with a safe force:

```shell
git push --force-with-lease origin feat/verbose-output
```

`--force-with-lease` (rather than `--force`) refuses to overwrite work you have
not seen, which protects against clobbering pushes.

## 7. Curate your commits before review

Reviewers (and `main`'s history) should see a clean, meaningful series of
commits - not "wip", "fix typo", "address review". Use an interactive rebase to
reorder commits and to `squash`/`fixup` only the ones that are not meaningful on
their own:

```shell
git rebase -i upstream/main
# mark commits as 'squash'/'fixup'/'reword' as needed
git push --force-with-lease origin feat/verbose-output
```

This is **not** "squash everything into one commit": because we merge with
"Rebase and merge" (not "Squash and merge"), every commit you keep is replayed
onto `main`. A PR may therefore end up as a single commit or as a small series
of self-contained commits. Each commit you keep should build on its own and
carry a Conventional Commits message.

## 8. Open a pull request

Push your branch to your fork (the first time, set its upstream so later
`git push` needs no arguments):

```shell
git push -u origin feat/verbose-output
```

Then open a PR from your fork's `feat/...` branch into
`AFDEAPAC/benchtestkit:main`. In the description, explain the *why*, link any
related issue, and confirm the local checks pass. Keep the PR focused; smaller
PRs review and rebase far more easily.

## 9. Review and merge

- A maintainer reviews; address feedback as new commits, then **rebase to fold
  them in** (step 7) so the final series is clean.
- When approved, a maintainer merges using **"Rebase and merge"** only. This
  replays your curated commits directly onto `main`, producing a linear history
  with no merge commit.
- GitHub rewrites committer information during "Rebase and merge", so the
  commits that land on `main` get **new commit SHAs** - they are not the same
  hashes as on your branch. This is exactly why you must re-sync `main` from
  `upstream` afterwards and never reuse a merged branch (see step 10).

## 10. After your PR is merged: sync and start fresh

```shell
git switch main
git fetch upstream
git merge --ff-only upstream/main      # pull in your now-merged commits
git push origin main                   # update your fork's main
git branch -d feat/verbose-output      # delete the merged local branch
git push origin --delete feat/verbose-output   # and the remote copy (optional)
```

Then create a new feature branch from the updated `main` (back to step 4) for
your next change. **Never reuse a merged branch** - branch anew every time.

## Why rebase, not merge?

- **Linear history.** `git log --graph` is a straight line; no "Merge branch
  'main' into ..." noise.
- **Every commit is meaningful.** Combined with curated commits, each entry on
  `main` is a self-contained, Conventional-Commits change - easy to read,
  revert, and `git bisect`.
- **Honest blame.** History reflects logical changes, not the incidental order
  in which branches happened to be merged.

The trade-off is that contributors must rebase and force-push their **own**
branches; you never rewrite shared history (`main`).

## For maintainers

To enforce this workflow on GitHub:

**1. Repository merge methods** (`Settings -> General -> Pull Requests`):

- Enable **Allow rebase merging**.
- Disable **Allow merge commits** and **Allow squash merging** so "Rebase and
  merge" is the only available button.
- Enable **Automatically delete head branches**.

**2. Ruleset for `main`** (`Settings -> Rules -> Rulesets`, preferred):

- Target branch: `main`.
- **Require a pull request before merging**.
- **Require merge type: Rebase** - the precise control; `Require linear
  history` alone still permits squash *or* rebase merges, whereas this pins it
  to rebase.
- **Require status checks to pass**.
- **Require linear history**.
- **Block force pushes** and **Restrict deletions** on `main`.
- Do not allow bypassing, unless you have a deliberate break-glass admin policy.

**Branch-protection fallback** (`Settings -> Branches`), if you are not using
rulesets:

- **Require a pull request before merging**.
- **Require status checks to pass**.
- **Require linear history** (structurally forbids merge commits; relies on the
  merge-method settings above to keep it rebase-only).
- Restrict who can push to `main`; do not allow force pushes or deletions.

## Checklist before requesting review

- [ ] Branched from an up-to-date `main`; not committing on `main`.
- [ ] `ruff check .`, `mypy --strict benchtestkit benchmarks`, and `pytest`
      pass locally.
- [ ] Commits follow Conventional Commits (English) and are curated (no "wip").
- [ ] Branch is rebased on the latest `upstream/main` (no merge commits).
- [ ] PR description explains the *why* and links any related issue.
