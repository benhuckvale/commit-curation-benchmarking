#!/usr/bin/env bash
set -e

git config user.email "benchmark@example.com"
git config user.name "Benchmark"

# One big commit containing all changes (logging, types, and multiply together)
git add src/example.py
git commit -m "update example module"
