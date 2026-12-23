#!/usr/bin/env bash
# Run the tests and every experiment from the repository root.
# The keys of .env.example must be set (environment or .env) for exp5.
set -euo pipefail
cd "$(dirname "$0")"

python -m pytest
python -m exp.exp1
python -m exp.exp2
python -m exp.exp3
python -m exp.exp4
python -m exp.exp5
