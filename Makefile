# Standard contract — CI and Claude only ever call these targets.
# Odoo targets act only when odoo/addons has a module (dedicated mode); otherwise they print n/a.
.PHONY: setup dev lint test build up down logs

IMAGE ?= ghcr.io/$(shell git remote get-url origin 2>/dev/null | sed -E 's#.*[:/]([^/]+/[^/.]+)(\.git)?$$#\1#' | tr A-Z a-z)
TAG ?= dev
comma := ,
MODULES := $(subst $() ,$(comma),$(notdir $(patsubst %/,%,$(dir $(wildcard odoo/addons/*/__manifest__.py)))))
RUFF := docker run --rm -v "$(CURDIR)":/src -w /src ghcr.io/astral-sh/ruff:0.17.6
COMPOSE := IMAGE=$(IMAGE) TAG=$(TAG) docker compose --profile local

setup:   ## nothing to install on the host: everything runs in containers
	@echo "n/a"

ifeq ($(MODULES),)
dev lint test build up down logs:
	@echo "n/a (no module in odoo/addons: shared-mode client)"
else
dev: build   ## local Odoo on http://127.0.0.1:8069 (db "dev")
	$(COMPOSE) run --rm --service-ports odoo -d dev -i athera_base,$(MODULES) --dev=reload,xml

lint:    ## ruff lint + format check
	$(RUFF) check .
	$(RUFF) format --check .

test: build   ## install the client modules in a throwaway DB and run their tests
	$(COMPOSE) run --rm odoo -d test -i $(MODULES) --test-enable --test-tags $(subst $(comma),$(comma)/,/$(MODULES)) \
		--log-level=test --stop-after-init; \
		rc=$$?; $(COMPOSE) down -v; exit $$rc

build:   ## build the dedicated client image
	docker build -t $(IMAGE):$(TAG) .

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down -v

logs:
	$(COMPOSE) logs -f
endif
