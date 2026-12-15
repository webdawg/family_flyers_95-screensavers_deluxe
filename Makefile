PYTHON ?= python3

.PHONY: test demo

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

demo:
	PYTHONPATH=src $(PYTHON) -m family_flyers_95
