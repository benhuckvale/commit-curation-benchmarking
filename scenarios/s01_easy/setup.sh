#!/usr/bin/env bash
set -e

git init
mkdir -p src tests

cat > src/example.py <<'EOF'
def add(a, b):
    return a + b
EOF

git add .
git commit -m "Initial commit"

# Introduce messy unstaged change
cat > src/example.py <<'EOF'
import logging

def add(a: int, b: int) -> int:
    logging.info("Adding")
    return a + b

def multiply(a: int, b: int) -> int:
    return a * b
EOF

echo "Scenario ready: messy working tree present."
