.PHONY: install run debug test clean lint lint-strict

install:
	@echo "???"

run:
	python3 -m drones

debug:
	python3 -m pdb -m drones

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict
