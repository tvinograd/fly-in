PYTHON  := python3
MODULE  := drones
# MAP can be overwritten by the evaluator
MAP 	?= maps/easy/01_linear_path.txt

.PHONY: install run debug clean lint lint-strict

install:
	$(PYTHON) -m pip install flake8 mypy

run:
	@$(PYTHON) -m $(MODULE) $(MAP)

debug:
	$(PYTHON) -m pdb -m $(MODULE) $(MAP)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict
