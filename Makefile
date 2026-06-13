.PHONY: install test lint run

install:
	pip install -e .

test:
	pytest

lint:
	# Add your linting command here, e.g., flake8, ruff, black
	echo "Linting..."

run:
	moffit info
