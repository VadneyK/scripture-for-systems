.PHONY: check test scan
check: test scan
test:
	python3 checks/test_checks.py
	python3 hooks/test_hooks.py
scan:
	python3 scripts/leak_scan.py
