PY       ?= python3
VENV     := .venv
PYTHON   := $(VENV)/bin/python3
STAMP    := $(VENV)/.installed
MODULE   := drones
DEV_DEPS := flake8 mypy
# MAP can be overwritten by the evaluator: make run MAP=path/to/map.txt
MAP      ?= maps/easy/01_linear_path.txt

MYPY_FLAGS := --warn-return-any --warn-unused-ignores --ignore-missing-imports \
              --disallow-untyped-defs --check-untyped-defs

.DEFAULT_GOAL := run
.PHONY: install run debug clean fclean re lint lint-strict

$(PYTHON):
	@$(PY) -m venv $(VENV)

$(STAMP): $(PYTHON) Makefile
	$(PYTHON) -m pip install --disable-pip-version-check -q $(DEV_DEPS)
	touch $@

install: $(STAMP)

run: $(PYTHON)
	@$(PYTHON) -m $(MODULE) $(MAP)

debug: $(PYTHON)
	$(PYTHON) -m pdb -m $(MODULE) $(MAP)

lint: $(STAMP)
	$(PYTHON) -m flake8 --exclude $(VENV) .
	$(PYTHON) -m mypy --exclude $(VENV) . $(MYPY_FLAGS)

lint-strict: $(STAMP)
	$(PYTHON) -m flake8 --exclude $(VENV) .
	$(PYTHON) -m mypy --exclude $(VENV) . --strict

clean:
	find . -path ./$(VENV) -prune -o -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

fclean: clean
	rm -rf $(VENV)

re: fclean install
