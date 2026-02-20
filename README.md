# Commit Curation Benchmarking

This project benchmarks coding agents, indeed agents augmented with helpful
context or MCP tools, on their ability to organize a messy working tree of
unstaged changes into well-scoped, atomic commits.

## Goals

- Measure atomicity accuracy (coverage of intended commits)
- Measure token and time efficiency
- Compare real and mock candidate tools across scenarios
- Help to prove that prompt strategies or MCP tools tuned to the problem
  deliver benefit.

## Quick Start

```bash
pdm install

# Step 1: run each candidate tool into a named session
pdm run benchmark-run --session sessions/baseline scenarios/s01_easy tools/mock_perfect.sh
pdm run benchmark-run --session sessions/baseline scenarios/s01_easy tools/mock_one_big_commit.sh
pdm run benchmark-run --session sessions/baseline scenarios/s01_easy tools/mock_wrong_split.sh

# Step 2: evaluate the session (score against spec)
pdm run benchmark-eval sessions/baseline

# Step 3: generate HTML report
pdm run benchmark-report --out report_site/index.html

open report_site/index.html
```

## Structure

- `scenarios/` — reproducible messy repo generators, each with `setup.sh` and `spec.json`
- `tools/` — candidate tool scripts (mock or real agent wrappers)
- `harness/` — runner, evaluator, and reporter
- `sessions/` — accumulated run outputs (git repos + meta.json per run, eval.json per session)
- `report_site/` — generated HTML report

## Scoring

Each scenario's `spec.json` declares `intended_commits` with `line_matchers`. The evaluator
checks which added lines appear in each actual commit's diff and builds a strict 1-to-1 matching:

| Tool | Expected coverage |
|------|-------------------|
| mock_perfect | 1.0 |
| mock_one_big_commit | 0.0 |
| mock_wrong_split | 0.5 |

## Adding a New Scenario

1. Create `scenarios/sNN_name/setup.sh` — initialize a git repo with an initial commit, then leave messy changes in the working tree.
2. Create `scenarios/sNN_name/spec.json` — declare `intended_commits` with `line_matchers`.

## Adding a New Tool

Create `tools/my_tool.sh`. The script runs with cwd set to the prepared repo and should produce one or more `git commit`s.
