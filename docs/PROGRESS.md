# Progress

Plan and decisions: athera-infra `docs/DECISIONS.md` (2026-12-09, demo client `bct`). Phases: 1 setup · 2 `athera_gl_tb` (odoo-shared) · 3 demo seed · 4 subscription in Athera ERP · 5 "Akun Athera" page · 6 Insight login + tenant · 7 Analytics login + Odoo pull.

## Current
**Done:**
- 2026-12-09 Phase 1: `make client-new CLIENT=bct MODE=shared` (owner) → `bct_prod` on odoo-shared, `https://bct.athera-digital.com/web/login` 200. `scripts/setup.sh` (ADMIN_EMAIL=owner email): installed l10n_id, contacts, sale_management, purchase, stock, stock_account, account; company "PT BCT"; admin login/email = owner email, temporary password in `~/CREDENTIALS.md`. Check (odoo shell): login = email, company PT BCT / ID / IDR / chart `id`, 200 accounts, 8 journals, all modules `installed`.

- 2026-12-09 Phase 2 (code): `athera_gl_tb` in athera-odoo-shared PR #9 — wizard Accounting → Reporting → *Buku Besar & Neraca Saldo* (XLSX) + JSON-2 API; `make lint` passed, `make test` 0 failed (TB debit = credit).
- 2026-12-09 Phase 2 ✅ `v0.4.0` deployed (run 48222825325; 1st attempt SSH timeout from runner, rerun OK after owner approval): `odoo-shared-odoo-1` healthy on `athera-odoo:20.0-0.4.0` (`sha256:0e8faffb…da875d9` = pushed digest); bct + demo login 200. `-i athera_gl_tb` on `bct_prod` → installed 20.0.1.0.0; odoo shell as admin: menu present, TB 2026 IDR balanced (0 rows, 0 posted lines yet), XLSX starts with `PK`. Real TB check after Phase 3 seed.

- 2026-12-09 Owner logged in at https://bct.athera-digital.com with the email + temporary password.
- 2026-12-09 Phase 3 ✅ demo seed: `scripts/seed.sh` → `seed.py` via `odoo shell` (deterministic, once per DB: marker `athera_demo.bct_seeded`). Fictitious 1 Jan–30 Nov 2026: opening balance (cash, bank, inventory with matching quants, 4 fixed assets + accumulated depreciation, bank loan, capital, retained earnings), 15 customers, 5 goods vendors + 3 expense vendors, 14 storable + 6 service products; sales order → delivery → invoice → payment, purchase order → receipt → bill → payment, rent/electricity/internet bills, payroll + PPh 21/BPJS remittance, depreciation, loan instalments, bank fees, interest income, monthly VAT settlement, periodic inventory closing; planted anomalies (Sunday round entry, 100 M round consultant fee on 30 Sep, 75 M accrued sales on 30 Nov, Saturday entry without description, cash → sales without invoice, two vendor bills with the same vendor/date/amount). BNK1 payment methods post straight to Bank. Tested first on a throwaway Odoo (athera-odoo 20.0-0.4.0 + Postgres tmpfs, ~2 min), re-run → "already done", then on `bct_prod`. Check (odoo shell, `athera.gl.tb.report.trial_balance` 2026-01-01..2026-11-30): debit = credit 43,657,436,517, closing 14,400,760,000 each side, 39 accounts; 2,347 GL lines / 732 posted moves, dates 2026-01-01..2026-11-30; 252 invoices, 5 credit notes, 78 bills; open AR 19 / 725,901,150 (Jul–Sep overdue + Oct–Nov), open AP 757,697,100 (Nov bills + 2 duplicates); 256 SO + 11 quotations + 9 to invoice, 43 PO; 0 negative quants, inventory GL 1,054,600,000 = stock value; 291 pickings done.

- 2026-12-09 Phase 4 ✅ subscription in Athera ERP: `scripts/subscription.sh` → `subscription.py` via `odoo shell` on `erp-odoo-1`/`athera_erp` (idempotent; dry run with rollback first). Created products ATH-ERP / ATH-INSIGHT / ATH-ANALYTICS (service, license type subscription, monthly, list price 0), customer "PT BCT" (company, ID), client instance `bct` (shared, `bct_prod`, `bct.athera-digital.com`, status active) and contract `SUB/2026/0003` with the 3 lines at price 0, activated. Check (odoo shell): 1 contract `active`, partner PT BCT, instance bct, total 0, next invoice 2026-12-09; re-run → same contract, no duplicates. Note: the daily cron will create a 0-amount draft invoice each month (draft = no reminders/grace); SUB/2026/0001–0002 numbers were consumed by the rolled-back dry runs.

**Next:**
1. Phase 5: "Akun Athera" page in `bct_prod` (read from Athera ERP over JSON-RPC with a per-client read-only integration key).
2. Phase 6 needs the ETL to pick up tenant `bct` (insight `install.sh` + `odoo-sso.sh` for `bct_prod`).

**Blockers / questions:**
- —
