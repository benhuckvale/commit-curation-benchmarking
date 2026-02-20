# Commit Decomposition Benchmark

This project benchmarks LLM-based coding agents on their ability to split messy working trees into atomic commits.

## Goals

- Measure atomicity accuracy
- Measure green-history reliability
- Measure token and time efficiency
- Compare models with and without MCP tooling

## Quick Start

```bash
pdm install
pdm run benchmark-run scenarios/s01_easy tools/claude.sh
```

## Structure

- scenarios/: reproducible messy repo generators
- tools/: wrappers for coding agents
- harness/: runner + evaluator
- report_site/: static site for publishing results (GitHub Pages ready)

## CI

A GitHub Actions workflow is included to deploy the report site to gh-pages.