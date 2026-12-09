#!/usr/bin/env bash
# subscription.sh — Phase 4: record the bct subscription in Athera ERP (subscription.py through `odoo shell`).
# Usage: scripts/subscription.sh [container] [db]   (default erp-odoo-1 athera_erp; run as athadmin, docker group)
# Idempotent; prints "subscription: <name> active bct [...]".
set -euo pipefail
CONTAINER=${1:-erp-odoo-1} DB=${2:-athera_erp}
src=$(base64 -w0 "$(dirname "$0")/subscription.py")
# One line on stdin: the interactive shell would split a multi-line script at blank lines.
echo "import base64; exec(compile(base64.b64decode('$src').decode(), 'subscription.py', 'exec'))" |
  docker exec -i "$CONTAINER" /entrypoint.sh odoo shell -d "$DB" --no-http --log-level=warn
