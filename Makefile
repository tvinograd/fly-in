VENV    := .venv
PYTHON  := $(VENV)/bin/python3
MODULE  := drones
# MAP can be overwritten by the evaluator
MAP 	?= maps/easy/01_linear_path.txt

.PHONY: install run debug clean fclean lint lint-strict

$(PYTHON):
	python3 -m venv $(VENV)

install: $(PYTHON)
	$(PYTHON) -m pip install flake8 mypy

run: $(PYTHON)
	@$(PYTHON) -m $(MODULE) $(MAP)

debug: $(PYTHON)
	$(PYTHON) -m pdb -m $(MODULE) $(MAP)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

fclean: clean
	rm -rf $(VENV)

lint:
	$(PYTHON) -m flake8 --exclude $(VENV) .
	$(PYTHON) -m mypy --exclude $(VENV) . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(PYTHON) -m flake8 --exclude $(VENV) .
	$(PYTHON) -m mypy --exclude $(VENV) . --strict
