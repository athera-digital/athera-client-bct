# athera-client-bct

Client repo for **bct** (created by `make client-new` in athera-infra). Client profile below; platform rules in `~/work/athera/CLAUDE.md` and `~/work/athera/clients/CLAUDE.md`.

## Client profile
| Item | Value |
|---|---|
| Mode | shared (shared = DB on odoo-shared, no custom addons · dedicated = own container from this repo's image) |
| Domains | `bct.athera-digital.com` |
| Databases | `bct_prod` (Postgres role: `odoo_shared` in shared mode, `bct` in dedicated mode) |
| Modules | athera_base (+ list installed modules here) |
| Special rules | none yet |

## Stack
Odoo Community 20.0 (image `athera-odoo` + `odoo/addons`), PostgreSQL 17 (platform). `website/`, `apps/` stay empty until needed.

## Commands
| Task | Command |
|---|---|
| Lint / format | `make lint` |
| Tests (custom modules, throwaway DB) | `make test` |
| Build image | `make build` |
| Local Odoo | `make dev` |
Odoo targets print n/a while `odoo/addons` has no module.

## Folder map
- `odoo/addons/` — custom modules (only for dedicated mode; adding one means `make client-promote` first)
- `odoo/odoo.conf` — image default config (the VPS mounts its own)
- `website/`, `apps/` — client website / apps (kit mixed layout)
- `docs/` — PROGRESS, DECISIONS, ARCHITECTURE

## Rules
- Never touch another client's repo, DB, files or `.env`.
- Deploy: tag `v*` → `deploy.yml` → `athera-deploy client-bct <tag>` (repo variable `APP`, set only for dedicated clients).
