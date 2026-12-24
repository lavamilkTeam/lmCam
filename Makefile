.PHONY: check
check:
	@echo "lmCam monorepo scaffold check"
	@test -f AGENTS.md
	@test -d hardware
	@test -d firmware
	@test -d linux-sdk
	@test -d pad-linux
	@test -d desktop
