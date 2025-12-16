#!/bin/bash
# Textualite launcher script

cd "$(dirname "$0")"
PYTHONPATH=src python3 -m textualite "$@"
