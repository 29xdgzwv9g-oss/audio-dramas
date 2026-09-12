PYTHON ?= python3

.PHONY: help install check test validate index board lint clean

help:
	@echo "install   install dramakit in editable mode with dev extras"
	@echo "test      run the test suite"
	@echo "validate  run every validator rule across the repository"
	@echo "index     regenerate every index and production board"
	@echo "board     print the production board"
	@echo "check     test + validate; what CI runs"

install:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	$(PYTHON) -m pytest -q

validate:
	$(PYTHON) -m dramakit.cli validate

index:
	$(PYTHON) -m dramakit.cli index

board:
	$(PYTHON) -m dramakit.cli status

check: test validate

clean:
	rm -rf .pytest_cache **/__pycache__ *.egg-info
