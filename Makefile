# C128 family boards: build, test and package.  See AGENTS.md for what each build checks.
PYTHON  ?= python3
VERSION ?= v1.1
BOARDS_DCR  := c128dcr/sram mmu-riser
BOARDS_FLAT := c128/sram mmu-riser
BOARDS      := c128dcr/sram c128/sram mmu-riser

.PHONY: help build-all rebuild-all build-c128dcr rebuild-c128dcr build-c128 rebuild-c128 test release-c128dcr clean-dist

help:
	@echo "make build-all         full route + checks for all 3 boards (minutes)"
	@echo "make rebuild-all       same, reusing route_cache.pkl (copper unchanged)"
	@echo "make build-c128dcr     full route + checks for C128DCR SRAM + MMU riser"
	@echo "make rebuild-c128dcr   same, reusing route_cache.pkl"
	@echo "make build-c128        full route + checks for C128 flat SRAM + MMU riser"
	@echo "make rebuild-c128      same, reusing route_cache.pkl"
	@echo "make test              shared-code + MMU logic regression tests"
	@echo "make release-c128dcr   package C128DCR + MMU riser outputs into dist/c128dcr-$(VERSION).zip"

build-all:
	for b in $(BOARDS); do (cd $$b && $(PYTHON) build.py) || exit 1; done

rebuild-all:
	for b in $(BOARDS); do (cd $$b && $(PYTHON) build.py --reuse) || exit 1; done

build-c128dcr:
	for b in $(BOARDS_DCR); do (cd $$b && $(PYTHON) build.py) || exit 1; done

rebuild-c128dcr:
	for b in $(BOARDS_DCR); do (cd $$b && $(PYTHON) build.py --reuse) || exit 1; done

build-c128:
	for b in $(BOARDS_FLAT); do (cd $$b && $(PYTHON) build.py) || exit 1; done

rebuild-c128:
	for b in $(BOARDS_FLAT); do (cd $$b && $(PYTHON) build.py --reuse) || exit 1; done

test:
	$(PYTHON) common/test_drc.py
	$(PYTHON) mmu-riser/check_logic.py
	$(PYTHON) mmu-riser/gal/check_gal.py

release-c128dcr:
	$(PYTHON) tools/package_release.py --version $(VERSION)

clean-dist:
	rm -rf dist
