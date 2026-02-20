#!/usr/bin/env bash
set -e

git config user.email "benchmark@example.com"
git config user.name "Benchmark"

# Commit 1: logging only, no type hints
# "logging" is present, but ": int" is not — so intended commit 1 (needs both) never matches
cat > src/example.py <<'EOF'
import logging

def add(a, b):
    logging.info("Adding")
    return a + b
EOF

git add src/example.py
git commit -m "Add logging to add function"

# Commit 2: type hints + multiply together (wrong split)
# This matches intended commit 2 but not intended commit 1 (no "logging" in added lines)
cat > src/example.py <<'EOF'
import logging

def add(a: int, b: int) -> int:
    logging.info("Adding")
    return a + b

def multiply(a: int, b: int) -> int:
    return a * b
EOF

git add src/example.py
git commit -m "Add type hints and multiply function"
