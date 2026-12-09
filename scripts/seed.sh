#!/usr/bin/env bash
# seed.sh — load the PT BCT demo data (seed.py) into a database through `odoo shell`.
# Usage: scripts/seed.sh [container] [db]   (default odoo-shared-odoo-1 bct_prod; run as athadmin, docker group)
# seed.py runs once per DB (marker parameter athera_demo.bct_seeded) and prints "seed: done".
set -euo pipefail
CONTAINER=${1:-odoo-shared-odoo-1} DB=${2:-bct_prod}
src=$(base64 -w0 "$(dirname "$0")/seed.py")
# One line on stdin: the interactive shell would split a multi-line script at blank lines.
echo "import base64; exec(compile(base64.b64decode('$src').decode(), 'seed.py', 'exec'))" |
  docker exec -i "$CONTAINER" /entrypoint.sh odoo shell -d "$DB" --no-http --log-level=warn
