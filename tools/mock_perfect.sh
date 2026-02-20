#!/usr/bin/env bash
set -e

git config user.email "benchmark@example.com"
git config user.name "Benchmark"

# Commit 1: logging + type hints only (no multiply)
cat > src/example.py <<'EOF'
import logging

def add(a: int, b: int) -> int:
    logging.info("Adding")
    return a + b
EOF

git add src/example.py
git commit -m "Add logging and type hints to add function"

# Commit 2: add multiply function
cat > src/example.py <<'EOF'
import logging

def add(a: int, b: int) -> int:
    logging.info("Adding")
    return a + b

def multiply(a: int, b: int) -> int:
    return a * b
EOF

git add src/example.py
git commit -m "Add multiply function"
