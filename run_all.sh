#!/usr/bin/env bash
# Runs the full workflow: dispatch -> grid check -> figures
set -e
cd "$(dirname "$0")"
python dispatch_pypsa.py
python grid_check_pandapower.py
python plots.py
echo "Done. Tables in results/, figures in figures/."
