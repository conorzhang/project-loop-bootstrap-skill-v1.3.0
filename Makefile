.PHONY: test export

test:
	python3 -m unittest discover -s tests/bootstrap -p "test_*.py"
	pytest -q tests/runtime tests/integration

export:
	python3 scripts/export_template.py --output dist/agent-loop-template.zip
