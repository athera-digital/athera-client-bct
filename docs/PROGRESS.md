# Progress

Plan and decisions: athera-infra `docs/DECISIONS.md` (2026-12-09, demo client `bct`). Phases: 1 setup · 2 `athera_gl_tb` (odoo-shared) · 3 demo seed · 4 subscription in Athera ERP · 5 "Akun Athera" page · 6 Insight login + tenant · 7 Analytics login + Odoo pull.

## Current
**Done:**
- 2026-12-09 Phase 1: `make client-new CLIENT=bct MODE=shared` (owner) → `bct_prod` on odoo-shared, `https://bct.athera-digital.com/web/login` 200. `scripts/setup.sh` (ADMIN_EMAIL=owner email): installed l10n_id, contacts, sale_management, purchase, stock, stock_account, account; company "PT BCT"; admin login/email = owner email, temporary password in `~/CREDENTIALS.md`. Check (odoo shell): login = email, company PT BCT / ID / IDR / chart `id`, 200 accounts, 8 journals, all modules `installed`.

- 2026-12-09 Phase 2 (code): `athera_gl_tb` in athera-odoo-shared PR #9 — wizard Accounting → Reporting → *Buku Besar & Neraca Saldo* (XLSX) + JSON-2 API; `make lint` passed, `make test` 0 failed (TB debit = credit).

**Next:**
1. Owner: log in at https://bct.athera-digital.com with the email + temporary password, change it (Preferences → Change password).
2. Phase 2 rollout: merge odoo-shared #9 → tag `v0.4.0` (deploy needs owner approval) → install `athera_gl_tb` in `bct_prod` — check: TB in bct shows debit = credit.
3. Phase 3: demo seed.

**Blockers / questions:**
- —
