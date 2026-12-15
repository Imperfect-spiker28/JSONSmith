#!/usr/bin/env bash
set -euo pipefail
echo 'Running JSONSmith checks'
pytest -q
