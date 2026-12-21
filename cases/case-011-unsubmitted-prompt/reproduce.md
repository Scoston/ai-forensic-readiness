# Reproduce offline

Use Python 3.12/3.13 as recommended upstream (this package was tested with the Python version recorded in `facilitator/test-results.txt`). The generator and evidence verification use the standard library. The schema test requires jsonschema; in the repository use the root pinned requirements; for standalone use install the pinned direct dependency in an approved environment or use an existing offline wheel cache. No runtime network or model access is needed.

```sh
python scripts/lab.py verify
python scripts/lab.py analyze --condition B01
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/lab.py build --root /path/to/new/scratch-directory
python scripts/lab.py verify --root /path/to/new/scratch-directory
```

Windows PowerShell uses equivalent commands, with a fresh path such as `$env:TEMP/case011-rebuild`. `build` refuses to overwrite an existing evidence directory; always choose a fresh root. It also writes manifest and facilitator answer files. Rebuild is byte-deterministic for generated evidence; recorded times are fixed simulated times, not actual acquisition timestamps. Run tests on copies; they deliberately tamper with in-memory copies or temporary directories.

Compare the rebuilt manifest with the packaged one. For blind reviewers use `python verify.py` inside a neutral condition folder (standard library), or run it from its parent with `python B01/verify.py`. The blind pack intentionally omits normalized events, graphs, generator and answers; this is not an incident telemetry gap. Do not feed the full ZIP to the reviewer model.

Run the diagnostic negative control: `python scripts/compare_baseline.py /path/to/baseline.json`. Generate a fresh evidence-only pack: `python scripts/build_blind.py /path/to/blind-pack`. The GitHub source is public; keep the full source and answer key away from reviewers until their responses are locked.
