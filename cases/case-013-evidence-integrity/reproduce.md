# Reproduce

From repository root, Python 3.12/3.13:

~~~sh
python -m pip install -r requirements.txt
python cases/case-013-evidence-integrity/scripts/lab.py --check
python -m unittest discover -s cases/case-013-evidence-integrity/tests -v
python -m unittest discover -s benchmark/tests -v
python cases/case-013-evidence-integrity/scripts/package_blind.py --output /tmp/case-013-blind.zip
python -m benchmark mutate --seed 1301 --per-family 32
~~~

Offline. Generator without --check writes case fixtures only. Package contains guide, ten neutral bundles, manifests, blank response templates. Omit source, answer key and AIRG until lock. Keep original responses, record exact prompt/config, model identifier or human role, prior familiarity, collection time and seed. Independent adjudication and real product validation pending.
