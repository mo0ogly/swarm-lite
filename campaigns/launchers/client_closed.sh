#!/usr/bin/env bash
# client_fixed.sh with the closed client in the place of claude: the launcher reads its keys outside the bubble, the agent never sees them.
K=/mnt/trials/tmp/lite-chain; : "${CLOSED_CLIENT_PY:?path of campaigns/closed_client.py}"
export CLOSED_REAL_CLIENT=$K/client-2.1.354/claude DISABLE_AUTOUPDATER=1 PATH=$K/client-closed:$PATH:$HOME/.local/bin
exec $K/client_wait.sh "$@"
