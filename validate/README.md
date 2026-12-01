# validate

validate_extension.py recomputes every reported number from results/extension/raw.jsonl and PROTOCOL.md without importing src/ or scripts/, checks the seal hashes and the progress log, and plants 6 corruptions that it must reject. Arguments: the run folder and a new output path.

    environment/.venv/bin/python -B validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"

Expected: "passed": true, 6 of 6 corruptions rejected, exit 0.
