#!/bin/bash
# Textualite launcher script

cd "$(dirname "$0")"

# Use virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

PYTHONPATH=src python3 -m textualite "$@"
