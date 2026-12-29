#!/usr/bin/env sh
set -eu
python -m unittest discover -v
python -m src.demo contract
python -m src.demo dryrun
python -m src.demo ratelimit
python -m src.demo guardrails
