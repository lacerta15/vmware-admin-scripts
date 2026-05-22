#!/usr/bin/env bash
# Datastore usage via govc CLI
set -euo pipefail
export GOVC_URL=${GOVC_URL:?set GOVC_URL}
export GOVC_INSECURE=1
echo "=== Datastore Usage ==="
govc datastore.info '*' 2>/dev/null || echo "govc not installed. Install from https://github.com/vmware/govmomi/releases"
