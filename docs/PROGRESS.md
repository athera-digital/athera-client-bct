# Progress

Plan and decisions: athera-infra `docs/DECISIONS.md` (2026-12-09, demo client `bct`). Phases: 1 setup · 2 `athera_gl_tb` (odoo-shared) · 3 demo seed · 4 subscription in Athera ERP · 5 "Akun Athera" page · 6 Insight login + tenant · 7 Analytics login + Odoo pull.

## Current
**Done:**
- 2026-12-09 Phase 1: `make client-new CLIENT=bct MODE=shared` (owner) → `bct_prod` on odoo-shared, `https://bct.athera-digital.com/web/login` 200. `scripts/setup.sh` (ADMIN_EMAIL=owner email): installed l10n_id, contacts, sale_management, purchase, stock, stock_account, account; company "PT BCT"; admin login/email = owner email, temporary password in `~/CREDENTIALS.md`. Check (odoo shell): login = email, company PT BCT / ID / IDR / chart `id`, 200 accounts, 8 journals, all modules `installed`.

- 2026-12-09 Phase 2 (code): `athera_gl_tb` in athera-odoo-shared PR #9 — wizard Accounting → Reporting → *Buku Besar & Neraca Saldo* (XLSX) + JSON-2 API; `make lint` passed, `make test` 0 failed (TB debit = credit).
- 2026-12-09 Phase 2 ✅ `v0.4.0` deployed (run 48222825325; 1st attempt SSH timeout from runner, rerun OK after owner approval): `odoo-shared-odoo-1` healthy on `athera-odoo:20.0-0.4.0` (`sha256:0e8faffb…da875d9` = pushed digest); bct + demo login 200. `-i athera_gl_tb` on `bct_prod` → installed 20.0.1.0.0; odoo shell as admin: menu present, TB 2026 IDR balanced (0 rows, 0 posted lines yet), XLSX starts with `PK`. Real TB check after Phase 3 seed.

**Next:**
1. Owner: log in at https://bct.athera-digital.com with the email + temporary password, change it (Preferences → Change password).
2. Phase 3: demo seed — check: TB for the seeded period debit = credit and non-empty.

**Blockers / questions:**
- —
