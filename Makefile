.PHONY: install dev test lint selftest build clean

install:
	pip install -e ".[all]"

dev:
	pip install -e ".[all,dev]"

test:
	pytest -ra --cov=pixelcrypt

lint:
	ruff check pixelcrypt && bandit -r pixelcrypt -x tests

selftest:
	pixelcrypt selftest

build:
	python -m build

clean:
	rm -rf build dist *.egg-info .pytest_cache .ruff_cache