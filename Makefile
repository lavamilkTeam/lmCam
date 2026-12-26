.PHONY: check check-board check-stream

check: check-board check-stream

check-board:
	python3 docs/check.py

check-stream:
	$(MAKE) -C firmware test
