#!/usr/bin/env bash
echo '### JSONSmith Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
