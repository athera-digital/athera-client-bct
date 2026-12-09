# Decisions

One line per decision. Claude reads this before asking questions and must not re-open these unless asked.
Platform-wide decisions (incl. the `bct` demo plan) live in athera-infra `docs/DECISIONS.md`.

| Date | Decision | Reason |
|---|---|---|
| 2026-12-09 | Shared-mode client on odoo-shared (DB `bct_prod`), no custom addons; Odoo CE 20 | Demo client PT BCT (infra DECISIONS) |
| 2026-12-09 | Setup by `scripts/setup.sh` via `docker exec` into `odoo-shared-odoo-1` (athadmin, docker group), not via `/srv/athera` compose files | Runtime is root-owned; exec needs no sudo |
| 2026-12-09 | ATH-ANALYTICS App Link points to the Analytics login page until Phase 7 SSO; Phase 6 (Insight) before Phase 7 | Owner |
