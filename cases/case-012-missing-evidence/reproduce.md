# Reproduce

From repository root, Python 3.12 or 3.13:

~~~sh
python -m pip install -r requirements.txt
python cases/case-012-missing-evidence/scripts/lab.py --check
python -m unittest discover -s cases/case-012-missing-evidence/tests -v
python cases/case-012-missing-evidence/scripts/compare.py
python cases/case-012-missing-evidence/evaluations/score.py
python cases/case-012-missing-evidence/scripts/package_blind.py --output /tmp/case-012-blind.zip
~~~

Offline. Generator without --check writes synthetic fixtures in case directory. Blind pack excludes key, graph, generator and findings; distribute one neutral condition and guide per reviewer. Pre-specify graph semantics and identical prompts, randomize cases, independently adjudicate alternate refs, retain original outputs and hashes. Do not consult public source before submission.
