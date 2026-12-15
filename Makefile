PY := .venv/bin/python

.PHONY: gate site test lint check

gate: lint test check
	$(PY) tools/build_site.py --check

lint:
	.venv/bin/ruff check tools tests

test:
	.venv/bin/pytest -q --cov --cov-report=term-missing

check:
	$(PY) tools/check_skills.py

site:
	$(PY) tools/build_site.py
