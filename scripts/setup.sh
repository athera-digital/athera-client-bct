#!/usr/bin/env bash
# setup.sh — one-time Phase 1 setup of the demo client bct on odoo-shared (run as athadmin, docker group).
# Installs the demo modules into bct_prod, names the company "PT BCT" and turns the Odoo admin into the
# client admin: login/email = $ADMIN_EMAIL, new temporary password (only written to ~/CREDENTIALS.md).
# Idempotent: modules already installed are skipped by Odoo; a re-run sets a new temporary password
# only with ROTATE=1.
set -euo pipefail

DB=bct_prod
CONTAINER=odoo-shared-odoo-1
ADMIN_EMAIL=${ADMIN_EMAIL:?ADMIN_EMAIL required}
MODULES=l10n_id,contacts,sale_management,purchase,stock,stock_account,account
CREDS=$HOME/CREDENTIALS.md
odoo() { docker exec -i "$CONTAINER" /entrypoint.sh odoo "$@" -d "$DB" --no-http; }  # subcommand first

echo "setup: installing $MODULES into $DB"
odoo -i "$MODULES" --stop-after-init >/dev/null 2>&1 || { echo "setup: module install failed" >&2; exit 1; }

pw=""
if [[ ${ROTATE:-0} == 1 ]] || ! grep -q "client bct admin ($ADMIN_EMAIL)" "$CREDS" 2>/dev/null; then
  pw=$(openssl rand -base64 18 | tr -d '/+=' | cut -c1-16)
fi

# Password goes in on stdin after the script, never on the command line.
odoo shell <<PY >/dev/null 2>&1 || { echo "setup: admin update failed" >&2; exit 1; }
import sys
company = env.ref("base.main_company")
company.name = "PT BCT"
admin = env.ref("base.user_admin")
admin.write({"login": "$ADMIN_EMAIL", "email": "$ADMIN_EMAIL", "name": "Administrator BCT"})
pw = """$pw"""
if pw:
    admin.password = pw
env.cr.commit()
PY

if [[ -n $pw ]]; then
  printf -- '- %s (%s): `%s`\n' "client bct admin ($ADMIN_EMAIL), https://bct.athera-digital.com — temporary, change after first login" \
    "$(date +%F)" "$pw" >>"$CREDS"
  echo "setup: temporary admin password written to $CREDS"
fi
echo "setup: done"
