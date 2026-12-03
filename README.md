# Stack Notes

A tiny note-taking CLI that exists for one reason: to show what **GitHub's native stacked pull requests** look like in practice.

`main` contains only this overview. The app itself is built as a four-layer stack of pull requests, where every PR targets the branch beneath it instead of `main`.

> **Open the stack:** https://github.com/CBJNovels/stacked-pr-demo/stack/4

## The stack

| # | Branch | What it adds |
| - | ------ | ------------ |
| 1 | `01-cli-scaffold` | Argument parsing, `add` and `list` commands, in-memory store |
| 2 | `02-sqlite-storage` | SQLite persistence and a configurable `--db` path |
| 3 | `03-tags-and-search` | Tags, tag filtering, search, and a schema migration |
| 4 | `04-tests-and-ci` | A `unittest` suite and a GitHub Actions version matrix |

Each PR's diff contains only its own layer, so the stack can be reviewed from the bottom up. PR 2 is based on `01-cli-scaffold`, PR 3 on `02-sqlite-storage`, and so on. Merge from the bottom and GitHub retargets the remaining PRs automatically.

## Exploring the stack

1. Open [stack #4](https://github.com/CBJNovels/stacked-pr-demo/stack/4), or start at the top PR, [#5](https://github.com/CBJNovels/stacked-pr-demo/pull/5).
2. Use the stack map in the PR view to move between layers.
3. Check each PR's base branch: it points at the layer below, not at `main`.
4. Try `gh stack view` and `gh stack checkout` locally.

## Running the demo

```bash
git checkout 04-tests-and-ci

python3 stacknotes.py add "Try stacked PRs" --tag github
python3 stacknotes.py add "Read the stack map" --tag github --tag docs
python3 stacknotes.py list
python3 stacknotes.py list --tag docs
python3 stacknotes.py search stacked

python3 -m unittest discover -v
```

Python 3.10+ is enough; there are no third-party dependencies.

## How this repo was built

```bash
gh extension install github/gh-stack

gh stack init 01-cli-scaffold
# write and commit the first layer

gh stack add 02-sqlite-storage
# write and commit the second layer
# ...repeat for each layer...

gh stack submit --open
```

A stack is just branches whose pull request bases are chained together. `gh stack` keeps that chain rebased locally, while GitHub renders the stack map, handles retargeting, and can merge the whole stack at once.

## Learn more

- [Stacked pull requests](https://docs.github.com/en/pull-requests/reference/stacked-pull-requests)
- [`gh stack` CLI reference](https://docs.github.com/en/pull-requests/reference/stacked-prs-cli-commands)
