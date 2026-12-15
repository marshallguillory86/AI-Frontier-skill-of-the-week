PY := .venv/bin/python

.PHONY: gate site test lint check

gate: lint test check
	$(PY) tools/build_site.py --check

# The tools the gate needs. A fresh clone gets them on its first run.
.venv/.ready: pyproject.toml
	python3 -m venv .venv
	$(PY) -m pip install -q -e ".[dev]"
	@touch $@

lint: .venv/.ready
	.venv/bin/ruff check tools tests

test: .venv/.ready
	.venv/bin/pytest -q --cov --cov-report=term-missing

check: .venv/.ready
	$(PY) tools/check_skills.py

site: .venv/.ready
	$(PY) tools/build_site.py
