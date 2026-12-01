# Environment: study-039

Needs uv (0.11 or later) and nothing else; uv fetches a matching CPython.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

The lockfile is environment/uv.lock. All experiments are CPU only, use no network and no credentials, and need no data download.
